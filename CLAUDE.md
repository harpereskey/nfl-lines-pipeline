# NFL Lines Pipeline

- Python for ingestion, DuckDB for storage, SQL for modeling. Database: `data/nfl.duckdb`.
- `raw` tables mirror the source exactly. Clean and rename only in later layers.
- The owner makes the modeling decisions (grain, keys, definitions). Explain tradeoffs and ask; don't decide silently.
- Loads must be safe to rerun without duplicating rows.
- Report failed data checks. Never loosen a check just to make it pass.
