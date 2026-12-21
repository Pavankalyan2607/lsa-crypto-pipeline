# LSA Crypto Pipeline

A data engineering pipeline that pulls live market data for the top cryptocurrencies from the free [CoinGecko API](https://docs.coingecko.com/), stores each run as a raw snapshot, and profiles the data ready for cleaning and a dashboard in later weeks.

Built as part of the LSA Data Engineering internship programme.

## Week 1: Extract

- **`src/extract.py`** fetches the top 100 coins by market cap and saves each run as a timestamped raw JSON file in `data/raw/`. Raw files are never edited, so the data can always be re-processed.
- **Extensions added:**
  - `--pages` to fetch the top 200 or 250 coins, with a 3-second pause between pages
  - `--currency` to choose USD, GBP or EUR
  - A warning if fewer than 90% of the expected records come back
  - Logging to `logs/extract.log` as well as the console
- **Rate-limit handling:** retries with backoff on HTTP 429, and a health check (`/ping`) before each run.
- **`src/profile_raw.py`** profiles all snapshots: shape, data types, nulls, nested fields and duplicate checks.
- **`Data_Dictionary.md`** documents each field, its type, null rate and whether it is kept for Week 2.

## Key findings

From 5 snapshots (600 rows, 28 columns):

- `roi` is a nested object and is null in 548 of 600 rows.
- `max_supply` is null in 287 of 600 rows: 49 of the top 100 coins have no supply cap.
- `coin_id` + `extracted_at` uniquely identifies a row (0 duplicates), which will be the de-duplication key in Week 2.

## Tech stack

Python 3.12 · requests · pandas · python-dotenv · Streamlit · Plotly · SQLite · Git

## Setup (Windows)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python verify_setup.py