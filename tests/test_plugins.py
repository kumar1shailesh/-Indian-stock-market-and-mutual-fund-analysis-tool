from __future__ import annotations

from market_ai.plugins import get_plugin, list_plugins


def test_all_plugin_categories_discovered():
    assert {"mock", "csv", "yfinance"} <= set(list_plugins("stocks"))
    assert {"mock", "csv", "amfi", "mfapi"} <= set(list_plugins("funds"))
    assert {"log", "webhook"} <= set(list_plugins("notification"))


def test_mock_stocks_quote_deterministic():
    a = get_plugin("stocks", "mock").quote("ABC.NS")
    b = get_plugin("stocks", "mock").quote("ABC.NS")
    assert a is not None and b is not None
    assert a.price == b.price
    assert a.pct_change_1d == b.pct_change_1d


def test_csv_stocks_loads_sample():
    plugin = get_plugin("stocks", "csv")
    q = plugin.quote("RELIANCE.NS")
    assert q is not None
    assert q.price > 0
    assert q.source == "csv"


def test_csv_stocks_returns_none_for_unknown_symbol():
    assert get_plugin("stocks", "csv").quote("DOES-NOT-EXIST.NS") is None


def test_mock_funds_has_growth_direct_plans():
    funds = get_plugin("funds", "mock").list_funds()
    assert len(funds) >= 5
    assert all(f.plan == "direct" for f in funds)
    assert all(f.option == "growth" for f in funds)


def test_csv_funds_returns_parsed():
    funds = get_plugin("funds", "csv").list_funds()
    assert len(funds) >= 5
    one = next(f for f in funds if f.scheme_code == "S-LC-1")
    assert one.returns.get("365") == 18.7
