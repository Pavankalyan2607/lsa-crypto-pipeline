# Self-Study Log: Week 1

| Day | Date | Hours | What I did | Output |
|---|---|---|---|---|
| 1 | | 2 | Project overview, LSA expectations, DE terms, created accounts (GitHub, CoinGecko, Streamlit) | Agreement signed, accounts ready |
| 2 | 21 Dec | 2 | Installed tools, created venv on F: drive, installed libraries | verify_setup.py passes |
| 3 | 21 Dec | 2 | REST API basics, explored CoinGecko, first API call in Python | scratch/first_call.py |
| 4 | 21 Dec | 2 | Built extract.py + 4 extensions (--pages, --currency, record check, log file) | Raw JSON in data/raw/ |
| 5 | 21 Dec | 2 | Data profiling, data dictionary, demo prep | Data_Dictionary.md |

## Data engineering terms (Day 1)

- **Data pipeline**: automated steps that move data from a source to a destination, transforming it on the way.
- **ETL vs ELT**: ETL transforms data before loading it; ELT loads raw data first and transforms it inside the warehouse.
- **Source system**: where the data comes from (here, the CoinGecko API).
- **Raw / staging / clean layers**: raw = untouched copy; staging = typed and renamed; clean = de-duplicated and ready for analysis.
- **Batch vs streaming**: batch processes data in chunks on a schedule; streaming processes each event as it arrives.
- **Idempotency**: running the same job twice gives the same result, with no duplicate data.
- **Orchestration / scheduling**: running pipeline steps in the right order at the right time, automatically.
- **Data warehouse**: a database designed for analysis across lots of historical data.
- **Dashboard**: a visual page of charts and numbers built from the data.

## Day 5 reflection

1. I learned how REST APIs work: endpoints, query parameters, status codes and JSON.
2. I learned why raw data is saved untouched with a timestamp, so it can always be re-processed.
3. Hard: setting up the virtual environment and running commands in the right terminal.
4. Hard: understanding nested fields like `roi` and why so many values are null.
5. Question for class: how will we de-duplicate snapshots in Week 2 when the same coin appears in every file?