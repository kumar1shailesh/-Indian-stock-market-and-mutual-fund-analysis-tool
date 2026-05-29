"""Smoke-test: print top 10 stocks for the configured universe.

Run:
    python examples/top_stocks.py
"""
from __future__ import annotations

from market_ai.agents import Orchestrator
from market_ai.reporters import to_markdown


def main() -> None:
    ranking = Orchestrator().analyst.top_stocks()
    print(to_markdown(ranking))


if __name__ == "__main__":
    main()
