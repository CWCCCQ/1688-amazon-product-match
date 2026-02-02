from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    db_path: str = os.getenv("ETL_GAME_DB", "etl_game.sqlite3")
    openai_api_key: str | None = os.getenv("OPENAI_API_KEY") or None
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
    max_iterations: int = int(os.getenv("MAX_ITERATIONS", "3"))
    search_results: int = int(os.getenv("SEARCH_RESULTS", "5"))
    http_timeout: int = int(os.getenv("HTTP_TIMEOUT", "15"))


settings = Settings()
