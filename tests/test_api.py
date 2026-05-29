from __future__ import annotations

from fastapi.testclient import TestClient

from market_ai.api.server import api

client = TestClient(api)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    data = r.json()
    assert data["ok"] is True
    assert data["offline"] is True
    assert "csv" in data["plugins"]["stocks"]
    assert "csv" in data["plugins"]["funds"]


def test_top_stocks_endpoint():
    r = client.post("/stocks/top", json={"universe": "nifty50", "top_k": 5})
    assert r.status_code == 200
    data = r.json()
    assert "top" in data
    assert len(data["top"]) <= 5


def test_top_funds_endpoint():
    r = client.post("/funds/top", json={"top_k": 5, "horizon_days": 365})
    assert r.status_code == 200
    data = r.json()
    assert "top" in data
    assert len(data["top"]) <= 5
    if data["top"]:
        assert data["top"][0]["plan"] == "direct"


def test_run_endpoint():
    r = client.post("/run", json={})
    assert r.status_code == 200
    body = r.json()
    assert "stocks" in body and "funds" in body
