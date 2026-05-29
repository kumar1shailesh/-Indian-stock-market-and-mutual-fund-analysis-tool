from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml
from pydantic_settings import BaseSettings, SettingsConfigDict

REPO_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    market_api_key: str | None = None
    market_config_path: str = str(REPO_ROOT / "configs" / "default.yaml")

    host: str = "127.0.0.1"
    port: int = 8300
    disable_auth: bool = False

    cache_dir: str = "./cache"
    market_offline: bool = False


settings = Settings()


@lru_cache(maxsize=1)
def load_main_config() -> dict[str, Any]:
    path = Path(settings.market_config_path)
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as fh:
        data = yaml.safe_load(fh) or {}
    return data if isinstance(data, dict) else {}


def stocks_config() -> dict[str, Any]:
    return load_main_config().get("stocks") or {}


def funds_config() -> dict[str, Any]:
    return load_main_config().get("funds") or {}


def selected_plugin(category: str) -> str:
    return ((load_main_config().get("plugins") or {}).get(category)) or ""


def is_offline() -> bool:
    """Offline mode forces CSV / mock plugins regardless of YAML selection."""
    if settings.market_offline:
        return True
    return bool(load_main_config().get("offline", False))


def load_universe(name: str) -> dict[str, Any]:
    cfg = stocks_config()
    base = Path(cfg.get("universes_dir") or REPO_ROOT / "configs" / "universes")
    path = base / f"{name}.yaml"
    if not path.exists():
        return {"name": name, "tickers": []}
    with path.open("r", encoding="utf-8") as fh:
        data = yaml.safe_load(fh) or {}
    if not isinstance(data, dict):
        return {"name": name, "tickers": []}
    return data
