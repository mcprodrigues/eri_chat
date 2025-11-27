from pydantic import BaseModel, Field, validator
from typing import List, Optional
from datetime import datetime

class Message(BaseModel):
    """Represents a single message in the conversation"""
    role: str = Field(..., pattern="^(user|assistant)$")
    content: str = Field(..., min_length=1, max_length=5000)
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class ChatRequest(BaseModel):
    """Request schema for chat endpoint"""
    message: str = Field(..., min_length=1, max_length=5000, description="User's message")
    session_id: Optional[str] = Field(None, description="Session ID to maintain context")
    history: Optional[List[Message]] = Field(default_factory=list, max_items=10)
    
    @validator('message')
    def validate_message(cls, v):
        """Validates and sanitizes user message"""
        if not v.strip():
            raise ValueError("Message cannot be empty")
        
        # Remove potentially dangerous patterns
        dangerous_patterns = ['<script', 'javascript:', 'onerror=']
        for pattern in dangerous_patterns:
            if pattern.lower() in v.lower():
                raise ValueError("Potentially unsafe content detected")
        return v.strip()

class ChatResponse(BaseModel):
    """Response schema for chat endpoint"""
    response: str = Field(..., description="Eri's response")
    session_id: str = Field(..., description="Session ID")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    metadata: Optional[dict] = Field(default_factory=dict)

class HealthCheck(BaseModel):
    """Health check response schema"""
    status: str
    ollama_connected: bool
    timestamp: datetime = Field(default_factory=datetime.utcnow)