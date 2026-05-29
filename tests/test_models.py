from __future__ import annotations

from datetime import datetime

from market_ai.models import Quote


def test_composite_score_higher_with_positive_signals():
    q_up = Quote(
        symbol="X", price=100, pct_change_1d=2.0, pct_change_5d=4.0,
        momentum_30d=0.05, volume_zscore=2.0, proximity_52w_high=0.98,
        timestamp=datetime(2026, 5, 29), source="mock",
    )
    q_down = Quote(
        symbol="Y", price=100, pct_change_1d=-2.0, pct_change_5d=-4.0,
        momentum_30d=-0.05, volume_zscore=-2.0, proximity_52w_high=0.75,
        timestamp=datetime(2026, 5, 29), source="mock",
    )
    weights = {
        "pct_change_1d": 0.20, "pct_change_5d": 0.20,
        "momentum_30d": 0.25, "volume_zscore": 0.15, "proximity_52w_high": 0.20,
    }
    assert q_up.composite_score(weights) > q_down.composite_score(weights)
