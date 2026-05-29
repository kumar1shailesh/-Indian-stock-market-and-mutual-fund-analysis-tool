from __future__ import annotations

from datetime import datetime, timezone

from market_ai.config import load_universe, stocks_config
from market_ai.models import Quote, StockRanking


class StockEngine:
    """Fetches quotes from the stocks plugin, computes per-stock weighted
    scores from `configs/default.yaml::stocks.metrics.weights`, and returns
    the top-N."""

    def __init__(self, stocks_plugin) -> None:
        self.plugin = stocks_plugin
        cfg = stocks_config()
        self._default_universe = cfg.get("default_universe") or "nifty50"
        self._default_top_k = int(cfg.get("top_k") or 10)
        self._weights = (cfg.get("metrics") or {}).get("weights") or {
            "pct_change_1d": 0.20,
            "pct_change_5d": 0.20,
            "momentum_30d": 0.25,
            "volume_zscore": 0.15,
            "proximity_52w_high": 0.20,
        }

    def top(
        self,
        universe: str | None = None,
        top_k: int | None = None,
    ) -> StockRanking:
        universe_name = universe or self._default_universe
        k = top_k or self._default_top_k
        u = load_universe(universe_name)
        tickers = u.get("tickers") or []

        quotes: list[Quote] = self.plugin.quotes(tickers)
        scored = [
            (q.composite_score(self._weights), q)
            for q in quotes
            if q.price > 0
        ]
        scored.sort(key=lambda x: x[0], reverse=True)
        top = [
            {
                "symbol": q.symbol,
                "score": score,
                "price": q.price,
                "pct_change_1d": q.pct_change_1d,
                "pct_change_5d": q.pct_change_5d,
                "momentum_30d": q.momentum_30d,
                "volume_zscore": q.volume_zscore,
                "proximity_52w_high": q.proximity_52w_high,
                "source": q.source,
            }
            for score, q in scored[:k]
        ]
        return StockRanking(
            universe=u.get("name") or universe_name,
            as_of=datetime.now(timezone.utc),
            top=top,
            weights=self._weights,
        )
