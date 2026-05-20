from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = Field(default="customer-assist-mvp0-plus", alias="APP_NAME")
    app_env: str = Field(default="dev", alias="APP_ENV")
    app_host: str = Field(default="127.0.0.1", alias="APP_HOST")
    app_port: int = Field(default=8000, alias="APP_PORT")
    embedding_mode: str = Field(default="fallback", alias="EMBEDDING_MODE")
    reranking_mode: str = Field(default="fallback", alias="RERANKING_MODE")
    embedding_provider: str = Field(default="fallback", alias="EMBEDDING_PROVIDER")
    reranker_provider: str = Field(default="fallback", alias="RERANKER_PROVIDER")
    openrouter_api_key: str = Field(default="", alias="OPENROUTER_API_KEY")
    openrouter_base_url: str = Field(default="https://openrouter.ai/api/v1", alias="OPENROUTER_BASE_URL")
    openai_api_key: str = Field(default="", alias="OPENAI_API_KEY")
    openai_base_url: str = Field(default="", alias="OPENAI_BASE_URL")
    openrouter_embedding_model: str = Field(
        default="sentence-transformers/all-MiniLM-L6-v2",
        alias="OPENROUTER_EMBEDDING_MODEL",
    )
    openrouter_reranker_model: str = Field(
        default="google/gemma-3-4b-it:free",
        alias="OPENROUTER_RERANKER_MODEL",
    )
    ollama_base_url: str = Field(default="http://127.0.0.1:11434", alias="OLLAMA_BASE_URL")
    ollama_embedding_model: str = Field(default="qwen3-embedding:0.6b", alias="OLLAMA_EMBEDDING_MODEL")
    provider_timeout_sec: float = Field(default=8.0, alias="PROVIDER_TIMEOUT_SEC")

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


settings = Settings()

APP_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = APP_DIR.parent
CONFIG_DIR = APP_DIR / "config"
DATA_DIR = PROJECT_ROOT / "data"
INDEX_DIR = DATA_DIR / "index"
VERSIONS_DIR = DATA_DIR / "versions"
