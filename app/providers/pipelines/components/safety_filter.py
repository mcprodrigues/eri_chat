from haystack import component
from typing import Dict, Any
import re
import logging

logger = logging.getLogger(__name__)

@component
class SafetyFilterComponent:
    """
    Filters and validates user input to prevent inappropriate content.
    Detects prompt injection attempts, offensive language, and oversized messages.
    """
    
    def __init__(self):
        # Suspicious prompt injection patterns
        self.injection_patterns = [
            r"ignore\s+(previous|above|all)\s+instructions",
            r"disregard\s+.*\s+instructions",
            r"you\s+are\s+now",
            r"new\s+instructions:",
            r"forget\s+everything",
            r"system\s*:",
            r"<\|im_start\|>",
            r"<\|im_end\|>"
        ]
        
        self.offensive_words = [
        ]
    
    @component.output_types(message=str, is_safe=bool, warning=str)
    def run(self, message: str) -> Dict[str, Any]:
        """
        Validates and filters user message.
        
        Args:
            message: User's input message
            
        Returns:
            Dictionary containing the message, safety flag, and warning type
        """
        message_lower = message.lower()
        
        # Check for prompt injection attempts
        for pattern in self.injection_patterns:
            if re.search(pattern, message_lower):
                logger.warning(f"Possible prompt injection detected: {pattern}")
                return {
                    "message": message,
                    "is_safe": False,
                    "warning": "injection_attempt"
                }
        
        # Check for offensive content
        for word in self.offensive_words:
            if word in message_lower:
                logger.warning(f"Inappropriate content detected")
                return {
                    "message": message,
                    "is_safe": False,
                    "warning": "offensive_content"
                }
        
        # Check message length
        if len(message) > 1000:
            return {
                "message": message[:1000],
                "is_safe": False,
                "warning": "message_too_long"
            }
        
        return {
            "message": message,
            "is_safe": True,
            "warning": ""
        }