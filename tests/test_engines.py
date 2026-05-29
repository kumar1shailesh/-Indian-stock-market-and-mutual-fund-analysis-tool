from __future__ import annotations

from market_ai.engine import FundEngine, StockEngine
from market_ai.plugins import get_plugin


def test_stock_engine_top_returns_at_most_k():
    engine = StockEngine(get_plugin("stocks", "csv"))
    r = engine.top(universe="nifty50", top_k=5)
    assert len(r.top) <= 5
    # Scores should be sorted descending
    scores = [item["score"] for item in r.top]
    assert scores == sorted(scores, reverse=True)


def test_stock_engine_uses_mock_for_full_nifty50():
    engine = StockEngine(get_plugin("stocks", "mock"))
    r = engine.top(universe="nifty50", top_k=10)
    assert len(r.top) == 10


def test_fund_engine_filters_growth_direct():
    engine = FundEngine(get_plugin("funds", "csv"))
    r = engine.top(top_k=5, horizon_days=365)
    assert 1 <= len(r.top) <= 5
    for item in r.top:
        # idcw and regular plans must NOT show up
        assert item["plan"] == "direct"
        assert item["option"] == "growth"


def test_fund_engine_orders_by_return():
    engine = FundEngine(get_plugin("funds", "csv"))
    r = engine.top(top_k=5, horizon_days=365)
    rets = [item.get(f"return_{r.horizon_days}d_pct") for item in r.top]
    assert rets == sorted(rets, reverse=True)
