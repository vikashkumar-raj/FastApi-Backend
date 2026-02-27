import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache
from typing import Optional
from dotenv import load_dotenv

# .env file load karna mandatory hai
load_dotenv()

class Settings(BaseSettings):
    # Mandatory Variables (Must be in .env)
    GEMINI_API_KEY: str
    FINNHUB_API_KEY: str
    
    # MongoDB Settings
    MONGO_URL: str = "mongodb://localhost:27017"
    DB_NAME: str = "techmist" 
    
    # App Settings
    DATABASE_URL: str = "sqlite:///./test.db"
    ENVIRONMENT: str = "production"

    # Pydantic v2 configuration
    model_config = SettingsConfigDict(
        env_file=".env", 
        extra="ignore",
        env_file_encoding="utf-8"
    )

@lru_cache()
def get_settings():
    return Settings()

# Global settings instance
settings = get_settings()