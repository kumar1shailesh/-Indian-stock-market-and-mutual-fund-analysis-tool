"""Combined report — top stocks AND top mutual funds in one Markdown page."""
from __future__ import annotations

from market_ai.agents import Orchestrator
from market_ai.reporters import to_markdown


def main() -> None:
    print(to_markdown(Orchestrator().run()))


if __name__ == "__main__":
    main()
