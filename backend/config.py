"""
BrowserPilot AI - Configuration
Loads all runtime configuration from environment variables (.env file).
"""
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


class Settings:
    # --- AI Provider ---
    AI_PROVIDER: str = os.getenv("AI_PROVIDER", "gemini")  # "gemini" | "openai"
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    # --- Server ---
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))
    CORS_ORIGINS: list[str] = os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")

    # --- Browser ---
    HEADLESS: bool = os.getenv("HEADLESS", "true").lower() == "true"
    BROWSER_TIMEOUT_MS: int = int(os.getenv("BROWSER_TIMEOUT_MS", "30000"))
    NAV_RETRY_COUNT: int = int(os.getenv("NAV_RETRY_COUNT", "2"))

    # --- Storage paths ---
    DB_PATH: str = str(BASE_DIR / "database" / "browserpilot.db")
    SCREENSHOTS_DIR: str = str(BASE_DIR / "screenshots")
    REPORTS_DIR: str = str(BASE_DIR / "reports_output")
    LOGS_DIR: str = str(BASE_DIR / "logs")


settings = Settings()

# Ensure runtime directories exist even on a fresh checkout
for path in (settings.SCREENSHOTS_DIR, settings.REPORTS_DIR, settings.LOGS_DIR):
    os.makedirs(path, exist_ok=True)
