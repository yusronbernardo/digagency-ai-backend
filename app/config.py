import os
from dotenv import load_dotenv

load_dotenv()


def _clean(val: str | None, default: str = "") -> str:
    if not val:
        return default
    return val.replace("\ufeff", "").strip().strip('"').strip("'")


_default_db = (
    "sqlite:////tmp/local_dev.db" if os.getenv("VERCEL") else "sqlite:///./local_dev.db"
)


class Settings:
    APP_NAME: str = "AI Business Automation & Data API"
    DATABASE_URL: str = _clean(
        os.getenv("DATABASE_URL"),
        _default_db,
    )
    LLM_PROVIDER: str = _clean(os.getenv("LLM_PROVIDER"), "gemini").lower()
    GEMINI_API_KEY: str = _clean(os.getenv("GEMINI_API_KEY"))
    OPENAI_API_KEY: str = _clean(os.getenv("OPENAI_API_KEY"))
    ANTHROPIC_API_KEY: str = _clean(os.getenv("ANTHROPIC_API_KEY"))


settings = Settings()
