# Writing a plugin

Every data source is a registered plugin. Contracts live in
[src/market_ai/plugins/base.py](../src/market_ai/plugins/base.py).
Plugin modules under `src/market_ai/plugins/<category>/` are
auto-discovered.

## Three lines to register

```python
from market_ai.plugins import StocksPlugin, register_plugin
from market_ai.models import Quote


class MyStocksAPI(StocksPlugin):
    name = "myapi"

    def quote(self, symbol: str) -> Quote | None:
        ...


register_plugin("stocks", "myapi", MyStocksAPI)
```

Then set `plugins.stocks: myapi` in `configs/default.yaml`. The registry
walks `plugins/stocks/` and imports each module at first use, which runs
your `register_plugin(...)`.

## Plugin contracts

| Category | Interface |
| --- | --- |
| `StocksPlugin` | `quote(symbol) -> Quote | None`; optional `quotes(symbols) -> list[Quote]` for batching |
| `FundsPlugin`  | `list_funds() -> list[MutualFund]`; optional `fund(scheme_code)` |
| `NotificationPlugin` | `send(*, subject, body, **meta) -> bool` |

## Choosing a plugin

```yaml
plugins:
  stocks: yfinance     # yfinance | csv | mock
  funds:  amfi         # amfi | mfapi | csv | mock
  notification: log
```

If the selected name is not registered, the orchestrator falls back to the
safest registered name (`csv` or `mock`).

## Adding a real exchange feed

For tick-level / WebSocket feeds (NSE Bolt, BSE Bolt+, broker APIs), write
a plugin that **caches the latest quote internally** and serves it
synchronously from `quote()` — the engine's contract is request/response,
not streaming.
