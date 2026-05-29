from __future__ import annotations

from datetime import datetime, timezone
from typing import Iterable

from market_ai.models import Quote
from market_ai.plugins.base import StocksPlugin
from market_ai.plugins.registry import register_plugin


class YFinanceStocksPlugin(StocksPlugin):
    """Live quotes via the open-source `yfinance` library. NSE tickers use the
    `.NS` suffix (e.g. `RELIANCE.NS`); BSE uses `.BO`.

    Lazy-imports yfinance so the module loads cleanly without it. When the
    library or network is unavailable, `quote()` returns None and the engine
    will simply skip that ticker — no exception bubbles up.
    """

    name = "yfinance"

    def quote(self, symbol: str) -> Quote | None:
        try:
            import yfinance as yf  # lazy
        except ImportError:
            return None

        try:
            tk = yf.Ticker(symbol)
            hist = tk.history(period="3mo", interval="1d", auto_adjust=False)
            if hist is None or hist.empty:
                return None
            closes = hist["Close"].dropna().tolist()
            vols = hist["Volume"].dropna().tolist()
            if not closes:
                return None
            price = float(closes[-1])
            prev_close = float(closes[-2]) if len(closes) > 1 else price
            sma30 = sum(closes[-30:]) / max(min(30, len(closes)), 1)
            pct_1d = round((price / prev_close - 1) * 100, 3) if prev_close else 0.0
            pct_5d = round((price / closes[-6] - 1) * 100, 3) if len(closes) >= 6 else 0.0
            momentum_30d = round(price / sma30 - 1, 4) if sma30 else 0.0
            high_52w = float(max(closes))
            low_52w = float(min(closes))
            proximity = round(price / high_52w, 4) if high_52w else 0.0

            volume = int(vols[-1]) if vols else 0
            vmean = sum(vols[-30:]) / max(min(30, len(vols)), 1) if vols else 0
            vsd = _stdev(vols[-30:]) or 1.0
            vol_z = round((volume - vmean) / vsd, 3) if vsd else 0.0

            return Quote(
                symbol=symbol,
                price=round(price, 2),
                prev_close=round(prev_close, 2),
                volume=volume,
                high_52w=round(high_52w, 2),
                low_52w=round(low_52w, 2),
                pct_change_1d=pct_1d,
                pct_change_5d=pct_5d,
                momentum_30d=momentum_30d,
                volume_zscore=vol_z,
                proximity_52w_high=proximity,
                timestamp=datetime.now(timezone.utc),
                source="yfinance",
            )
        except Exception:
            return None

    def quotes(self, symbols: Iterable[str]) -> list[Quote]:
        # yfinance has a `download(tickers, ...)` batch path; for clarity and
        # robust error handling we iterate here. Production use should batch.
        out: list[Quote] = []
        for s in symbols:
            q = self.quote(s)
            if q is not None:
                out.append(q)
        return out


def _stdev(xs: list[float]) -> float:
    if len(xs) < 2:
        return 0.0
    m = sum(xs) / len(xs)
    return (sum((x - m) ** 2 for x in xs) / len(xs)) ** 0.5


register_plugin("stocks", "yfinance", YFinanceStocksPlugin)
