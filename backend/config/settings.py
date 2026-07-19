from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "qwen2.5-coder:3b"
    ollama_timeout_seconds: float = 120.0
    database_url: str

    # v0.5 Retrieval Settings
    embedding_model: str = "nomic-embed-text"
    chroma_persist_dir: str = "./chroma_db_data"  # Local folder for vector DB

    # v0.7 AI Provider Settings
    ai_provider: str = "zai"  # Starting provider
    
    # Z.ai (GLM) Settings
    zai_api_key: str = ""
    zai_model: str = "GLM-4.7-Flash"
    zai_base_url: str = "https://api.z.ai/api/paas/v4"
    
    # Groq Settings (OpenAI-compatible)
    groq_api_key: str = ""
    groq_model: str = "llama-3.1-8b-instant"
    groq_base_url: str = "https://api.groq.com/openai/v1"
    
    # Gemini Settings (OpenAI-compatible endpoint)
    gemini_api_key: str = ""
    gemini_model: str = "gemini-1.5-flash"
    gemini_base_url: str = "https://generativelanguage.googleapis.com/v1beta/openai"


settings = Settings()


def get_system_prompt() -> str:
    """Reads the system prompt from a text file to keep logic clean."""
    with open("config/system_prompt.txt", "r", encoding="utf-8") as f:
        return f.read().strip()
