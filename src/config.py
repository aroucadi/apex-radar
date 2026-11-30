"""Configuration management for Remote AI Contract Radar."""

import os
from pathlib import Path
from pydantic import BaseModel, Field

# Base directories
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
CACHE_DIR = DATA_DIR / "cache"

# Ensure data directories exist
DATA_DIR.mkdir(parents=True, exist_ok=True)
CACHE_DIR.mkdir(parents=True, exist_ok=True)

# Attempt to load .env if present
try:
    from dotenv import load_dotenv
    load_dotenv(BASE_DIR / ".env")
except ImportError:
    pass


class Settings(BaseModel):
    """Application runtime settings."""

    # Telegram
    telegram_bot_token: str = Field(
        default_factory=lambda: os.getenv("TELEGRAM_BOT_TOKEN", "")
    )
    telegram_chat_id: str = Field(
        default_factory=lambda: os.getenv("TELEGRAM_CHAT_ID", "")
    )

    # Gemini LLM
    gemini_api_key: str = Field(
        default_factory=lambda: os.getenv("GEMINI_API_KEY", "") or os.getenv("GOOGLE_API_KEY", "")
    )

    # Adzuna Aggregator
    adzuna_app_id: str = Field(
        default_factory=lambda: os.getenv("ADZUNA_APP_ID", "")
    )
    adzuna_app_key: str = Field(
        default_factory=lambda: os.getenv("ADZUNA_APP_KEY", "")
    )

    # Database & Storage
    storage_backend: str = Field(
        default_factory=lambda: os.getenv("STORAGE_BACKEND", "sqlite")
    )
    gcp_project_id: str = Field(
        default_factory=lambda: os.getenv("GCP_PROJECT_ID", "vyra-509011")
    )
    firestore_database: str = Field(
        default_factory=lambda: os.getenv("FIRESTORE_DATABASE", "apex-radar-db")
    )
    db_path: Path = Field(
        default_factory=lambda: Path(os.getenv("RADAR_DB_PATH", str(DATA_DIR / "radar.db")))
    )
    data_dir: Path = Field(default=DATA_DIR)
    cache_dir: Path = Field(default=CACHE_DIR)

    # Commercial & Fit Thresholds
    min_high_yield_rate_eur: float = Field(
        default_factory=lambda: float(os.getenv("MIN_HIGH_YIELD_RATE_EUR", "700.0"))
    )
    tier_a_threshold: int = Field(
        default_factory=lambda: int(os.getenv("TIER_A_SCORE_THRESHOLD", "85"))
    )
    tier_b_threshold: int = Field(
        default_factory=lambda: int(os.getenv("TIER_B_SCORE_THRESHOLD", "70"))
    )
    staleness_max_days: int = Field(default=30)

    # Network & Scraping
    http_timeout_seconds: float = 25.0
    max_retries: int = 3
    user_agent: str = (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36 RemoteContractRadar/1.0"
    )


settings = Settings()
