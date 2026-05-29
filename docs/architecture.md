# Architecture

```
        configs/default.yaml ──┐
        configs/universes/*  ──┤
                               ▼
                       ┌──── Orchestrator ────┐
                       │                       │
            AnalystAgent                 FundAgent
                 │                            │
            StockEngine                   FundEngine
                 │                            │
            StocksPlugin                 FundsPlugin
        yfinance / csv / mock      amfi / mfapi / csv / mock
```

## Stock pipeline

1. `Orchestrator` picks the stocks plugin from
   `configs/default.yaml::plugins.stocks` (overridden to `csv` when
   `MARKET_OFFLINE=true`).
2. `StockEngine.top(universe, top_k)`:
   - Loads tickers from `configs/universes/<universe>.yaml`.
   - Calls `plugin.quotes(tickers)`.
   - Computes a composite score per quote via
     `Quote.composite_score(weights)`.
   - Sorts descending and returns the top-k.
3. The composite score uses five inputs, weighted in YAML:

   | Input | Default weight | Why |
   | --- | --- | --- |
   | `pct_change_1d` | 0.20 | Short-term direction |
   | `pct_change_5d` | 0.20 | Recent trend |
   | `momentum_30d` (close / SMA30 − 1) | 0.25 | Confirms direction beyond noise |
   | `volume_zscore` (30d) | 0.15 | High volume often confirms a move |
   | `proximity_52w_high` (clipped) | 0.20 | Strength on the longer arc |

   All weights live in YAML — there is no code change needed to retune.

## Fund pipeline

1. `Orchestrator` picks the funds plugin from
   `configs/default.yaml::plugins.funds`.
2. `FundEngine.top(top_k, horizon_days)`:
   - Pulls the full list from the plugin.
   - Filters to Direct + Growth (if configured) and to the configured
     `categories` (substring match on either the declared category or the
     scheme name).
   - Drops anything missing a return value at the requested horizon.
   - Sorts descending by horizon-return and returns top-k.

## Why two layers (engine + agent)?

- **Engines** are pure transforms — no IO outside the plugin call. Trivial
  to unit-test.
- **Agents** add the operational layer: pick the right plugin, write an
  audit record per call, expose a stable signature for the API / CLI.

## Data freshness

| Source | Refresh cadence | Notes |
| --- | --- | --- |
| yfinance | per-request | Quote engine fetches 3 months of daily data per call. Cache outside the engine for high QPS. |
| AMFI | daily NAVAll | Refresh once a day after market close. |
| mfapi.in | follows AMFI | Adds historical NAVs needed for return calc. |
| CSV | manual | Replace files on disk. |

For high-volume production use, put the plugin output behind a Redis cache
keyed by `(symbol, day)` / `(scheme_code, day)`.
