from __future__ import annotations

from market_ai.agents.analyst_agent import AnalystAgent
from market_ai.agents.base import BaseAgent
from market_ai.agents.fund_agent import FundAgent
from market_ai.config import is_offline, selected_plugin
from market_ai.models import Ranking


class Orchestrator(BaseAgent):
    """Picks plugins from `configs/default.yaml::plugins`. Offline mode
    forces csv/mock plugins regardless of selection."""

    name = "orchestrator"

    def __init__(self) -> None:
        super().__init__()
        offline = is_offline()
        stocks_name = "csv" if offline else (selected_plugin("stocks") or "mock")
        funds_name = "csv" if offline else (selected_plugin("funds") or "mock")
        self.analyst = AnalystAgent(plugin_name=stocks_name)
        self.fund = FundAgent(plugin_name=funds_name)
        self.offline = offline

    def run(
        self,
        universe: str | None = None,
        stocks_top_k: int | None = None,
        funds_top_k: int | None = None,
        horizon_days: int | None = None,
    ) -> Ranking:
        stocks = self.analyst.top_stocks(universe=universe, top_k=stocks_top_k)
        funds = self.fund.top_funds(top_k=funds_top_k, horizon_days=horizon_days)
        return Ranking(stocks=stocks, funds=funds)
