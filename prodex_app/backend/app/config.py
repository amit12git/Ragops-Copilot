from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    app_name: str = "RAGOps Copilot"
    env: str = "dev"
    openai_api_key: str = Field(default="")
    openai_model: str = "gpt-4.1-mini"
    pinecone_api_key: str = Field(default="")
    pinecone_index_name: str = "ragops-index"
    pinecone_namespace: str = "default"
    redis_url: str = "redis://localhost:6379/0"
    vector_dimension: int = 1536
    chunk_size: int = 1200
    chunk_overlap: int = 200
    similarity_top_k: int = 8
    enable_tools: bool = False
    allowed_tool_base_url: str = "http://localhost:9000"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


settings = Settings()
