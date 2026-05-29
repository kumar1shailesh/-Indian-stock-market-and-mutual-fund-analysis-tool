from __future__ import annotations

import hashlib
from datetime import datetime, timezone

from market_ai.models import Quote
from market_ai.plugins.base import StocksPlugin
from market_ai.plugins.registry import register_plugin


def _h(s: str, mod: int) -> int:
    return int(hashlib.sha256(s.encode()).hexdigest(), 16) % mod


class MockStocksPlugin(StocksPlugin):
    """Deterministic synthetic quotes — keyed by symbol so tests are stable."""

    name = "mock"

    def quote(self, symbol: str) -> Quote | None:
        price = 100.0 + _h(symbol, 5000) / 10.0
        pct1 = (_h(symbol + "1d", 500) - 250) / 100.0       # -2.5%..+2.5%
        pct5 = (_h(symbol + "5d", 1500) - 750) / 100.0
        mom30 = (_h(symbol + "30d", 400) - 200) / 1000.0
        vz = (_h(symbol + "vol", 600) - 300) / 100.0
        prox = 0.7 + _h(symbol + "52w", 300) / 1000.0
        return Quote(
            symbol=symbol,
            price=round(price, 2),
            prev_close=round(price / (1 + pct1 / 100), 2),
            volume=10_000 + _h(symbol, 1_000_000),
            high_52w=round(price * 1.2, 2),
            low_52w=round(price * 0.7, 2),
            pct_change_1d=round(pct1, 3),
            pct_change_5d=round(pct5, 3),
            momentum_30d=round(mom30, 4),
            volume_zscore=round(vz, 3),
            proximity_52w_high=round(min(prox, 1.0), 4),
            timestamp=datetime.now(timezone.utc),
            source="mock",
        )


register_plugin("stocks", "mock", MockStocksPlugin)
