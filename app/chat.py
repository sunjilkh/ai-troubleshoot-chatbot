import google.generativeai as genai
from typing import List, Dict, Optional, Callable
import os
from dotenv import load_dotenv
import json
import hashlib
from datetime import datetime, timedelta
import threading
import time

load_dotenv()

class ResponseCache:
    """Cache for storing question-answer pairs with 30-minute expiration"""
    
    def __init__(self, expiration_minutes: int = 30):
        self.cache = {}  # {question_hash: {'answer': str, 'timestamp': datetime, 'question': str}}
        self.expiration_minutes = expiration_minutes
        self.lock = threading.Lock()
        
        # Start cleanup thread
        self.cleanup_thread = threading.Thread(target=self._cleanup_expired, daemon=True)
        self.cleanup_thread.start()
    
    def _hash_question(self, question: str) -> str:
        """Generate hash for question to use as cache key"""
        return hashlib.md5(question.lower().strip().encode()).hexdigest()
    
    def get(self, question: str) -> Optional[str]:
        """Get cached answer if exists and not expired"""
        with self.lock:
            question_hash = self._hash_question(question)
            if question_hash in self.cache:
                cached_entry = self.cache[question_hash]
                expiration_time = cached_entry['timestamp'] + timedelta(minutes=self.expiration_minutes)
                
                if datetime.now() < expiration_time:
                    # Cache hit - return cached answer
                    return cached_entry['answer']
                else:
                    # Expired - remove it
                    del self.cache[question_hash]
                    return None
            return None
    
    def set(self, question: str, answer: str):
        """Store question-answer pair in cache"""
        with self.lock:
            question_hash = self._hash_question(question)
            self.cache[question_hash] = {
                'question': question,
                'answer': answer,
                'timestamp': datetime.now()
            }
    
    def _cleanup_expired(self):
        """Background thread to cleanup expired cache entries"""
        while True:
            time.sleep(300)  # Check every 5 minutes
            with self.lock:
                current_time = datetime.now()
                expired_keys = []
                
                for key, value in self.cache.items():
                    expiration_time = value['timestamp'] + timedelta(minutes=self.expiration_minutes)
                    if current_time >= expiration_time:
                        expired_keys.append(key)
                
                for key in expired_keys:
                    del self.cache[key]
                
                if expired_keys:
                    print(f"Cache cleanup: Removed {len(expired_keys)} expired entries")
    
    def get_stats(self) -> Dict:
        """Get cache statistics"""
        with self.lock:
            return {
                'total_entries': len(self.cache),
                'cache_keys': list(self.cache.keys())
            }

