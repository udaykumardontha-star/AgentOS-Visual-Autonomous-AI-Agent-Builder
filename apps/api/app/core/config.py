from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "AgentOS"
    database_url: str = "postgresql+psycopg://agentos:agentos@postgres:5432/agentos"
    redis_url: str = "redis://redis:6379/0"
    chroma_host: str = "chromadb"
    chroma_port: int = 8000
    anthropic_api_key: str | None = None
    tavily_api_key: str | None = None
    sendgrid_api_key: str | None = None
    sendgrid_from_email: str = "agentos@example.com"
    frontend_origin: str = "http://localhost:3000"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
