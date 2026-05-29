from __future__ import annotations

from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from market_ai import __disclaimer__
from market_ai.agents import Orchestrator
from market_ai.reporters import to_json, to_markdown

app = typer.Typer(add_completion=False, help="Indian market analyzer (research / educational only)")
console = Console()


@app.command()
def stocks(
    universe: str = typer.Option("nifty50", "--universe", "-u"),
    top_k: int = typer.Option(10, "--top-k", "-n"),
    output: str = typer.Option("table", "--output", "-o"),
    out_file: Path = typer.Option(None, "--out-file"),
) -> None:
    """Top stocks for a universe (NIFTY 50 by default)."""
    ranking = Orchestrator().analyst.top_stocks(universe=universe, top_k=top_k)
    if output == "json":
        rendered = to_json(ranking)
    elif output == "markdown":
        rendered = to_markdown(ranking)
    else:
        t = Table(title=f"Top {len(ranking.top)} stocks — {ranking.universe}")
        t.add_column("#"); t.add_column("Symbol"); t.add_column("Price")
        t.add_column("1D%"); t.add_column("5D%"); t.add_column("Mom30")
        t.add_column("Score")
        for i, item in enumerate(ranking.top, start=1):
            t.add_row(str(i), item["symbol"], f"{item['price']:.2f}",
                      f"{item['pct_change_1d']:+.2f}",
                      f"{item['pct_change_5d']:+.2f}",
                      f"{item['momentum_30d']:+.3f}",
                      f"{item['score']:+.3f}")
        console.print(t)
        rendered = None

    if rendered is not None:
        if out_file:
            out_file.write_text(rendered, encoding="utf-8")
            console.print(f"[green]wrote[/green] {out_file}")
        else:
            print(rendered)
    console.print(f"[dim]{__disclaimer__}[/dim]")


@app.command()
def funds(
    top_k: int = typer.Option(5, "--top-k", "-n"),
    horizon_days: int = typer.Option(365, "--horizon", "-h"),
    output: str = typer.Option("table", "--output", "-o"),
    out_file: Path = typer.Option(None, "--out-file"),
) -> None:
    """Top high-growth mutual funds at the given horizon."""
    ranking = Orchestrator().fund.top_funds(top_k=top_k, horizon_days=horizon_days)
    if output == "json":
        rendered = to_json(ranking)
    elif output == "markdown":
        rendered = to_markdown(ranking)
    else:
        t = Table(title=f"Top {len(ranking.top)} MFs — {ranking.horizon_days}D return")
        t.add_column("#"); t.add_column("Scheme"); t.add_column("Category")
        t.add_column("Plan"); t.add_column("NAV"); t.add_column("Return%")
        for i, item in enumerate(ranking.top, start=1):
            ret = item.get(f"return_{ranking.horizon_days}d_pct")
            t.add_row(
                str(i),
                item["scheme_name"][:48],
                str(item.get("category") or "—"),
                str(item.get("plan") or "—"),
                f"{(item.get('nav') or 0):.2f}",
                f"{(ret or 0):+.2f}",
            )
        console.print(t)
        rendered = None

    if rendered is not None:
        if out_file:
            out_file.write_text(rendered, encoding="utf-8")
            console.print(f"[green]wrote[/green] {out_file}")
        else:
            print(rendered)
    console.print(f"[dim]{__disclaimer__}[/dim]")


@app.command("run")
def run_all(
    universe: str = typer.Option("nifty50", "--universe", "-u"),
    stocks_top_k: int = typer.Option(10, "--stocks-top"),
    funds_top_k: int = typer.Option(5, "--funds-top"),
    horizon_days: int = typer.Option(365, "--horizon"),
    out_file: Path = typer.Option(None, "--out-file"),
) -> None:
    """Combined report — top stocks AND top MFs in a single Markdown page."""
    ranking = Orchestrator().run(
        universe=universe,
        stocks_top_k=stocks_top_k,
        funds_top_k=funds_top_k,
        horizon_days=horizon_days,
    )
    rendered = to_markdown(ranking)
    if out_file:
        out_file.write_text(rendered, encoding="utf-8")
        console.print(f"[green]wrote[/green] {out_file}")
    else:
        print(rendered)


@app.command("plugins")
def list_plugins_cmd() -> None:
    from market_ai.plugins import list_plugins

    for cat in ("stocks", "funds", "notification"):
        console.print(f"[bold]{cat}[/bold]: " + ", ".join(list_plugins(cat)))


if __name__ == "__main__":
    app()
