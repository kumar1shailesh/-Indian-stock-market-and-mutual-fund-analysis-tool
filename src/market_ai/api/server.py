from __future__ import annotations

from fastapi import Depends, FastAPI
from fastapi.responses import HTMLResponse, PlainTextResponse
from pydantic import BaseModel

from market_ai import __disclaimer__, __version__
from market_ai.agents import Orchestrator
from market_ai.api.auth import require_api_key
from market_ai.config import load_main_config, settings
from market_ai.plugins import list_plugins
from market_ai.reporters import to_markdown

api = FastAPI(
    title="Indian Market Analyzer",
    version=__version__,
    description=__disclaimer__,
)

_ORCH = Orchestrator()


class TopStocksRequest(BaseModel):
    universe: str | None = None
    top_k: int | None = None


class TopFundsRequest(BaseModel):
    top_k: int | None = None
    horizon_days: int | None = None


class FullRunRequest(BaseModel):
    universe: str | None = None
    stocks_top_k: int | None = None
    funds_top_k: int | None = None
    horizon_days: int | None = None


@api.get("/health")
def health() -> dict:
    return {
        "ok": True,
        "version": __version__,
        "offline": _ORCH.offline,
        "plugins": {cat: list_plugins(cat) for cat in ("stocks", "funds", "notification")},
        "disclaimer": __disclaimer__,
    }


@api.get("/config")
def config(_=Depends(require_api_key)) -> dict:
    return load_main_config()


@api.post("/stocks/top")
def top_stocks(req: TopStocksRequest, _=Depends(require_api_key)) -> dict:
    ranking = _ORCH.analyst.top_stocks(universe=req.universe, top_k=req.top_k)
    return ranking.model_dump(mode="json")


@api.post("/funds/top")
def top_funds(req: TopFundsRequest, _=Depends(require_api_key)) -> dict:
    ranking = _ORCH.fund.top_funds(top_k=req.top_k, horizon_days=req.horizon_days)
    return ranking.model_dump(mode="json")


@api.post("/run")
def run(req: FullRunRequest, _=Depends(require_api_key)) -> dict:
    return _ORCH.run(
        universe=req.universe,
        stocks_top_k=req.stocks_top_k,
        funds_top_k=req.funds_top_k,
        horizon_days=req.horizon_days,
    ).model_dump(mode="json")


@api.post("/run.md", response_class=PlainTextResponse)
def run_md(req: FullRunRequest, _=Depends(require_api_key)) -> str:
    return to_markdown(_ORCH.run(
        universe=req.universe,
        stocks_top_k=req.stocks_top_k,
        funds_top_k=req.funds_top_k,
        horizon_days=req.horizon_days,
    ))


@api.get("/", response_class=HTMLResponse)
def dashboard() -> str:
    return _DASHBOARD


_DASHBOARD = f"""\
<!doctype html><html><head><title>Indian Market Analyzer</title>
<style>
 body {{ font-family: system-ui, sans-serif; max-width: 760px; margin: 40px auto; color: #222; }}
 code {{ background: #f4f4f4; padding: 2px 6px; border-radius: 4px; }}
 ul {{ line-height: 1.7; }} h1 {{ margin-bottom: 0; }} small {{ color: #888; }}
 .warn {{ background: #fff3cd; padding: 10px; border-radius: 6px; }}
</style></head>
<body>
<h1>Indian Market Analyzer</h1>
<small>API up. Swagger at <a href="/docs">/docs</a>.</small>
<p class="warn"><strong>Disclaimer.</strong> {__disclaimer__}</p>
<h2>Endpoints</h2>
<ul>
 <li><code>POST /stocks/top</code> — top stocks for a universe</li>
 <li><code>POST /funds/top</code> — top high-growth mutual funds</li>
 <li><code>POST /run</code> — combined run</li>
 <li><code>POST /run.md</code> — Markdown report</li>
 <li><code>GET  /health</code>, <code>GET /config</code></li>
</ul>
</body></html>
"""


def main() -> None:
    import uvicorn

    uvicorn.run("market_ai.api.server:api", host=settings.host, port=settings.port)


if __name__ == "__main__":
    main()
