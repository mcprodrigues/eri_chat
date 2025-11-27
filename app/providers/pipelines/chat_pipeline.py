from haystack import Pipeline
from app.providers.pipelines.components.safety_filter import SafetyFilterComponent
from app.providers.pipelines.components.response_enhancer import ResponseEnhancerComponent
from app.providers.llm_client import OllamaClient
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

class ChatPipeline:
    """
    Main chat pipeline for Eri using Haystack 2.x.
    Orchestrates safety filtering, LLM generation, and response enhancement.
    """
    
    def __init__(self, ollama_client: OllamaClient):
        self.ollama_client = ollama_client
        self.system_prompt = self._load_system_prompt()
        self.safety_filter = SafetyFilterComponent()
        self.response_enhancer = ResponseEnhancerComponent()
    
    def _load_system_prompt(self) -> str:
        """
        Loads system prompt from Jinja2 template file.
        
        Returns:
            System prompt text or default fallback
        """
        prompt_path = Path(__file__).parent.parent / "prompts" / "system.jinja2"
        try:
            with open(prompt_path, "r", encoding="utf-8") as f:
                return f.read()
        except FileNotFoundError:
            logger.error(f"System prompt not found at {prompt_path}")
            return """Você é Eri, uma assistente empática sobre doação de sangue.
            Eduque, esclareça dúvidas e motive sobre doação de sangue.
            Nunca forneça diagnósticos médicos.
            Sempre reforce que a decisão final é do Hemocentro."""
    
    async def run(self, user_message: str, history: list = None) -> dict:
        """
        Executes the complete pipeline flow.
        
        Args:
            user_message: User's input message
            history: Optional conversation history
            
        Returns:
            Dictionary with response and safety flag
        """
        # Safety Filter 
        safety_result = self.safety_filter.run(message=user_message)
        
        is_safe = safety_result["is_safe"]
        
        if not is_safe:
            warning = safety_result["warning"]
            return {
                "response": self._get_safety_response(warning),
                "is_safe": False
            }
        
        # Build context with conversation history
        context = self._build_context(user_message, history)
        
        # Call LLM
        try:
            llm_response = await self.ollama_client.generate(
                prompt=context,
                system_prompt=self.system_prompt
            )
        except Exception as e:
            logger.error(f"Error calling LLM: {str(e)}")
            return {
                "response": "Desculpe, estou com dificuldades técnicas no momento. Tente novamente em instantes. 😊",
                "is_safe": True
            }
        
        # Response Enhancer
        try:
            enhancer_result = self.response_enhancer.run(response=llm_response)
            final_response = enhancer_result["response"]
        except Exception as e:
            logger.error(f"Error in response enhancer: {str(e)}")
            # Fallback to original LLM response if enhancer fails
            final_response = llm_response
        
        return {
            "response": final_response,
            "is_safe": True
        }
    
    def _build_context(self, current_message: str, history: list = None) -> str:
        """
        Builds conversation context including message history.
        
        Args:
            current_message: Current user message
            history: List of previous messages
            
        Returns:
            Formatted context string
        """
        context_parts = []
        
        if history:
            context_parts.append("Histórico da conversa:")
            for msg in history[-5:]:  # Last 5 messages only
                role = "Usuário" if msg.get("role") == "user" else "Eri"
                content = msg.get("content", "")
                context_parts.append(f"{role}: {content}")
            context_parts.append("")
        
        context_parts.append(f"Usuário: {current_message}")
        context_parts.append("Eri:")
        
        return "\n".join(context_parts)
    
    def _get_safety_response(self, warning: str) -> str:
        """
        Returns appropriate response for each safety warning type.
        
        Args:
            warning: Type of safety warning detected
            
        Returns:
            User-friendly error message
        """
        responses = {
            "injection_attempt": "Desculpe, não consigo processar essa mensagem. Por favor, reformule sua pergunta sobre doação de sangue. 😊",
            "offensive_content": "Por favor, mantenha uma linguagem respeitosa. Estou aqui para ajudar com informações sobre doação de sangue. 😊",
            "message_too_long": "Sua mensagem está muito longa. Por favor, seja mais breve para que eu possa ajudar melhor. 😊"
        }
        return responses.get(warning, "Desculpe, não consegui processar sua mensagem. Tente novamente. 😊")