import os
from dotenv import load_dotenv
from typing import Dict, Any

load_dotenv()

class Config:
    """Configuration class for the AI Agent Browser System"""
    
    # Browser Configuration
    BROWSER_HEADLESS = os.getenv("BROWSER_HEADLESS", "false").lower() == "true"
    BROWSER_TIMEOUT = int(os.getenv("BROWSER_TIMEOUT", "30000"))
    BROWSER_USER_AGENT = os.getenv("BROWSER_USER_AGENT", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
    
    # AI Service URLs
    AI_SERVICES = {
        "chatgpt": {
            "url": "https://chat.openai.com",
            "api_url": "https://api.openai.com/v1",
            "enabled": True
        },
        "claude": {
            "url": "https://claude.ai",
            "api_url": "https://api.anthropic.com/v1",
            "enabled": True
        },
        "gemini": {
            "url": "https://gemini.google.com",
            "api_url": "https://generativelanguage.googleapis.com",
            "enabled": True
        },
        "deepseek": {
            "url": "https://chat.deepseek.com",
            "api_url": "https://api.deepseek.com/v1",
            "enabled": True
        }
    }
    
    # API Keys (from environment variables)
    API_KEYS = {
        "openai": os.getenv("OPENAI_API_KEY"),
        "anthropic": os.getenv("ANTHROPIC_API_KEY"),
        "google": os.getenv("GOOGLE_API_KEY"),
        "deepseek": os.getenv("DEEPSEEK_API_KEY")
    }
    
    # Web Scraping Configuration
    SCRAPING_DELAY = float(os.getenv("SCRAPING_DELAY", "2.0"))
    MAX_RETRIES = int(os.getenv("MAX_RETRIES", "3"))
    
    # Server Configuration
    HOST = os.getenv("HOST", "0.0.0.0")
    PORT = int(os.getenv("PORT", "8000"))
    DEBUG = os.getenv("DEBUG", "false").lower() == "true"
    
    # Database Configuration (optional)
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///ai_agent.db")
    
    # Logging Configuration
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE = os.getenv("LOG_FILE", "ai_agent.log")
    
    @classmethod
    def get_ai_service_config(cls, service_name: str) -> Dict[str, Any]:
        """Get configuration for a specific AI service"""
        return cls.AI_SERVICES.get(service_name.lower(), {})
    
    @classmethod
    def is_service_enabled(cls, service_name: str) -> bool:
        """Check if a specific AI service is enabled"""
        service_config = cls.get_ai_service_config(service_name)
        return service_config.get("enabled", False)
    
    @classmethod
    def get_api_key(cls, service_name: str) -> str:
        """Get API key for a specific service"""
        return cls.API_KEYS.get(service_name.lower(), "")