"""Smoke-test: print top 5 high-growth MFs.

Run:
    python examples/top_funds.py
"""
from __future__ import annotations

from market_ai.agents import Orchestrator
from market_ai.reporters import to_markdown


def main() -> None:
    ranking = Orchestrator().fund.top_funds()
    print(to_markdown(ranking))


if __name__ == "__main__":
    main()
