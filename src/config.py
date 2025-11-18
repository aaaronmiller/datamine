from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Database
    database_url: str = "sqlite:///./datamine.db"
    vector_db_path: str = "./chroma_db"

    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_reload: bool = False

    # Data Sources
    claude_code_dir: str = ""
    openai_export_dir: str = ""
    anthropic_export_dir: str = ""
    gemini_export_dir: str = ""

    # Sync Settings
    auto_sync_enabled: bool = True
    sync_interval_hours: int = 24

    # Response Handling
    short_response_threshold: int = 500
    truncate_long_responses: bool = True
    truncate_to_lines: int = 100

    # Embedding Model
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
