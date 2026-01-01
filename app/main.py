from fastapi import FastAPI, Depends, HTTPException, status, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from datetime import datetime
from typing import List, Optional
import os

from database import get_db
from schema import (
    ChatRequest, ChatResponse, ChatHistory, SessionList, ChatSession,
    DocumentUploadResponse, DocumentDeleteResponse, DocumentListResponse,
    DocumentSearchRequest, DocumentSearchResponse, TitleUpdateRequest,
    TicketCreateRequest, TicketResponse, TicketListResponse, TicketUpdateRequest
)
from chat import Chat
from chroma_manager import ChromaService
from utils import (
    create_chat_session, 
    save_message, 
    get_chat_history, 
    get_user_sessions,
    delete_chat_session,
    update_session_title,
    create_support_ticket,
    get_tickets,
    get_user_tickets,
    update_ticket_status,
    update_ticket_details,
    get_ticket_by_id
)

# Create FastAPI app
app = FastAPI(
    title="Troubleshoot Chatbot API",
    description="A troubleshooting chatbot API with admin panel",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this properly for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/static", StaticFiles(directory="../static"), name="static")

# Initialize chat service
chat = Chat()

# Initialize document service
document_service = ChromaService()

@app.get("/")
async def root():
    """Root endpoint - redirect to user chat"""
    return FileResponse("../static/user/index.html")

@app.get("/admin")
async def admin_panel():
    """Admin panel"""
    return FileResponse("../static/admin/index.html")

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.utcnow()}

@app.get("/cache/stats")
async def get_cache_stats():
    """Get cache statistics"""
    try:
        stats = chat.response_cache.get_stats()
        return {
            "status": "success",
            "cache_entries": stats['total_entries'],
            "expiration_minutes": chat.response_cache.expiration_minutes
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest, db: Session = Depends(get_db)):
    """Send a message and get AI response with optional RAG context"""
    try:
        session_id = request.session_id
        
        # Create new session if none provided
        if not session_id:
            title = chat.generate_title(request.message)
            session_id = create_chat_session(db, request.user_id, title)
        
        # Get conversation history
        history = get_chat_history(db, session_id)
        
        # Save user message
        save_message(db, session_id, "user", request.message)
        
        # Get relevant context from documents AND past conversations
        rag_context = None
        memory_context = None
        try:
            # Build a richer query from recent conversation context
            query_for_rag = request.message
            if history:
                # Include last few messages for better context retrieval
                recent_messages = history[-3:] if len(history) > 3 else history
                context_parts = []
                for msg in recent_messages:
                    if msg.get("role") == "user":
                        context_parts.append(msg.get("content", ""))
                # Combine recent context with current message
                if context_parts:
                    query_for_rag = " ".join(context_parts) + " " + request.message
            
            # Get document context
            rag_context = document_service.get_context_for_query(
                query=query_for_rag,
                user_id=request.user_id,
                n_results=3
            )
            
            # Get conversation memory context (past conversations)
            memory_context = document_service.get_memory_context(
                user_id=request.user_id,
                query=query_for_rag,
                n_results=2
            )
        except:
            # If RAG fails, continue without context
            pass
        
        # Combine all contexts
        combined_context = ""
        if memory_context:
            combined_context += memory_context + "\n"
        if rag_context:
            combined_context += rag_context
        
        final_context = combined_context if combined_context else None
        
        # Define ticket creation callback
        def create_ticket_callback(problem_summary: str, category: str, priority: str) -> str:
            return create_support_ticket(
                db=db,
                session_id=session_id,
                user_id=request.user_id,
                problem_summary=problem_summary,
                category=category,
                priority=priority
            )
        
        # Generate AI response with function calling capability
        ai_response_data = chat.generate_response(
            message=request.message, 
            conversation_history=history, 
            context=final_context,
            ticket_callback=create_ticket_callback
        )
        
        # Handle different response types
        response_type = ai_response_data.get("type", "text")
        ticket_details = ai_response_data.get("ticket_details", None)
        response_text = ai_response_data["message"]
        
        # Save AI response
        save_message(db, session_id, "assistant", response_text)
        
        # Store conversation in long-term memory (ChromaDB)
        try:
            document_service.add_conversation_to_memory(
                user_id=request.user_id,
                session_id=session_id,
                user_message=request.message,
                bot_response=response_text,
                timestamp=datetime.utcnow().isoformat()
            )
        except Exception as e:
            print(f"Warning: Failed to store conversation in memory: {str(e)}")
        
        return ChatResponse(
            response=response_text,
            session_id=session_id,
            timestamp=datetime.utcnow(),
            response_type=response_type,
            ticket_details=ticket_details
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing chat request: {str(e)}"
        )

