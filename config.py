# backend/app/config.py
from typing import List, Optional, Union
import json
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, field_validator

class Settings(BaseSettings):
    # --- App / DB ---
    DATABASE_URL: str = "sqlite:///./hr_agent.db"

    # --- CORS ---
    # Accepts "*", JSON list string '["http://..."]', or comma-separated string
    CORS_ORIGINS: Union[List[str], str] = Field(default="*")

    # --- Azure OpenAI ---
    AZURE_OPENAI_ENDPOINT: str = ""
    AZURE_OPENAI_API_KEY: str = ""
    AZURE_OPENAI_API_VERSION: str = "2025-01-01-preview"
    AZURE_OPENAI_DEPLOYMENT: str = "gpt-4.1"
    AZURE_OPENAI_EMBEDDINGS_DEPLOYMENT: Optional[str] = None  # e.g. "text-embedding-3-large"

    # --- SMTP (optional; ignored if blank) ---
    SMTP_HOST: Optional[str] = None
    SMTP_PORT: Optional[int] = None
    SMTP_USER: Optional[str] = None
    SMTP_PASS: Optional[str] = None
    SMTP_FROM: Optional[str] = None
    SMTP_FROM_NAME: Optional[str] = "Agentic HR"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",  # ignore unknown env vars instead of failing
    )

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors(cls, v):
        if v is None:
            return ["*"]
        if isinstance(v, list):
            return v
        # str
        s = str(v).strip()
        if s == "*":
            return ["*"]
        # JSON-style list
        if s.startswith("[") and s.endswith("]"):
            try:
                parsed = json.loads(s)
                if isinstance(parsed, list):
                    return [str(x).strip() for x in parsed]
            except Exception:
                pass
        # Comma-separated list
        return [x.strip() for x in s.split(",") if x.strip()]

settings = Settings()
