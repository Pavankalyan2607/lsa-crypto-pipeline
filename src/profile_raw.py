"""Week 1, Day 5: profile the raw JSON snapshots.

Run from the project root:  python src/profile_raw.py
"""
import glob
import json

import pandas as pd

files = sorted(glob.glob("data/raw/*.json"))
if not files:
    raise SystemExit("No files in data/raw/. Run: python src/extract.py")

frames = []
for f in files:
    with open(f, encoding="utf-8") as fh:
        payload = json.load(fh)
    df = pd.DataFrame(payload["data"])
    df["extracted_at"] = payload["extracted_at"]
    frames.append(df)
raw = pd.concat(frames, ignore_index=True)

print("=== Shape (rows, columns) ===")
print(raw.shape)
print("\nSnapshots:", raw["extracted_at"].nunique(), "| files:", len(files))

print("\n=== Data types ===")
print(raw.dtypes)

print("\n=== Top 10 columns with nulls ===")
print(raw.isna().sum().sort_values(ascending=False).head(10))

print("\n=== Coin id counts (one per snapshot expected) ===")
print(raw["id"].value_counts().head())

print("\n=== Nested columns (dict values) ===")
nested = [c for c in raw.columns if raw[c].apply(lambda v: isinstance(v, dict)).any()]
print(nested)

print("\n=== Uniqueness check: (id, extracted_at) ===")
dupes = raw.duplicated(subset=["id", "extracted_at"]).sum()
print("Duplicate (id, extracted_at) rows:", dupes)

print("\n=== One interesting fact ===")
latest = raw[raw["extracted_at"] == raw["extracted_at"].max()]
top = latest.sort_values("price_change_percentage_24h", ascending=False).iloc[0]
low = latest.sort_values("price_change_percentage_24h").iloc[0]
print(f"Biggest 24h gainer: {top['name']} ({top['price_change_percentage_24h']:+.2f}%)")
print(f"Biggest 24h loser:  {low['name']} ({low['price_change_percentage_24h']:+.2f}%)")
no_max = latest["max_supply"].isna().sum()
print(f"{no_max} of {len(latest)} coins have no max_supply (unlimited or unknown supply)")