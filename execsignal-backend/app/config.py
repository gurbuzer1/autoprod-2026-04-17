from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite+aiosqlite:///./execsignal.db"
    SECRET_KEY: str
    SEC_USER_AGENT: str
    OPENAI_API_KEY: str = ""
    CORS_ORIGINS: str = "http://localhost:5173"
    ADMIN_SECRET: str

    @property
    def cors_origins_list(self) -> List[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",")]

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()