@app.post("/sessions", response_model=dict)
async def create_session(user_id: str = "anonymous", title: str = "New Chat", db: Session = Depends(get_db)):
    """Create a new chat session"""
    try:
        session_id = create_chat_session(db, user_id, title)
        return {"session_id": session_id, "message": "Session created successfully"}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating session: {str(e)}"
        )

@app.get("/sessions/{user_id}", response_model=SessionList)
async def get_sessions(user_id: str, db: Session = Depends(get_db)):
    """Get all chat sessions for a user"""
    try:
        sessions = get_user_sessions(db, user_id)
        return SessionList(sessions=sessions)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving sessions: {str(e)}"
        )

@app.get("/chat/{session_id}/history", response_model=ChatHistory)
async def get_session_history(session_id: str, db: Session = Depends(get_db)):
    """Get chat history for a specific session"""
    try:
        messages = get_chat_history(db, session_id)
        chat_messages = [
            {"role": msg["role"], "content": msg["content"], "timestamp": datetime.utcnow()}
            for msg in messages
        ]
        return ChatHistory(session_id=session_id, messages=chat_messages)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving chat history: {str(e)}"
        )

@app.delete("/sessions/{session_id}")
async def delete_session(session_id: str, user_id: str, db: Session = Depends(get_db)):
    """Delete a chat session"""
    try:
        success = delete_chat_session(db, session_id, user_id)
        if success:
            return {"message": "Session deleted successfully"}
        else:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found or access denied"
            )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error deleting session: {str(e)}"
        )

@app.put("/sessions/update_title")
async def update_title(request: TitleUpdateRequest, db: Session = Depends(get_db)):
    """Update session title"""
    try:
        success = update_session_title(db, request.session_id, request.user_id, request.title)
        if success:
            return {"message": "Title updated successfully"}
        else:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found or access denied"
            )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error updating title: {str(e)}"
        )

# ==================== Document Management Endpoints ====================

@app.post("/documents/upload", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    user_id: str = Form(default="admin")
):
    """
    Upload and process a document for RAG.
    Supported formats: PDF, DOCX, TXT
    """
    try:
        # Validate file type
        allowed_extensions = ['.pdf', '.docx', '.txt']
        file_extension = file.filename.split('.')[-1].lower()
        
        if f'.{file_extension}' not in allowed_extensions:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unsupported file type. Allowed types: {', '.join(allowed_extensions)}"
            )
        
        # Read file content
        file_content = await file.read()
        
        if not file_content:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Empty file provided"
            )
        
        # Process and store document
        result = document_service.add_document(
            file_content=file_content,
            filename=file.filename,
            user_id=user_id
        )
        
        return DocumentUploadResponse(
            doc_id=result['doc_id'],
            filename=result['filename'],
            chunks=result['chunks'],
            total_characters=result['total_characters'],
            status=result['status'],
            message="Document uploaded and processed successfully"
        )
        
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error uploading document: {str(e)}"
        )

