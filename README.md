# NFL Lines Pipeline

Loads public NFL play-by-play and betting lines into DuckDB to ask: how accurate are point spreads, and when do they miss?

I built this project with Claude Code, to learn the tool and teach myself along the way.

See the results on the [project site](https://harpereskey.github.io/nfl-point-spreads/).

**Status:** in progress. `models.games` covers every finished game since 1999, one row per game, with how far the spread missed. Play-by-play is loaded for 2024 only so far.

## Run it

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python ingest/load_raw.py 2024
.venv/bin/python ingest/profile_raw.py
.venv/bin/python build_models.py
.venv/bin/python run_sql.py analysis/season_phase.sql
```

## Findings

**Spreads don't get more accurate as the season goes on.** Regular season games, 1999-2025:

| Weeks | Games | Average miss (points) | Standard error |
|---|---|---|---|
| 1-6 | 2,433 | 10.26 | 0.17 |
| 7-12 | 2,329 | 10.05 | 0.17 |
| 13+ | 2,205 | 10.50 | 0.18 |

In 2024 alone, the average miss fell from 10.3 to 9.1 points, but that didn't hold up across all seasons. Query: `analysis/season_phase.sql`.

## Data

From [nflverse](https://github.com/nflverse): `play_by_play_<season>.parquet` and `games.parquet` (results, spreads, totals). Downloads go in `data/`, which Git ignores.

## Design decisions

- **The games table has one row per game.** The spread and result belong to the game, so each is stored once. A team-level view can be built on top without double-counting games in league-wide numbers.