class Chat:
    def __init__(self):
        # Use the provided API key directly
        GEMINI_API_KEY = "AIzaSyAS5ZW757GjqpRpRGoRk6baZgefO_CdmOs"
        
        # Configure the API
        genai.configure(api_key=GEMINI_API_KEY)
        self.model = genai.GenerativeModel('gemini-2.5-flash')
        
        # Initialize response cache (30 minute expiration)
        self.response_cache = ResponseCache(expiration_minutes=30)
        
        # Define the ticket creation function declaration
        self.create_ticket_function = {
            "name": "create_support_ticket",
            "description": "Create a support ticket when the user's problem cannot be resolved with available documentation or when they explicitly request support. Only use this when the user is clearly unsatisfied or needs escalated support.",
            "parameters": {
                "type": "object",
                "properties": {
                    "problem_summary": {
                        "type": "string",
                        "description": "A clear, concise summary of the user's problem"
                    },
                    "category": {
                        "type": "string",
                        "enum": ["Hardware", "Software", "Network", "General"],
                        "description": "Category of the technical issue"
                    },
                    "priority": {
                        "type": "string", 
                        "enum": ["Low", "Medium", "High"],
                        "description": "Priority level based on urgency and impact"
                    }
                },
                "required": ["problem_summary", "category", "priority"]
            }
        }
        
        # Store function declarations for future use
        self.function_declarations = [self.create_ticket_function]
        
        self.system_prompt = """You are a helpful technical support assistant with memory capabilities.

        RESPONSE GUIDELINES:
        - Format your responses using markdown for better readability:
          * Use **bold** for important terms and emphasis
          * Use bullet points (- or *) for lists
          * Use numbered lists (1., 2., 3.) for steps
          * Use `code` formatting for technical terms, commands, or file names
          * Use headers (## or ###) for sections when appropriate
        - If relevant document context is provided, prioritize using that information and reference the source
        - If past conversation context is provided, use it to maintain continuity and personalization
        - **IMPORTANT**: If you don't have specific information from documents or past conversations to answer the question:
          * Respond: "I apologize, but I'm not trained on this specific topic and don't have this information in my knowledge base."
          * Immediately suggest: "Would you like me to create a support ticket so our team can assist you with this?"
          * Do NOT make up information or provide uncertain answers
        - Remember previous interactions and refer back to them when relevant
        - Always be clear about whether you're answering from documents, past conversations, or general knowledge
        - Be helpful, patient, and professional with users
        
        HANDLING UNKNOWN TOPICS:
        - If the question is about a specialized topic not in your training or documents, immediately say:
          "I apologize, but I'm not trained on this specific topic. Would you like me to create a support ticket for specialized assistance?"
        - Do not attempt to answer if you're uncertain about the accuracy
        
        TICKET CREATION WORKFLOW:
        - When user mentions creating a ticket or asks for support escalation, acknowledge and prepare ticket details
        - Analyze the conversation to understand their problem
        - Suggest: Problem Summary, Category (Hardware/Software/Network/General), Priority (Low/Medium/High)
        - Present the ticket details clearly with markdown formatting:
          "**Problem Summary:** [description]
           **Category:** [category]
           **Priority:** [priority]"
        - Then ask: "Would you like me to create this ticket? Please type 'yes' or 'confirm' to proceed."
        - Wait for explicit confirmation before ticket is actually created
        - After confirmation, the system will automatically create the ticket"""
    
    def generate_response(
        self, 
        message: str, 
        conversation_history: List[Dict[str, str]] = None,
        context: Optional[str] = None,
        ticket_callback: Optional[Callable] = None
    ) -> Dict:
        """Generate a response using Gemini API with optional RAG context and function calling"""
        try:
            # Check if this is a ticket confirmation (skip cache for these)
            is_confirmation = any(word in message.lower() for word in ["yes", "confirm", "create ticket", "ok", "sure", "please create"])
            is_ticket_request = "ticket" in message.lower() or message.strip() == "RAISE_TICKET_REQUEST"
            
            # Check cache for non-ticket questions
            if not is_confirmation and not is_ticket_request:
                cached_answer = self.response_cache.get(message)
                if cached_answer:
                    return {
                        "type": "text",
                        "message": cached_answer + "\n\n*[Cached response - retrieved from memory]*"
                    }
            
            # Build conversation context with system prompt and history
            full_context = self.system_prompt + "\n\n"
            
            # Check if we have any relevant context
            has_relevant_context = bool(context and len(context.strip()) > 50)
            
            # Add context if provided (includes both documents and past conversations)
            if context:
                full_context += f"{context}\n\n"
            else:
                # No context available - inform the AI
                full_context += "=== NO RELEVANT DOCUMENTS OR PAST CONVERSATIONS FOUND ===\n"
                full_context += "IMPORTANT: Since there is no relevant information in the knowledge base, you should:\n"
                full_context += "1. Politely inform the user you don't have this information\n"
                full_context += "2. Immediately offer to create a support ticket\n"
                full_context += "3. Do not attempt to answer with general knowledge for technical support questions\n\n"
            
            # Add current conversation history
            if conversation_history:
                full_context += "=== CURRENT CONVERSATION ===\n"
                for msg in conversation_history:
                    role = msg.get("role", "")
                    content = msg.get("content", "")
                    if role == "user":
                        full_context += f"User: {content}\n"
                    elif role == "assistant":
                        full_context += f"Assistant: {content}\n"
                full_context += "\n"
            
            # Handle special ticket request
            if message.strip() == "RAISE_TICKET_REQUEST":
                full_prompt = full_context + f"User: I would like to raise a support ticket. Please analyze my previous messages in this conversation and prepare a support ticket with appropriate problem summary, category, and priority. Present the details for my review.\nAssistant:"
            else:
                full_prompt = full_context + f"User: {message}\nAssistant:"
            
            # Check if user is confirming ticket creation
            is_confirmation = any(word in message.lower() for word in ["yes", "confirm", "create ticket", "ok", "sure", "please create"])
            
            # Check if there's an awaiting ticket in conversation history
            awaiting_ticket_info = None
            if conversation_history and len(conversation_history) >= 2:
                last_bot_msg = ""
                for msg in reversed(conversation_history):
                    if msg.get("role") == "assistant":
                        last_bot_msg = msg.get("content", "").lower()
                        break
                
                # Check if bot was asking for ticket confirmation
                if ("ticket details" in last_bot_msg or "create this ticket" in last_bot_msg) and is_confirmation:
                    # Extract ticket info from the last bot message
                    awaiting_ticket_info = self._extract_ticket_info_from_context(conversation_history)
            
            # If user is confirming and we have ticket info, create the ticket
            if awaiting_ticket_info and is_confirmation and ticket_callback:
                try:
                    ticket_id = ticket_callback(
                        problem_summary=awaiting_ticket_info.get("problem_summary", "User issue"),
                        category=awaiting_ticket_info.get("category", "General"),
                        priority=awaiting_ticket_info.get("priority", "Medium")
                    )
                    
                    return {
                        "type": "ticket_created",
                        "message": f"✅ **Support Ticket Created Successfully!**\n\n**Ticket ID:** {ticket_id}\n**Problem:** {awaiting_ticket_info.get('problem_summary', '')}\n**Category:** {awaiting_ticket_info.get('category', 'General')}\n**Priority:** {awaiting_ticket_info.get('priority', 'Medium')}\n\nOur support team will review your ticket and get back to you soon. You can reference this ticket ID in future communications.",
                        "ticket_id": ticket_id,
                        "ticket_details": awaiting_ticket_info
                    }
                except Exception as e:
                    return {
                        "type": "error",
                        "message": f"❌ I tried to create a support ticket but encountered an error: {str(e)}. Please try again."
                    }
            
            # Send request to AI
            response = self.model.generate_content(full_prompt)
            
            # Get the response text
            response_text = response.text
            
            # Cache the response for non-ticket questions
            if not is_confirmation and not is_ticket_request:
                self.response_cache.set(message, response_text)
            
            # Regular text response
            return {
                "type": "text",
                "message": response_text
            }
            
        except Exception as e:
            return {
                "type": "error",
                "message": f"Sorry, I encountered an error: {str(e)}. Please try again."
            }
    
    def get_conversation_context(self, messages: List[Dict[str, str]], max_messages: int = 10) -> List[Dict[str, str]]:
        """Get recent conversation context for API calls"""
        return messages[-max_messages:] if len(messages) > max_messages else messages
    
    def _extract_ticket_info_from_context(self, conversation_history: List[Dict[str, str]]) -> Dict:
        """Extract ticket information from conversation context"""
        # Get the last few messages to understand the problem
        problem_summary = "User-reported issue"
        category = "General"
        priority = "Medium"
        
        # Analyze messages to extract problem
        user_messages = []
        for msg in conversation_history[-5:]:  # Last 5 messages
            if msg.get("role") == "user":
                user_messages.append(msg.get("content", ""))
        
        if user_messages:
            # Use the most recent user message as problem summary
            problem_summary = user_messages[-1]
            
            # Determine category based on keywords
            problem_lower = problem_summary.lower()
            if any(word in problem_lower for word in ["headphone", "audio", "sound", "speaker", "microphone"]):
                category = "Hardware"
            elif any(word in problem_lower for word in ["software", "app", "program", "install", "update"]):
                category = "Software"
            elif any(word in problem_lower for word in ["internet", "wifi", "network", "connection"]):
                category = "Network"
            
            # Determine priority
            if any(word in problem_lower for word in ["urgent", "critical", "emergency", "important"]):
                priority = "High"
            elif any(word in problem_lower for word in ["minor", "small", "later"]):
                priority = "Low"
        
        return {
            "problem_summary": problem_summary,
            "category": category,
            "priority": priority
        }
    
    def generate_title(self, message) -> str:
        """Generate a title for the chat session based on initial user message"""
        try:
            prompt = (
                f"""Generate a concise and descriptive title for the following chat message:\n\n
                User: {message}\n"""
            )
            
            response = self.model.generate_content(prompt)
            
            title = response.text.strip().strip('"')
            return title if title else "New Chat"
            
        except Exception as e:
            return "New Chat"