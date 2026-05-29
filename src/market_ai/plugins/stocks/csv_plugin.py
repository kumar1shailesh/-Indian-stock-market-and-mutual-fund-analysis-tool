from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path

from market_ai.models import Quote
from market_ai.plugins.base import StocksPlugin
from market_ai.plugins.registry import register_plugin


def _parse_dt(s: str | None) -> datetime:
    if not s:
        return datetime(2026, 5, 29)
    for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
        try:
            return datetime.strptime(s, fmt)
        except ValueError:
            continue
    return datetime.fromisoformat(s)


class CSVStocksPlugin(StocksPlugin):
    """Reads pre-computed quotes from a CSV. Used in offline mode and tests."""

    name = "csv"
    DEFAULT_PATH = Path("./data/sample_stocks.csv")

    def __init__(self, path: str | Path | None = None) -> None:
        self.path = Path(path or self.DEFAULT_PATH)
        self._cache: dict[str, Quote] | None = None

    def _load(self) -> dict[str, Quote]:
        if self._cache is not None:
            return self._cache
        out: dict[str, Quote] = {}
        if not self.path.exists():
            self._cache = out
            return out
        with self.path.open(newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                sym = row["symbol"]
                out[sym] = Quote(
                    symbol=sym,
                    price=float(row["price"]),
                    prev_close=float(row.get("prev_close") or row["price"]),
                    volume=int(row.get("volume") or 0),
                    high_52w=float(row.get("high_52w") or 0) or None,
                    low_52w=float(row.get("low_52w") or 0) or None,
                    pct_change_1d=float(row.get("pct_change_1d") or 0),
                    pct_change_5d=float(row.get("pct_change_5d") or 0),
                    momentum_30d=float(row.get("momentum_30d") or 0),
                    volume_zscore=float(row.get("volume_zscore") or 0),
                    proximity_52w_high=float(row.get("proximity_52w_high") or 0),
                    timestamp=_parse_dt(row.get("timestamp")),
                    source="csv",
                )
        self._cache = out
        return out

    def quote(self, symbol: str):
        return self._load().get(symbol)


register_plugin("stocks", "csv", CSVStocksPlugin)
