import httpx
import json
from typing import Dict, Any, Optional
from app.settings import settings
import logging

logger = logging.getLogger(__name__)

class OllamaClient:
    """
    Client for interacting with Ollama API.
    Handles communication with the LLM and error management.
    """
    
    def __init__(self):
        self.base_url = settings.OLLAMA_BASE_URL
        self.model = settings.OLLAMA_MODEL
        self.timeout = settings.OLLAMA_TIMEOUT
        
    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = settings.TEMPERATURE,
        max_tokens: int = settings.MAX_TOKENS
    ) -> str:
        """
        Generates response using Ollama API.
        
        Args:
            prompt: User prompt to send to the model
            system_prompt: System instructions for the model
            temperature: Sampling temperature (0.0 to 1.0)
            max_tokens: Maximum tokens to generate
            
        Returns:
            Generated text response
            
        Raises:
            Exception: If communication with Ollama fails
        """
        url = f"{self.base_url}/api/generate"
        
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens
            }
        }
        
        if system_prompt:
            payload["system"] = system_prompt
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                logger.info(f"Sending request to Ollama: {self.model}")
                response = await client.post(url, json=payload)
                response.raise_for_status()
                
                result = response.json()
                generated_text = result.get("response", "")
                
                logger.info(f"Response received from Ollama (length: {len(generated_text)})")
                return generated_text
                
        except httpx.TimeoutException:
            logger.error("Timeout connecting to Ollama")
            raise Exception("Service took too long to respond. Please try again.")
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error from Ollama: {e.response.status_code}")
            raise Exception(f"Error communicating with model: {e.response.status_code}")
        except Exception as e:
            logger.error(f"Unexpected error calling Ollama: {str(e)}")
            raise Exception("Error processing your message. Please try again.")
    
    async def health_check(self) -> bool:
        """
        Checks if Ollama service is accessible.
        
        Returns:
            True if service is healthy, False otherwise
        """
        try:
            async with httpx.AsyncClient(timeout=120) as client:
                response = await client.get(f"{self.base_url}/api/tags")
                return response.status_code == 200
        except:
            return False