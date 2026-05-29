from __future__ import annotations

from datetime import date as _date

from market_ai.models import MutualFund
from market_ai.plugins.base import FundsPlugin
from market_ai.plugins.registry import register_plugin

# AMFI publishes the full NAV-All file daily, free, no auth required.
AMFI_URL = "https://www.amfiindia.com/spages/NAVAll.txt"


def _parse_date(s: str) -> _date | None:
    for fmt in ("%d-%b-%Y", "%d-%m-%Y", "%Y-%m-%d"):
        try:
            from datetime import datetime as _dt
            return _dt.strptime(s.strip(), fmt).date()
        except ValueError:
            continue
    return None


def _plan_of(name: str) -> str:
    n = name.lower()
    if "direct" in n:
        return "direct"
    if "regular" in n:
        return "regular"
    return "unknown"


def _option_of(name: str) -> str:
    n = name.lower()
    if "growth" in n:
        return "growth"
    if "idcw" in n or "dividend" in n:
        return "idcw"
    return "unknown"


class AMFIFundsPlugin(FundsPlugin):
    """Reads the official AMFI NAVAll.txt feed (free, no key).

    File format (pipe-delimited, with section headers):

        Scheme Code;ISIN Div Payout/ ISIN Growth;ISIN Div Reinvestment;Scheme Name;Net Asset Value;Date

    The current scheme category is *not* in the file. Categories come from a
    separate AMFI publication; for now, this plugin returns category=None and
    the engine pairs the rows with a category map maintained elsewhere.
    Returns are also not in the file — they must be computed from a history
    plugin (e.g. mfapi).
    """

    name = "amfi"

    def __init__(self, url: str = AMFI_URL, timeout: float = 30.0) -> None:
        self.url = url
        self.timeout = timeout

    def list_funds(self) -> list[MutualFund]:
        import httpx  # lazy

        try:
            r = httpx.get(self.url, timeout=self.timeout, follow_redirects=True)
            r.raise_for_status()
            text = r.text
        except Exception:
            return []

        funds: list[MutualFund] = []
        current_house: str | None = None
        for raw in text.splitlines():
            line = raw.strip()
            if not line:
                continue
            # AMC name lines are upper-case and contain no semicolons.
            if ";" not in line:
                if line.lower().startswith("scheme code"):
                    continue
                if any(c.islower() for c in line):
                    # likely "Open Ended Schemes(...)" header — skip
                    continue
                current_house = line
                continue

            parts = line.split(";")
            if len(parts) < 6:
                continue
            code, _, _, name, nav_s, date_s = parts[:6]
            try:
                nav = float(nav_s)
            except ValueError:
                continue
            funds.append(MutualFund(
                scheme_code=code.strip(),
                scheme_name=name.strip(),
                fund_house=current_house,
                category=None,
                plan=_plan_of(name),
                option=_option_of(name),
                nav=nav,
                nav_date=_parse_date(date_s),
                returns={},
                source="amfi",
            ))
        return funds


register_plugin("funds", "amfi", AMFIFundsPlugin)
