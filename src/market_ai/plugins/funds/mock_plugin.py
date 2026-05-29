from __future__ import annotations

import hashlib
from datetime import date

from market_ai.models import MutualFund
from market_ai.plugins.base import FundsPlugin
from market_ai.plugins.registry import register_plugin


def _h(s: str, mod: int) -> int:
    return int(hashlib.sha256(s.encode()).hexdigest(), 16) % mod


_SAMPLE = [
    ("100001", "Mock Large Cap Growth Direct",  "Mock AMC",   "Large Cap Fund"),
    ("100002", "Mock Mid Cap Growth Direct",    "Mock AMC",   "Mid Cap Fund"),
    ("100003", "Mock Small Cap Growth Direct",  "Mock AMC",   "Small Cap Fund"),
    ("100004", "Mock Flexi Cap Growth Direct",  "Mock AMC",   "Flexi Cap Fund"),
    ("100005", "Mock Multi Cap Growth Direct",  "Mock AMC",   "Multi Cap Fund"),
    ("100006", "Mock ELSS Growth Direct",       "Mock AMC",   "ELSS"),
    ("100007", "Mock Hybrid Growth Direct",     "Mock AMC",   "Aggressive Hybrid Fund"),
    ("100008", "Mock Index Nifty 50 Direct",    "Mock AMC",   "Index Fund"),
]


class MockFundsPlugin(FundsPlugin):
    name = "mock"

    def list_funds(self) -> list[MutualFund]:
        out: list[MutualFund] = []
        for code, name, house, cat in _SAMPLE:
            r1y = round((_h(code + "1y", 6000) - 1000) / 100.0, 2)   # -10% .. +50%
            r90 = round((_h(code + "90d", 2500) - 500) / 100.0, 2)
            r30 = round((_h(code + "30d", 1500) - 300) / 100.0, 2)
            nav = 10.0 + _h(code, 5000) / 100.0
            out.append(MutualFund(
                scheme_code=code,
                scheme_name=name,
                fund_house=house,
                category=cat,
                plan="direct",
                option="growth",
                nav=round(nav, 4),
                nav_date=date(2026, 5, 29),
                returns={"30": r30, "90": r90, "365": r1y},
                source="mock",
            ))
        return out


register_plugin("funds", "mock", MockFundsPlugin)
