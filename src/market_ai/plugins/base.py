from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Iterable

from market_ai.models import MutualFund, Quote


class StocksPlugin(ABC):
    """Pluggable quote provider for Indian stocks.

    `quote(symbol)` returns a single live (or last-known) `Quote`. The
    `quotes(symbols)` default iterates `quote` but providers may override
    with a batched call (yfinance, NSE API, etc.)."""

    name: str = "base_stocks"

    @abstractmethod
    def quote(self, symbol: str) -> Quote | None: ...

    def quotes(self, symbols: Iterable[str]) -> list[Quote]:
        out: list[Quote] = []
        for s in symbols:
            q = self.quote(s)
            if q is not None:
                out.append(q)
        return out


class FundsPlugin(ABC):
    """Pluggable mutual fund data provider."""

    name: str = "base_funds"

    @abstractmethod
    def list_funds(self) -> list[MutualFund]: ...

    def fund(self, scheme_code: str) -> MutualFund | None:
        for f in self.list_funds():
            if f.scheme_code == scheme_code:
                return f
        return None


class NotificationPlugin(ABC):
    name: str = "base_notify"

    @abstractmethod
    def send(self, *, subject: str, body: str, **meta) -> bool: ...
