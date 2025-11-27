from fastapi import APIRouter, HTTPException, status
from app.schemas.chat import ChatRequest, ChatResponse, HealthCheck
from app.services.chat import ChatService
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/chat", tags=["chat"])

# Initialize chat service (use dependency injection in production)
chat_service = ChatService()

@router.post("/message", response_model=ChatResponse, status_code=status.HTTP_200_OK)
async def send_message(request: ChatRequest) -> ChatResponse:
    """
    Sends a message to Eri and receives a response.
    
    Args:
        request: ChatRequest with user message and optional session info
        
    Returns:
        ChatResponse with Eri's response
        
    Raises:
        HTTPException: If message processing fails
    """
    try:
        logger.info(f"Processing message for session: {request.session_id or 'new'}")
        response = await chat_service.process_message(request)
        return response
    except Exception as e:
        logger.error(f"Error in send_message endpoint: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process message"
        )

@router.delete("/session/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
async def clear_session(session_id: str):
    """
    Clears conversation history for a specific session.
    
    Args:
        session_id: Unique session identifier
        
    Raises:
        HTTPException: If session not found
    """
    success = await chat_service.clear_session(session_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )

@router.get("/health", response_model=HealthCheck, status_code=status.HTTP_200_OK)
async def health_check() -> HealthCheck:
    """
    Checks health status of chat service and dependencies.
    
    Returns:
        HealthCheck with status information
    """
    health_info = await chat_service.health_check()
    
    return HealthCheck(
        status=health_info["status"],
        ollama_connected=health_info["ollama_connected"],
        timestamp=datetime.utcnow()
    )