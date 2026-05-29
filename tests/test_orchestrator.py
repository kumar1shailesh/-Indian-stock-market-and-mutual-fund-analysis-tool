from __future__ import annotations

from market_ai.agents import Orchestrator


def test_orchestrator_uses_offline_plugins():
    orch = Orchestrator()
    assert orch.offline is True
    assert orch.analyst.plugin.name == "csv"
    assert orch.fund.plugin.name == "csv"


def test_orchestrator_run_returns_both_rankings():
    r = Orchestrator().run()
    assert r.stocks is not None and len(r.stocks.top) > 0
    assert r.funds is not None and len(r.funds.top) > 0


def test_orchestrator_top_high_growth_funds_match_sample():
    # The CSV's highest 1Y return is S-SC-1 at 38.2 → must be ranked first.
    r = Orchestrator().fund.top_funds(top_k=5, horizon_days=365)
    assert r.top[0]["scheme_code"] == "S-SC-1"
