from functools import lru_cache
from pydantic import BaseSettings, Field


class Settings(BaseSettings):
    app_name: str = Field("Vector Notes API", env="APP_NAME")
    api_prefix: str = Field("/api", env="API_PREFIX")
    database_url: str = Field("sqlite:///./data/vector_notes.db", env="DATABASE_URL")
    allow_origins: str = Field("*", env="ALLOW_ORIGINS")
    embedding_backend: str = Field("hash", env="EMBEDDING_BACKEND")
    hash_dimensions: int = Field(384, env="HASH_DIMENSIONS")
    openai_api_key: str | None = Field(default=None, env="OPENAI_API_KEY")
    transformer_model: str | None = Field(default="sentence-transformers/all-MiniLM-L6-v2", env="TRANSFORMER_MODEL")
    debug: bool = Field(False, env="DEBUG")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
