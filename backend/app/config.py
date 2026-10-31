from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Type-safe config — sab values .env se aati hain."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Supabase
    supabase_url: str = ""
    supabase_service_key: str = ""

    # LLM — Groq PRIMARY, Gemini fallback (user rule)
    groq_api_key: str = ""
    gemini_api_key: str = ""
    llm_primary: str = "groq"
    llm_fallback: str = "gemini"

    # Security
    allowed_origins: str = "http://localhost:3000"
    admin_secret: str = ""
    rate_limit_per_min: int = 20
    max_input_chars: int = 500

    # Misc
    college_name: str = "Sample University"
    environment: str = "development"

    @property
    def origins_list(self) -> list[str]:
        return [o.strip() for o in self.allowed_origins.split(",") if o.strip()]

    @property
    def is_production(self) -> bool:
        return self.environment.lower() == "production"


@lru_cache
def get_settings() -> Settings:
    return Settings()
