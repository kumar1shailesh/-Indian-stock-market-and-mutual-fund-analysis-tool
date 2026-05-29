"""Indian stock + mutual fund analyzer (educational / research only)."""

from market_ai.models import MutualFund, Quote, Ranking, Stock

__all__ = ["MutualFund", "Quote", "Ranking", "Stock"]
__version__ = "0.1.0"
__disclaimer__ = (
    "For educational and research use only. Not investment advice. "
    "Verify all data against official sources (NSE, BSE, AMFI) before any decision."
)
