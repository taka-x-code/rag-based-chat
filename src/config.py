from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # Application Settings
    APP_NAME: str = "RAG_Chatbot_Service"
    DEBUG: bool = True
    PYTHON_VERSION: str = "3.11"

    # LLM Settings
    OPENAI_API_KEY: str = ""  # Must be set in .env

    # Vector Store Settings
    QDRANT_HOST: str = "localhost"
    QDRANT_PORT: int = 6333

    model_config = SettingsConfigDict(env_file=".env")

settings = Settings()
