# Indian Market Analyzer — top 10 stocks + top 5 high-growth mutual funds

> **Disclaimer.** Educational / research project only. Output is **not
> investment advice**. Always verify against official sources (NSE, BSE,
> AMFI) before any financial decision.

Configurable, plugin-based analyzer for Indian markets:

- **Top 10 stocks** for any configured universe (NIFTY 50, BANKNIFTY, NIFTY
  IT, or your own list) ranked by a weighted composite of 1D% / 5D% /
  30D-momentum / volume Z-score / 52-week-high proximity.
- **Top 5 high-growth mutual funds** filtered to Direct + Growth plans in
  the configured categories, ranked by 1Y (or any horizon) return.
- **Open-source data**: yfinance for stocks, AMFI's free NAVAll feed and
  the community mfapi.in JSON wrapper for mutual funds. CSV fallback for
  offline / CI runs.

## Architecture

```
                  ┌──────── configs/ ────────┐
                  │  default.yaml            │
                  │  universes/*.yaml        │
                  └─────────┬────────────────┘
                            │
                    ┌───────▼───────┐
                    │  Orchestrator  │
                    └───────┬───────┘
              ┌─────────────┴────────────┐
              ▼                          ▼
        AnalystAgent              FundAgent
              │                          │
        StockEngine                 FundEngine
              │                          │
        StocksPlugin               FundsPlugin
       yfinance / csv / mock     amfi / mfapi / csv / mock
              │                          │
              └───────── audit ──────────┘
```

## Quickstart

```powershell
git clone https://github.com/kumar1shailesh/-Indian-stock-market-and-mutual-fund-analysis-tool.git
cd -Indian-stock-market-and-mutual-fund-analysis-tool
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -e .

# Inspect plugins
market plugins

# Top 10 NIFTY 50 stocks (uses yfinance by default — needs network + `pip install yfinance`)
market stocks --universe nifty50 --top-k 10

# Top 5 high-growth MFs (uses AMFI/mfapi by default — needs network)
market funds --top-k 5 --horizon 365

# Combined Markdown report
market run --out-file report.md

# Offline mode — uses bundled sample CSVs (no network, deterministic)
$env:MARKET_OFFLINE = "true"; market run

# API
copy .env.example .env       # set MARKET_API_KEY
market-serve                 # http://127.0.0.1:8300/
```

## Configuring

Edit [configs/default.yaml](configs/default.yaml):

```yaml
plugins:
  stocks: yfinance     # yfinance | csv | mock
  funds:  amfi         # amfi | mfapi | csv | mock

stocks:
  default_universe: nifty50
  top_k: 10
  metrics:
    weights:
      pct_change_1d: 0.20
      pct_change_5d: 0.20
      momentum_30d: 0.25
      volume_zscore: 0.15
      proximity_52w_high: 0.20

funds:
  top_k: 5
  growth_only: true
  direct_only: true
  growth_metric_horizon: 365     # rank by 1Y return
  categories: ["Large Cap Fund", "Mid Cap Fund", "Small Cap Fund", "Flexi Cap Fund", "ELSS"]
```

Universes live in [configs/universes/](configs/universes/) — bundled lists
are NIFTY 50, BANKNIFTY, NIFTY IT. Add your own as a new YAML file.

## API

All POSTs require `X-Api-Key: $MARKET_API_KEY` unless `DISABLE_AUTH=true`
in env (local dev only).

| Endpoint | Purpose |
| --- | --- |
| `POST /stocks/top` | Top stocks for a universe. |
| `POST /funds/top`  | Top high-growth mutual funds. |
| `POST /run`        | Combined run — stocks + funds in one payload. |
| `POST /run.md`     | Same, rendered as Markdown. |
| `GET  /health`     | Plugin status + offline flag. |
| `GET  /config`     | Active YAML config. |
| `GET  /docs`       | Swagger UI. |
| `GET  /`           | HTML dashboard with disclaimer. |

## Data sources

| Source | Plugin | Notes |
| --- | --- | --- |
| **Yahoo Finance** | `stocks/yfinance` | Free, NSE tickers as `*.NS`, BSE as `*.BO`. Computes 1D/5D/momentum/52w stats from 3 months of daily history. |
| **AMFI NAVAll** | `funds/amfi` | Official, free. `https://www.amfiindia.com/spages/NAVAll.txt`. Daily NAV for every scheme — no auth. Returns require pairing with a history source. |
| **mfapi.in** | `funds/mfapi` | Free community JSON wrapper. Provides historical NAVs so the plugin computes 30/90/365-day returns server-side. |
| **CSV** | `stocks/csv`, `funds/csv` | Offline fallback used by tests and the `MARKET_OFFLINE=true` flag. |

See [docs/data_sources.md](docs/data_sources.md) for rate-limit caveats and
recommended caching strategy.

## Tests

```powershell
pytest -q
```

The pytest suite forces `MARKET_OFFLINE=true` so the CSV plugins run end-to-end
without network access. The test suite covers models, every plugin, both
engines, the orchestrator, and every API endpoint.

## Docs

- [docs/architecture.md](docs/architecture.md) — components and data flow.
- [docs/plugins.md](docs/plugins.md) — write your own data source in 3 lines.
- [docs/data_sources.md](docs/data_sources.md) — AMFI / yfinance / mfapi caveats.
- [docs/disclaimer.md](docs/disclaimer.md) — the long-form version.

## License

MIT
