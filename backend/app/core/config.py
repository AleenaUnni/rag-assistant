from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/rag_assistant"
    supabase_url: str = ""
    supabase_key: str = ""
    gemini_api_key: str = ""
    jwt_secret: str = "change-me-to-a-random-secret"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 1440
    embedding_model: str = "gemini-embedding-001"
    embedding_dimension: int = 768
    llm_model: str = "gemini-2.0-flash"
    chunk_size: int = 500
    chunk_overlap: int = 50
    webhook_url: str = ""
    rate_limit: str = "10/minute"
    admin_email: str = "admin@example.com"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
