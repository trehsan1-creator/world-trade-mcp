"""Environment-backed settings for provider clients."""

from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


def _optional_secret(name: str) -> str | None:
    value = os.getenv(name, "").strip()
    return value or None


@dataclass(frozen=True, slots=True)
class Settings:
    un_comtrade_api_key: str | None = _optional_secret("UN_COMTRADE_API_KEY")
    wto_api_key: str | None = _optional_secret("WTO_API_KEY")
    http_timeout_seconds: float = float(os.getenv("HTTP_TIMEOUT_SECONDS", "30"))
    log_level: str = os.getenv("MCP_LOG_LEVEL", "INFO").upper()


settings = Settings()
