from __future__ import annotations

from market_ai.agents.base import BaseAgent
from market_ai.engine import FundEngine
from market_ai.models import FundRanking
from market_ai.plugins import get_plugin


class FundAgent(BaseAgent):
    name = "fund"

    def __init__(self, plugin_name: str = "mock") -> None:
        super().__init__()
        self.plugin = get_plugin("funds", plugin_name)
        self.engine = FundEngine(self.plugin)

    def top_funds(self, top_k: int | None = None, horizon_days: int | None = None) -> FundRanking:
        ranking = self.engine.top(top_k=top_k, horizon_days=horizon_days)
        self.audit("top_funds", {
            "count": len(ranking.top),
            "horizon_days": ranking.horizon_days,
            "top_schemes": [item.get("scheme_code") for item in ranking.top],
        })
        return ranking
