import uuid
from datetime import datetime
from typing import List, Dict
from sqlalchemy.orm import Session
from database import ChatSession, ChatMessage, SupportTicket

def generate_session_id() -> str:
    """Generate a unique session ID"""
    return str(uuid.uuid4())

def create_chat_session(db: Session, user_id: str, title: str = "New Chat") -> str:
    """Create a new chat session"""
    session_id = generate_session_id()
    db_session = ChatSession(
        session_id=session_id,
        user_id=user_id,
        title=title,
        created_at=datetime.utcnow()
    )
    db.add(db_session)
    db.commit()
    db.refresh(db_session)
    return session_id

def save_message(db: Session, session_id: str, role: str, content: str):
    """Save a message to the database"""
    db_message = ChatMessage(
        session_id=session_id,
        role=role,
        content=content,
        timestamp=datetime.utcnow()
    )
    db.add(db_message)
    db.commit()

def get_chat_history(db: Session, session_id: str) -> List[Dict[str, str]]:
    """Get chat history for a session"""
    messages = db.query(ChatMessage).filter(
        ChatMessage.session_id == session_id
    ).order_by(ChatMessage.timestamp).all()
    
    return [{"role": msg.role, "content": msg.content} for msg in messages]

def get_user_sessions(db: Session, user_id: str) -> List[ChatSession]:
    """Get all chat sessions for a user"""
    return db.query(ChatSession).filter(
        ChatSession.user_id == user_id
    ).order_by(ChatSession.created_at.desc()).all()

def delete_chat_session(db: Session, session_id: str, user_id: str) -> bool:
    """Delete a chat session and all its messages"""
    # First delete all messages
    db.query(ChatMessage).filter(ChatMessage.session_id == session_id).delete()
    
    # Then delete the session
    session = db.query(ChatSession).filter(
        ChatSession.session_id == session_id,
        ChatSession.user_id == user_id
    ).first()
    
    if session:
        db.delete(session)
        db.commit()
        return True
    return False

def update_session_title(db: Session, session_id: str, user_id: str, title: str) -> bool:
    """Update the title of a chat session"""
    session = db.query(ChatSession).filter(
        ChatSession.session_id == session_id,
        ChatSession.user_id == user_id
    ).first()
    
    if session:
        session.title = title
        db.commit()
        return True
    return False

# ==================== Ticket Management Functions ====================

def generate_ticket_id() -> str:
    """Generate a unique ticket ID"""
    return f"TKT-{str(uuid.uuid4())[:8].upper()}"

def create_support_ticket(
    db: Session, 
    session_id: str, 
    user_id: str, 
    problem_summary: str,
    conversation_context: str = "",
    category: str = "General",
    priority: str = "Medium"
) -> str:
    """Create a new support ticket"""
    ticket_id = generate_ticket_id()
    
    # Get conversation context if not provided
    if not conversation_context:
        messages = get_chat_history(db, session_id)
        conversation_context = "\n".join([
            f"{msg['role']}: {msg['content']}" for msg in messages
        ])
    
    db_ticket = SupportTicket(
        ticket_id=ticket_id,
        session_id=session_id,
        user_id=user_id,
        problem_summary=problem_summary,
        conversation_context=conversation_context,
        category=category,
        priority=priority,
        status="Open",
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    
    db.add(db_ticket)
    db.commit()
    db.refresh(db_ticket)
    
    return ticket_id

def get_tickets(db: Session, status: str = None) -> List[SupportTicket]:
    """Get all tickets, optionally filtered by status"""
    query = db.query(SupportTicket)
    
    if status:
        query = query.filter(SupportTicket.status == status)
    
    return query.order_by(SupportTicket.created_at.desc()).all()

def get_user_tickets(db: Session, user_id: str) -> List[SupportTicket]:
    """Get all tickets for a specific user"""
    return db.query(SupportTicket).filter(
        SupportTicket.user_id == user_id
    ).order_by(SupportTicket.created_at.desc()).all()

def update_ticket_status(db: Session, ticket_id: str, status: str, priority: str = None) -> bool:
    """Update ticket status and optionally priority"""
    ticket = db.query(SupportTicket).filter(
        SupportTicket.ticket_id == ticket_id
    ).first()
    
    if ticket:
        ticket.status = status
        if priority:
            ticket.priority = priority
        ticket.updated_at = datetime.utcnow()
        db.commit()
        return True
    return False

def update_ticket_details(
    db: Session, 
    ticket_id: str, 
    problem_summary: str = None,
    category: str = None,
    priority: str = None,
    status: str = None
) -> bool:
    """Update ticket details (problem_summary, category, priority, status)"""
    ticket = db.query(SupportTicket).filter(
        SupportTicket.ticket_id == ticket_id
    ).first()
    
    if ticket:
        if problem_summary:
            ticket.problem_summary = problem_summary
        if category:
            ticket.category = category
        if priority:
            ticket.priority = priority
        if status:
            ticket.status = status
        ticket.updated_at = datetime.utcnow()
        db.commit()
        return True
    return False

def get_ticket_by_id(db: Session, ticket_id: str) -> SupportTicket:
    """Get a specific ticket by ID"""
    return db.query(SupportTicket).filter(
        SupportTicket.ticket_id == ticket_id
    ).first()