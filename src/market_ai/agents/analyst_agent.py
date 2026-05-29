from __future__ import annotations

from market_ai.agents.base import BaseAgent
from market_ai.engine import StockEngine
from market_ai.models import StockRanking
from market_ai.plugins import get_plugin


class AnalystAgent(BaseAgent):
    name = "analyst"

    def __init__(self, plugin_name: str = "mock") -> None:
        super().__init__()
        self.plugin = get_plugin("stocks", plugin_name)
        self.engine = StockEngine(self.plugin)

    def top_stocks(self, universe: str | None = None, top_k: int | None = None) -> StockRanking:
        ranking = self.engine.top(universe=universe, top_k=top_k)
        self.audit("top_stocks", {
            "universe": ranking.universe,
            "count": len(ranking.top),
            "top_symbols": [item["symbol"] for item in ranking.top],
        })
        return ranking
