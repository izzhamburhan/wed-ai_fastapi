from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "postgresql://postgres:root@localhost:5432/wedding_cards"
    
    # API
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:3001"]
    
    # LLM
    OPENAI_API_KEY: str = ""
    OPENAI_BASE_URL: str = ""  # For OpenAI-compatible APIs like DeepSeek
    LLM_MODEL: str = "gpt-4-turbo-preview"  # Default model
    
    # Storage
    STORAGE_PROVIDER: str = "s3"
    AWS_ACCESS_KEY_ID: str = "AKIA5SEW4asd323dqs"
    AWS_SECRET_ACCESS_KEY: str = "3h7LzYg+KixFNzDsadsadadasda+"
    AWS_BUCKET_NAME: str = "wedding-caasdas"
    AWS_REGION: str = "ap-southeast-1"
    
    # Cloudinary (alternative)
    CLOUDINARY_CLOUD_NAME: str = ""
    CLOUDINARY_API_KEY: str = ""
    CLOUDINARY_API_SECRET: str = ""
    
    # Email
    EMAIL_PROVIDER: str = "sendgrid"
    SENDGRID_API_KEY: str = ""
    FROM_EMAIL: str = "maizzham01@gmail.com"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379"
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
