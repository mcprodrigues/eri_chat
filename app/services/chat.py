from typing import List, Optional, Dict, Any
from app.providers.pipelines.chat_pipeline import ChatPipeline
from app.providers.llm_client import OllamaClient
from app.schemas.chat import Message, ChatRequest, ChatResponse
import uuid
import logging

logger = logging.getLogger(__name__)

class ChatService:
    """
    Business logic layer for chat operations.
    Manages conversation flow, session handling, and pipeline orchestration.
    """
    
    def __init__(self):
        self.ollama_client = OllamaClient()
        self.chat_pipeline = ChatPipeline(self.ollama_client)
        self.sessions: Dict[str, List[Message]] = {}
    
    async def process_message(self, request: ChatRequest) -> ChatResponse:
        """
        Processes user message through the chat pipeline.
        
        Args:
            request: ChatRequest containing message and optional session info
            
        Returns:
            ChatResponse with Eri's response
        """
        # Generate or retrieve session ID
        session_id = request.session_id or str(uuid.uuid4())
        
        # Retrieve conversation history
        history = self._get_session_history(session_id, request.history)
        
        # Convert Message objects to dict for pipeline
        history_dicts = [{"role": msg.role, "content": msg.content} for msg in history]
        
        # Execute pipeline
        try:
            result = await self.chat_pipeline.run(
                user_message=request.message,
                history=history_dicts
            )
            
            response_text = result.get("response", "")
            
            # Update session history
            self._update_session_history(session_id, request.message, response_text)
            
            return ChatResponse(
                response=response_text,
                session_id=session_id,
                metadata={
                    "is_safe": result.get("is_safe", True),
                    "message_count": len(self.sessions.get(session_id, []))
                }
            )
            
        except Exception as e:
            logger.error(f"Error processing message: {str(e)}")
            return ChatResponse(
                response="Desculpe, ocorreu um erro ao processar sua mensagem. Por favor, tente novamente. 😊",
                session_id=session_id,
                metadata={"error": str(e)}
            )
    
    def _get_session_history(self, session_id: str, request_history: Optional[List[Message]]) -> List[Message]:
        """
        Retrieves conversation history for a session.
        
        Args:
            session_id: Unique session identifier
            request_history: Optional history provided in request
            
        Returns:
            List of Message objects
        """
        # Use request history if provided, otherwise use stored session
        if request_history:
            return request_history
        return self.sessions.get(session_id, [])
    
    def _update_session_history(self, session_id: str, user_message: str, assistant_response: str):
        """
        Updates session history with new messages.
        
        Args:
            session_id: Unique session identifier
            user_message: User's message
            assistant_response: Eri's response
        """
        if session_id not in self.sessions:
            self.sessions[session_id] = []
        
        # Add user message
        self.sessions[session_id].append(
            Message(role="user", content=user_message)
        )
        
        # Add assistant response
        self.sessions[session_id].append(
            Message(role="assistant", content=assistant_response)
        )
        
        # Keep only last 10 messages (MAX_HISTORY_LENGTH)
        self.sessions[session_id] = self.sessions[session_id][-10:]
    
    async def clear_session(self, session_id: str) -> bool:
        """
        Clears conversation history for a session.
        
        Args:
            session_id: Unique session identifier
            
        Returns:
            True if session was cleared, False if not found
        """
        if session_id in self.sessions:
            del self.sessions[session_id]
            logger.info(f"Session {session_id} cleared")
            return True
        return False
    
    async def health_check(self) -> Dict[str, Any]:
        """
        Performs health check on chat service and dependencies.
        
        Returns:
            Dictionary with health status information
        """
        ollama_healthy = await self.ollama_client.health_check()
        
        return {
            "status": "healthy" if ollama_healthy else "degraded",
            "ollama_connected": ollama_healthy,
            "active_sessions": len(self.sessions)
        }