from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "AI Tender Analysis Service"
    ENVIRONMENT: str = "dev"

    DATABASE_URL: str

    LLM_PROVIDER: str = "ollama"
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    LLM_MODEL: str = "qwen3:8b"
    EMBEDDING_MODEL: str = "mxbai-embed-large"

    # Public demonstration policy defaults; configure independently for your organization.
    PUBLIC_MARGIN_PERCENT: float = 0.0
    PUBLIC_HIGH_EFFORT_HJ: float = 100.0
    PUBLIC_HIGH_BUDGET: float = 50000.0
    PUBLIC_PREMIUM_MIN_BUDGET: float = 0.0
    PUBLIC_RISK_THRESHOLD: int = 3
    PUBLIC_GO_THRESHOLD: float = 3.0
    PUBLIC_RESOURCE_API_HJ: float = 0.0
    PUBLIC_RESOURCE_MICROSERVICES_HJ: float = 0.0
    PUBLIC_RESOURCE_AUTH_HJ: float = 0.0
    PUBLIC_RESOURCE_INTEGRATION_HJ: float = 0.0
    PUBLIC_RESOURCE_AI_HJ: float = 0.0
    PUBLIC_RESOURCE_REPORTING_HJ: float = 0.0
    PUBLIC_RESOURCE_MIGRATION_HJ: float = 0.0

    STORAGE_DIR: str = "storage"
    INPUT_DIR: str = "storage/inputs"
    OUTPUT_DIR: str = "storage/outputs"

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()