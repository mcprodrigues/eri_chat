from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    """
    Application settings and configuration.
    All environment variables can be overridden via .env file.
    """
    
    # API Configuration
    API_TITLE: str = "Eri - Chat de Doação de Sangue"
    API_VERSION: str = "1.0.0"
    API_DESCRIPTION: str = "Sistema de conscientização sobre doação de sangue"
    
    # Ollama Configuration
    OLLAMA_BASE_URL: str = "http://172.18.9.180:11434"
    OLLAMA_MODEL: str = "mistral-nemo:12b"
    OLLAMA_TIMEOUT: int = 120
    
    # Chat Configuration
    MAX_MESSAGE_LENGTH: int = 1000
    MAX_HISTORY_LENGTH: int = 10
    TEMPERATURE: float = 0.7
    MAX_TOKENS: int = 500
    
    # Security
    RATE_LIMIT_PER_MINUTE: int = 10
    ENABLE_SAFETY_FILTERS: bool = True
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: Optional[str] = "eri_chat.log"
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()