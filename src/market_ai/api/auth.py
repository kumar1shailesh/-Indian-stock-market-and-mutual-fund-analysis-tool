from __future__ import annotations

import hmac
import os

from fastapi import Header, HTTPException, status

from market_ai.config import settings


def require_api_key(x_api_key: str | None = Header(default=None)) -> None:
    # Read DISABLE_AUTH from env at request time so tests can flip it after import.
    if os.getenv("DISABLE_AUTH", "").lower() in {"1", "true", "yes"} or settings.disable_auth:
        return
    expected = settings.market_api_key
    if not expected:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="MARKET_API_KEY is not set.",
        )
    if not x_api_key or not hmac.compare_digest(x_api_key, expected):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing X-Api-Key.",
        )
