from __future__ import annotations

from datetime import datetime
from typing import Any

from market_ai.models import MutualFund
from market_ai.plugins.base import FundsPlugin
from market_ai.plugins.registry import register_plugin

# mfapi.in is a free, community-maintained JSON wrapper around AMFI data.
LIST_URL = "https://api.mfapi.in/mf"
SCHEME_URL = "https://api.mfapi.in/mf/{code}"


class MFAPIFundsPlugin(FundsPlugin):
    """Mutual fund data via the free https://api.mfapi.in JSON endpoints.

    `list_funds()` first fetches the scheme directory, then enriches each
    item with historical NAVs to compute 30 / 90 / 365 day returns. To keep
    runtime sane the directory is filtered to schemes whose name matches
    the configured categories *and* plan filters before per-scheme fetches.
    """

    name = "mfapi"

    def __init__(self, max_schemes: int = 60) -> None:
        # Hard cap so a misconfigured filter cannot trigger thousands of HTTP
        # calls; tune higher if you have a long-running batch context.
        self.max_schemes = int(max_schemes)

    def list_funds(self) -> list[MutualFund]:
        import httpx  # lazy

        from market_ai.config import funds_config

        cfg = funds_config()
        categories = [c.lower() for c in (cfg.get("categories") or [])]
        growth_only = bool(cfg.get("growth_only", True))
        direct_only = bool(cfg.get("direct_only", True))
        horizons = [int(h) for h in (cfg.get("returns_horizons_days") or [30, 90, 365])]

        try:
            r = httpx.get(LIST_URL, timeout=30.0, follow_redirects=True)
            r.raise_for_status()
            directory = r.json() or []
        except Exception:
            return []

        candidates: list[dict[str, Any]] = []
        for entry in directory:
            name = str(entry.get("schemeName") or "")
            lower = name.lower()
            if direct_only and "direct" not in lower:
                continue
            if growth_only and "growth" not in lower:
                continue
            if categories and not any(c in lower for c in categories):
                continue
            candidates.append(entry)
            if len(candidates) >= self.max_schemes:
                break

        out: list[MutualFund] = []
        for entry in candidates:
            code = str(entry.get("schemeCode") or "")
            name = str(entry.get("schemeName") or "")
            try:
                rh = httpx.get(SCHEME_URL.format(code=code), timeout=20.0)
                rh.raise_for_status()
                data = rh.json() or {}
            except Exception:
                continue
            meta = data.get("meta") or {}
            history = data.get("data") or []
            nav, nav_date, returns = self._summarise(history, horizons)
            out.append(MutualFund(
                scheme_code=code,
                scheme_name=name,
                fund_house=meta.get("fund_house"),
                category=meta.get("scheme_category"),
                plan="direct" if "direct" in name.lower() else "regular",
                option="growth" if "growth" in name.lower() else "unknown",
                nav=nav,
                nav_date=nav_date,
                returns=returns,
                source="mfapi",
            ))
        return out

    @staticmethod
    def _summarise(history: list[dict[str, str]], horizons: list[int]):
        if not history:
            return None, None, {}
        latest = history[0]                  # mfapi returns newest first
        try:
            latest_nav = float(latest["nav"])
        except (KeyError, ValueError):
            return None, None, {}
        latest_date = None
        try:
            latest_date = datetime.strptime(latest["date"], "%d-%m-%Y").date()
        except (KeyError, ValueError):
            pass

        returns: dict[str, float] = {}
        for h in horizons:
            if len(history) <= h:
                continue
            try:
                past = float(history[h]["nav"])
            except (KeyError, ValueError):
                continue
            if past <= 0:
                continue
            returns[str(h)] = round((latest_nav / past - 1) * 100, 3)
        return latest_nav, latest_date, returns


register_plugin("funds", "mfapi", MFAPIFundsPlugin)
