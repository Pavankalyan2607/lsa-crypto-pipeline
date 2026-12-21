# Data Dictionary: `/coins/markets` (CoinGecko)

Source endpoint: `https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&order=market_cap_desc&per_page=100`
One raw file in `data/raw/` = one snapshot = up to 100 coin records (more with `--pages`).
Profiled: 5 snapshots, 600 rows, 28 columns.

| Source field | Clean name (Week 2) | Type | Nullable? | Example | Description | Keep? |
|---|---|---|---|---|---|---|
| id | coin_id | string | No | bitcoin | CoinGecko's unique coin identifier | ✅ |
| symbol | symbol | string | No | btc | Ticker symbol (convert to upper case) | ✅ |
| name | name | string | No | Bitcoin | Display name | ✅ |
| current_price | price_usd | float | No (0 of 600 rows) | 45083.00 | Latest price in the requested currency (USD by default) | ✅ |
| market_cap | market_cap_usd | float | Rarely | 893000000000 | Price × circulating supply | ✅ |
| market_cap_rank | market_cap_rank | int | Rarely | 1 | Position when all coins are sorted by market cap (1 = largest) | ✅ |
| total_volume | volume_24h_usd | float | Rarely | 38500000000 | Value of all trades in the last 24 hours | ✅ |
| high_24h | high_24h_usd | float | Yes | 45900.55 | Highest price in the last 24 hours | ✅ |
| low_24h | low_24h_usd | float | Yes | 44020.10 | Lowest price in the last 24 hours | ✅ |
| price_change_percentage_24h | pct_change_24h | float | Yes (6 of 600 rows) | -1.84 | % price change over the last 24 hours | ✅ |
| circulating_supply | circulating_supply | float | Rarely | 19790000 | Coins currently in public circulation | ✅ |
| max_supply | — | float | **Yes** (287 of 600 rows) | 21000000 | Hard cap on total coins; null when there is no cap or it is unknown | ❌ |
| roi | — | object (nested) | **Yes** (548 of 600 rows) | `{"times": 31.4, "currency": "usd", "percentage": 3140.2}` | Return on investment since ICO; only exists for coins that had an ICO | ❌ |
| last_updated | last_updated | ISO timestamp | No | 2026-12-21T13:06:00.123Z | When CoinGecko last updated this coin's data | ✅ |
| (added by us) extracted_at | extracted_at | ISO timestamp | No | 2026-12-21T13:06:21Z | When our pipeline captured the snapshot | ✅ |

## Questions

**1. What is the grain of the data (what does one row represent)?**
One row = **one coin at one snapshot time**. For example, "Bitcoin's market data as captured at 2026-12-21 13:06 UTC".

**2. Which combination of columns uniquely identifies a row across many snapshots?**
**`coin_id` + `extracted_at`**. `coin_id` alone repeats in every snapshot (bitcoin appears 5 times in 5 snapshots), and `extracted_at` alone is shared by all coins in a snapshot. Together they are unique: my profiling found 0 duplicate (id, extracted_at) rows. In Week 2 this is the key for de-duplication, so running the load twice won't create duplicate rows (idempotency).

**3. Which fields would you drop, and why?**
- **`max_supply`**: null for 287 of 600 rows (49 of the top 100 coins), and it is static reference data, not a market measure that changes per snapshot.
- **`roi`**: a nested object that is null for 548 of 600 rows. It would need flattening, and it adds little to price and volume analysis.
- Other fields (`image`, `fully_diluted_valuation`, `total_supply`, `price_change_24h`, `market_cap_change_24h`, `market_cap_change_percentage_24h`, `ath`, `ath_change_percentage`, `ath_date`, `atl`, `atl_change_percentage`, `atl_date`, `price_change_percentage_24h_in_currency`): either duplicate information we already keep, or are not needed for the dashboard. They stay in the raw JSON, so we can add them later without re-extracting.