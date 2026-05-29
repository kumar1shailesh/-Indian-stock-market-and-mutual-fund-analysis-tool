from __future__ import annotations

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, Field


Exchange = Literal["NSE", "BSE"]


class Stock(BaseModel):
    symbol: str                          # e.g. "RELIANCE.NS"
    name: str | None = None
    sector: str | None = None
    exchange: Exchange = "NSE"


class Quote(BaseModel):
    symbol: str
    price: float
    prev_close: float | None = None
    open: float | None = None
    high_52w: float | None = None
    low_52w: float | None = None
    volume: int | None = None
    pct_change_1d: float | None = None
    pct_change_5d: float | None = None
    momentum_30d: float | None = None       # close / SMA30 - 1
    volume_zscore: float | None = None      # vs 30d mean
    proximity_52w_high: float | None = None # price / high_52w
    timestamp: datetime
    source: str

    def composite_score(self, weights: dict[str, float]) -> float:
        """Weighted score in roughly [-1, 1]. Higher is better."""
        parts = {
            "pct_change_1d":      self.pct_change_1d or 0.0,
            "pct_change_5d":      self.pct_change_5d or 0.0,
            "momentum_30d":       self.momentum_30d or 0.0,
            "volume_zscore":      (self.volume_zscore or 0.0) / 3.0,    # cap influence
            "proximity_52w_high": (self.proximity_52w_high or 0.0) - 0.5,
        }
        score = 0.0
        for k, w in weights.items():
            score += float(w) * float(parts.get(k, 0.0))
        return round(score, 4)


class MutualFund(BaseModel):
    scheme_code: str
    scheme_name: str
    fund_house: str | None = None
    category: str | None = None             # e.g. "Large Cap Fund"
    plan: Literal["direct", "regular", "unknown"] = "unknown"
    option: Literal["growth", "idcw", "unknown"] = "unknown"
    nav: float | None = None
    nav_date: date | None = None
    returns: dict[str, float] = Field(default_factory=dict)    # horizon_days -> %
    source: str = ""


class StockRanking(BaseModel):
    universe: str
    as_of: datetime
    top: list[dict]                        # symbol -> stats + score
    weights: dict[str, float]


class FundRanking(BaseModel):
    horizon_days: int
    as_of: datetime
    categories: list[str]
    top: list[dict]                        # scheme_code -> stats


class Ranking(BaseModel):
    stocks: StockRanking | None = None
    funds: FundRanking | None = None