@app.delete("/documents/{doc_id}", response_model=DocumentDeleteResponse)
async def delete_document(doc_id: str, user_id: Optional[str] = None):
    """
    Delete a document and all its chunks from the database.
    Optionally verify user ownership by providing user_id.
    """
    try:
        result = document_service.delete_document(doc_id, user_id)
        
        return DocumentDeleteResponse(
            doc_id=result['doc_id'],
            chunks_deleted=result['chunks_deleted'],
            status=result['status'],
            message="Document deleted successfully"
        )
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except PermissionError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error deleting document: {str(e)}"
        )

@app.get("/documents", response_model=DocumentListResponse)
async def list_documents(user_id: Optional[str] = None):
    """
    List all documents, optionally filtered by user_id.
    """
    try:
        documents = document_service.list_documents(user_id)
        print(f"Retrieved {len(documents)} documents")
        print(f"Sample document: {documents[0] if documents else 'No documents'}")
        
        return DocumentListResponse(
            documents=documents,
            total=len(documents)
        )
        
    except Exception as e:
        print(f"Error in list_documents endpoint: {str(e)}")
        print(f"Error type: {type(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error listing documents: {str(e)}"
        )

@app.post("/documents/search", response_model=DocumentSearchResponse)
async def search_documents(request: DocumentSearchRequest):
    """
    Search for relevant document chunks based on a query.
    """
    try:
        results = document_service.search_documents(
            query=request.query,
            user_id=request.user_id,
            n_results=request.n_results
        )
        
        return DocumentSearchResponse(
            results=results,
            total=len(results)
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error searching documents: {str(e)}"
        )

# ==================== Ticket Management Endpoints ====================

@app.post("/tickets/create", response_model=TicketResponse)
async def create_ticket_manual(request: TicketCreateRequest, db: Session = Depends(get_db)):
    """Manually create a support ticket"""
    try:
        ticket_id = create_support_ticket(
            db=db,
            session_id=request.session_id,
            user_id=request.user_id,
            problem_summary=request.problem_summary,
            category=request.category,
            priority=request.priority
        )
        
        ticket = get_ticket_by_id(db, ticket_id)
        return ticket
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating ticket: {str(e)}"
        )

@app.get("/tickets", response_model=TicketListResponse)
async def list_tickets(status: Optional[str] = None, db: Session = Depends(get_db)):
    """List all support tickets, optionally filtered by status"""
    try:
        tickets = get_tickets(db, status)
        return TicketListResponse(tickets=tickets, total=len(tickets))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving tickets: {str(e)}"
        )

@app.get("/tickets/{ticket_id}", response_model=TicketResponse)
async def get_ticket(ticket_id: str, db: Session = Depends(get_db)):
    """Get a specific ticket by ID"""
    try:
        ticket = get_ticket_by_id(db, ticket_id)
        if not ticket:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Ticket not found"
            )
        return ticket
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving ticket: {str(e)}"
        )

@app.put("/tickets/{ticket_id}", response_model=TicketResponse)
async def update_ticket(
    ticket_id: str, 
    update_data: TicketUpdateRequest,
    db: Session = Depends(get_db)
):
    """Update ticket details (status, priority, problem_summary, category)"""
    try:
        # Use the new update_ticket_details function for comprehensive updates
        success = update_ticket_details(
            db, 
            ticket_id,
            problem_summary=update_data.problem_summary,
            category=update_data.category,
            priority=update_data.priority,
            status=update_data.status
        )
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Ticket not found"
            )
        
        updated_ticket = get_ticket_by_id(db, ticket_id)
        return updated_ticket
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error updating ticket: {str(e)}"
        )

@app.get("/users/{user_id}/tickets", response_model=TicketListResponse)
async def get_user_tickets_endpoint(user_id: str, db: Session = Depends(get_db)):
    """Get all tickets for a specific user"""
    try:
        tickets = get_user_tickets(db, user_id)
        return TicketListResponse(tickets=tickets, total=len(tickets))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving user tickets: {str(e)}"
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=True)