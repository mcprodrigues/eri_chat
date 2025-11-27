from haystack import component
from typing import Dict, Any
import random
import re
import logging

logger = logging.getLogger(__name__)

@component
class ResponseEnhancerComponent:
    """
    Post-processes LLM responses to ensure quality and add motivational messages.
    Removes medical prescriptive language and ensures disclaimers are present.
    """
    
    def __init__(self):
        # Motivational messages to encourage blood donation
        self.motivational_messages = [
            "\n\n💝 Doar sangue é um ato de amor que salva vidas!",
            "\n\n🩸 Cada doação pode ajudar até 4 pessoas - você faz a diferença!",
            "\n\n❤️ Sua doação é um presente de vida para quem mais precisa!",
            "\n\n🌟 Doar sangue é ser herói no dia a dia!",
            "\n\n💪 Juntos, podemos manter os estoques sempre abastecidos!"
        ]
        
        self.medical_replacements = {
            "você deve": "você pode considerar",
            "recomendo que": "é comum que",
            "seu diagnóstico": "sua situação",
            "você tem": "você menciona ter",
            "está doente": "não está se sentindo bem",
            "tratamento para": "situação relacionada a"
        }
    
    @component.output_types(response=str, enhanced=bool)
    def run(self, response: str) -> Dict[str, Any]:
        """
        Enhances the LLM response by adding motivational messages and disclaimers.
        
        Args:
            response: Raw response from the LLM
            
        Returns:
            Dictionary with enhanced response and enhancement flag
        """
        enhanced_response = response
        
        # Remove overly medical/prescriptive language
        for medical_term, replacement in self.medical_replacements.items():
            if medical_term.lower() in enhanced_response.lower():
                enhanced_response = re.sub(
                    medical_term, 
                    replacement, 
                    enhanced_response, 
                    flags=re.IGNORECASE
                )
                logger.info(f"Replaced medical term: {medical_term}")
        
        # Add motivational message if not already present
        if not any(msg in enhanced_response for msg in self.motivational_messages):
            motivational = random.choice(self.motivational_messages)
            enhanced_response += motivational
        
        # Ensure disclaimer is present in responses about donation eligibility
        aptitude_keywords = ["pode doar", "apto", "impedimento", "aguardar", "período"]
        has_aptitude_info = any(keyword in enhanced_response.lower() for keyword in aptitude_keywords)
        
        disclaimer = ("\n\nLembre-se: esta é apenas uma orientação informativa. "
                    "A avaliação final será feita pela equipe do Hemocentro.")
        
        if has_aptitude_info and disclaimer not in enhanced_response:
            enhanced_response += disclaimer
        
        return {
            "response": enhanced_response.strip(),
            "enhanced": True
        }