from __future__ import annotations

from market_ai.models import FundRanking, Ranking, StockRanking


_DISCLAIMER = (
    "_For educational and research use only. Not investment advice. "
    "Verify all data against official sources (NSE, BSE, AMFI) before any decision._"
)


def to_markdown(payload) -> str:
    if isinstance(payload, Ranking):
        return _ranking_md(payload)
    if isinstance(payload, StockRanking):
        return _stocks_md(payload)
    if isinstance(payload, FundRanking):
        return _funds_md(payload)
    return "_no renderable payload_"


def _ranking_md(r: Ranking) -> str:
    parts: list[str] = []
    if r.stocks:
        parts.append(_stocks_md(r.stocks))
    if r.funds:
        parts.append("")
        parts.append(_funds_md(r.funds))
    parts.append("")
    parts.append(_DISCLAIMER)
    return "\n".join(parts)


def _stocks_md(s: StockRanking) -> str:
    lines = [f"# Top {len(s.top)} stocks — {s.universe}", "",
             f"As of: `{s.as_of.isoformat()}`", "",
             "| # | Symbol | Price | 1D% | 5D% | Mom30 | VolZ | 52wProx | Score |",
             "|---|--------|------:|----:|----:|------:|-----:|--------:|------:|"]
    for i, item in enumerate(s.top, start=1):
        lines.append(
            f"| {i} | `{item['symbol']}` | {_f(item['price'])} | "
            f"{_pct(item['pct_change_1d'])} | {_pct(item['pct_change_5d'])} | "
            f"{_f(item['momentum_30d'])} | {_f(item['volume_zscore'])} | "
            f"{_f(item['proximity_52w_high'])} | **{_f(item['score'])}** |"
        )
    return "\n".join(lines)


def _funds_md(f: FundRanking) -> str:
    lines = [f"# Top {len(f.top)} high-growth mutual funds — {f.horizon_days}D horizon", "",
             f"As of: `{f.as_of.isoformat()}`", "",
             "| # | Scheme | Category | Plan | NAV | Return % |",
             "|---|--------|----------|------|----:|---------:|"]
    for i, item in enumerate(f.top, start=1):
        ret = item.get(f"return_{f.horizon_days}d_pct")
        lines.append(
            f"| {i} | {item['scheme_name']} ({item['scheme_code']}) | "
            f"{item.get('category') or '—'} | {item.get('plan') or '—'} | "
            f"{_f(item.get('nav'))} | **{_pct(ret)}** |"
        )
    return "\n".join(lines)


def _f(v) -> str:
    if v is None:
        return "—"
    if isinstance(v, float):
        return f"{v:.2f}"
    return str(v)


def _pct(v) -> str:
    if v is None:
        return "—"
    return f"{v:+.2f}%"
