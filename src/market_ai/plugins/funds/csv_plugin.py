from __future__ import annotations

import csv
import json
from datetime import date
from pathlib import Path

from market_ai.models import MutualFund
from market_ai.plugins.base import FundsPlugin
from market_ai.plugins.registry import register_plugin


def _parse_date(s: str | None) -> date | None:
    if not s:
        return None
    for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d-%b-%Y"):
        try:
            return _to_date(s, fmt)
        except ValueError:
            continue
    return None


def _to_date(s: str, fmt: str) -> date:
    from datetime import datetime as _dt
    return _dt.strptime(s.strip(), fmt).date()


class CSVFundsPlugin(FundsPlugin):
    """Reads MF data from a CSV — used in offline mode and tests.

    Returns are stored as a JSON object in the `returns_json` column to keep
    the CSV human-readable but the model unchanged.
    """

    name = "csv"
    DEFAULT_PATH = Path("./data/sample_funds.csv")

    def __init__(self, path: str | Path | None = None) -> None:
        self.path = Path(path or self.DEFAULT_PATH)

    def list_funds(self) -> list[MutualFund]:
        if not self.path.exists():
            return []
        out: list[MutualFund] = []
        with self.path.open(newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                try:
                    returns = json.loads(row.get("returns_json") or "{}")
                except json.JSONDecodeError:
                    returns = {}
                out.append(MutualFund(
                    scheme_code=row["scheme_code"],
                    scheme_name=row["scheme_name"],
                    fund_house=row.get("fund_house") or None,
                    category=row.get("category") or None,
                    plan=row.get("plan") or "unknown",     # type: ignore[arg-type]
                    option=row.get("option") or "unknown", # type: ignore[arg-type]
                    nav=float(row["nav"]) if row.get("nav") else None,
                    nav_date=_parse_date(row.get("nav_date")),
                    returns={str(k): float(v) for k, v in returns.items()},
                    source="csv",
                ))
        return out


register_plugin("funds", "csv", CSVFundsPlugin)
