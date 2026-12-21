"""Week 1: EXTRACT layer.

Pulls the top-N cryptocurrencies by market cap from the free CoinGecko API
and saves the untouched response as a timestamped raw JSON file.

Extensions added (Day 4):
    1. --pages     fetch 2+ pages (top 200 / 250 coins) with a 3 s pause between pages
    2. --currency  choose usd, gbp or eur
    3. Record-count check: warns if fewer than 90% of the expected records come back
    4. Log file: everything is written to logs/extract.log as well as the console

Run from the project root:
    python src/extract.py
    python src/extract.py --pages 2 --currency gbp
"""
from __future__ import annotations

import argparse
import json
import logging
import os
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

try:  # optional: load COINGECKO_API_KEY from a local .env file
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

BASE_URL = "https://api.coingecko.com/api/v3"
PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
LOG_DIR = PROJECT_ROOT / "logs"
SUPPORTED_CURRENCIES = ["usd", "gbp", "eur"]
PAGE_PAUSE_SECONDS = 3


def setup_logging() -> logging.Logger:
    """Extension 4: log to the console AND to logs/extract.log."""
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    fmt = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")

    logger = logging.getLogger("extract")
    logger.setLevel(logging.INFO)
    if not logger.handlers:  # avoid duplicate handlers if imported twice
        console = logging.StreamHandler()
        console.setFormatter(fmt)
        file_handler = logging.FileHandler(LOG_DIR / "extract.log", encoding="utf-8")
        file_handler.setFormatter(fmt)
        logger.addHandler(console)
        logger.addHandler(file_handler)
    return logger


log = setup_logging()


def get_session() -> requests.Session:
    """Create one reusable HTTP session; add the API key header if available."""
    session = requests.Session()
    session.headers.update({"accept": "application/json"})
    api_key = os.getenv("COINGECKO_API_KEY")
    if api_key:
        session.headers["x-cg-demo-api-key"] = api_key
    return session


def ping(session: requests.Session) -> None:
    """Fail fast if the API is down."""
    resp = session.get(f"{BASE_URL}/ping", timeout=15)
    resp.raise_for_status()
    log.info("CoinGecko API is reachable")


def fetch_markets(
    session: requests.Session,
    vs_currency: str = "usd",
    per_page: int = 100,
    page: int = 1,
    max_retries: int = 3,
) -> list[dict]:
    """Fetch one page of market data, retrying politely on rate limits (HTTP 429)."""
    params = {
        "vs_currency": vs_currency,
        "order": "market_cap_desc",
        "per_page": per_page,
        "page": page,
        "price_change_percentage": "24h",
    }
    for attempt in range(1, max_retries + 1):
        resp = session.get(f"{BASE_URL}/coins/markets", params=params, timeout=30)
        if resp.status_code == 429:
            wait = 30 * attempt  # back off a little longer each time
            log.warning("Rate limited (429). Waiting %ss (attempt %s/%s)", wait, attempt, max_retries)
            time.sleep(wait)
            continue
        resp.raise_for_status()
        data = resp.json()
        log.info("Fetched %s records (page %s, %s)", len(data), page, vs_currency.upper())
        return data
    raise RuntimeError(f"Gave up after {max_retries} attempts (rate limited)")


def fetch_all_pages(
    session: requests.Session,
    pages: int = 1,
    vs_currency: str = "usd",
    per_page: int = 100,
) -> list[dict]:
    """Extension 1: fetch several pages, pausing between them to respect the rate limit."""
    all_records: list[dict] = []
    for page in range(1, pages + 1):
        if page > 1:
            log.info("Sleeping %ss before page %s", PAGE_PAUSE_SECONDS, page)
            time.sleep(PAGE_PAUSE_SECONDS)
        all_records.extend(fetch_markets(session, vs_currency=vs_currency, per_page=per_page, page=page))
    return all_records


def check_record_count(data: list[dict], expected: int, threshold: float = 0.9) -> bool:
    """Extension 3: warn if fewer than 90% of the expected records came back."""
    if len(data) < expected * threshold:
        log.warning("Only %s records returned (expected ~%s)", len(data), expected)
        return False
    log.info("Record count OK: %s of %s expected", len(data), expected)
    return True


def save_raw(data: list[dict], vs_currency: str = "usd", raw_dir: Path = RAW_DIR) -> Path:
    """Save the response exactly as received, wrapped with extraction metadata."""
    raw_dir.mkdir(parents=True, exist_ok=True)
    now = datetime.now(timezone.utc)
    path = raw_dir / f"markets_{now.strftime('%Y%m%dT%H%M%SZ')}.json"
    payload = {
        "extracted_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": f"{BASE_URL}/coins/markets",
        "vs_currency": vs_currency,
        "record_count": len(data),
        "data": data,
    }
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    log.info("Saved raw snapshot -> %s", path.relative_to(PROJECT_ROOT))
    return path


def run_extraction(vs_currency: str = "usd", per_page: int = 100, pages: int = 1) -> Path:
    """Entry point used by pipeline.py in Week 2."""
    session = get_session()
    ping(session)
    data = fetch_all_pages(session, pages=pages, vs_currency=vs_currency, per_page=per_page)
    check_record_count(data, expected=per_page * pages)
    return save_raw(data, vs_currency=vs_currency)


def parse_args() -> argparse.Namespace:
    """Extensions 1 and 2: command-line options."""
    parser = argparse.ArgumentParser(description="Extract crypto market data from CoinGecko.")
    parser.add_argument(
        "--pages",
        type=int,
        default=1,
        help="How many pages of 100 coins to fetch (1 = top 100, 2 = top 200). Default: 1",
    )
    parser.add_argument(
        "--currency",
        choices=SUPPORTED_CURRENCIES,
        default="usd",
        help="Currency for prices. Default: usd",
    )
    args = parser.parse_args()
    if args.pages < 1:
        parser.error("--pages must be 1 or more")
    return args


if __name__ == "__main__":
    args = parse_args()
    try:
        run_extraction(vs_currency=args.currency, pages=args.pages)
    except Exception:
        log.exception("Extraction failed")
        raise SystemExit(1)