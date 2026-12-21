# NFL Lines Pipeline

Loads public NFL play-by-play and betting lines into DuckDB to ask: how accurate are point spreads, and when do they miss?

**Status:** in progress. One season (2024) loads into raw tables and passes the data checks. The first model, one row per game, is written as a query but not yet saved as a table.

## Run it

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python ingest/load_raw.py 2024
.venv/bin/python ingest/profile_raw.py
.venv/bin/python run_sql.py sql/games.sql
```

## Data

From [nflverse](https://github.com/nflverse): `play_by_play_<season>.parquet` and `games.parquet` (results, spreads, totals). Downloads go in `data/`, which Git ignores.

## Design decisions

- **The games table has one row per game.** The spread and result belong to the game, so each is stored once. A team-level view can be built on top without double-counting games in league-wide numbers.
