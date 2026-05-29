from __future__ import annotations

from datetime import datetime, timezone

from market_ai.config import funds_config
from market_ai.models import FundRanking, MutualFund


class FundEngine:
    """Filters mutual funds to the configured categories / plan / option,
    then ranks by return at the configured horizon (default 1Y)."""

    def __init__(self, funds_plugin) -> None:
        self.plugin = funds_plugin
        cfg = funds_config()
        self._top_k = int(cfg.get("top_k") or 5)
        self._categories = [c.lower() for c in (cfg.get("categories") or [])]
        self._growth_only = bool(cfg.get("growth_only", True))
        self._direct_only = bool(cfg.get("direct_only", True))
        self._horizon = int(cfg.get("growth_metric_horizon") or 365)

    def top(self, top_k: int | None = None, horizon_days: int | None = None) -> FundRanking:
        k = top_k or self._top_k
        horizon = horizon_days or self._horizon

        candidates = self._filter(self.plugin.list_funds())
        scored = []
        for f in candidates:
            r = f.returns.get(str(horizon))
            if r is None:
                continue
            scored.append((r, f))
        scored.sort(key=lambda x: x[0], reverse=True)

        top = [
            {
                "scheme_code": f.scheme_code,
                "scheme_name": f.scheme_name,
                "fund_house": f.fund_house,
                "category": f.category,
                "plan": f.plan,
                "option": f.option,
                "nav": f.nav,
                "nav_date": f.nav_date.isoformat() if f.nav_date else None,
                "returns_pct": f.returns,
                f"return_{horizon}d_pct": r,
                "source": f.source,
            }
            for r, f in scored[:k]
        ]
        return FundRanking(
            horizon_days=horizon,
            as_of=datetime.now(timezone.utc),
            categories=self._categories,
            top=top,
        )

    def _filter(self, funds: list[MutualFund]) -> list[MutualFund]:
        out: list[MutualFund] = []
        for f in funds:
            name = (f.scheme_name or "").lower()
            cat = (f.category or "").lower()
            if self._direct_only and "direct" not in name and f.plan != "direct":
                continue
            if self._growth_only and "growth" not in name and f.option != "growth":
                continue
            if self._categories:
                # Match either declared category OR a substring in the name.
                if cat and any(c in cat for c in self._categories):
                    out.append(f); continue
                if any(c in name for c in self._categories):
                    out.append(f); continue
            else:
                out.append(f)
        return out
