# Data sources — caveats

## yfinance

- **What it is.** Open-source Python wrapper around Yahoo Finance.
- **Tickers.** Use the `.NS` suffix for NSE (e.g. `RELIANCE.NS`) and `.BO`
  for BSE (`RELIANCE.BO`).
- **Rate limits.** Yahoo throttles aggressive scrapers; expect occasional
  empty responses. The plugin treats those as "skip this ticker" rather
  than failing the whole batch.
- **Latency.** A few hundred milliseconds per ticker. For a 50-ticker
  universe expect ~10-30 seconds end-to-end without batching.
- **Caching.** For repeated queries, wrap the plugin in a Redis cache keyed
  by `(symbol, date)`.

## AMFI NAVAll feed

- **URL.** `https://www.amfiindia.com/spages/NAVAll.txt`
- **What it is.** Official daily dump of every mutual fund NAV in India.
- **Auth.** None.
- **Format.** Pipe-delimited text with AMC section headers between blocks.
- **Limitations.** No scheme category, no historical NAVs, no AUM. Pair
  with a history source (`mfapi.in`) for return calculations.

## mfapi.in

- **URL.** `https://api.mfapi.in/mf` (list) and `https://api.mfapi.in/mf/<code>`
  (history).
- **What it is.** Community-maintained JSON wrapper that adds historical
  NAVs on top of AMFI.
- **Auth.** None.
- **Rate limits.** Be polite — the plugin caps `max_schemes=60` per
  invocation; raise only if you have a long-running batch context.
- **Use.** This is the source of the 30 / 90 / 365-day return numbers in
  the bundled mfapi plugin.

## NSE / BSE official APIs

Both exchanges expose web endpoints that are sometimes scraped, but they
are not stable, sometimes geo-fenced, and not licensed for redistribution.
Use a paid market-data vendor (Kite Connect, Truedata, Globaldatafeeds)
for any production trading use case — and write a thin plugin that wraps
their SDK.

## Caching recommendations

| Layer | Key | TTL |
| --- | --- | --- |
| Quotes (yfinance) | `(symbol, date, interval)` | 15 minutes intraday / 1 day end-of-day |
| Fund list (AMFI) | global | 24 hours |
| Fund history (mfapi) | `scheme_code` | 24 hours |

A simple `httpx`-backed cache or a Redis layer in front of the plugin is
enough for most use cases.
