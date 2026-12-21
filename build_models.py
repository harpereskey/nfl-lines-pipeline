"""Save each query in sql/ as a table in the models schema, then check the result.

Usage: python build_models.py
Rerunning rebuilds the tables. If a check fails, the previous tables are kept.
"""
import sys
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent
DB = ROOT / "data" / "nfl.duckdb"

# Build order matters once one model reads from another.
MODELS = ["games"]

# Each check counts bad rows; 0 passes.
CHECKS = {
    "games: has no rows":
        "select (count(*) = 0)::int from models.games",
    "games: duplicate game_id":
        "select count(*) - count(distinct game_id) from models.games",
    "games: missing spread, result or miss":
        """select count(*) from models.games
           where spread_line is null or result is null or spread_miss is null""",
    "games: finished 2024 games left out":
        """select count(*) from raw.games r anti join models.games m using (game_id)
           where r.season = 2024 and r.result is not null""",
}


def main() -> int:
    with duckdb.connect(str(DB)) as con:
        con.execute("begin")
        con.execute("create schema if not exists models")
        for name in MODELS:
            query = (ROOT / "sql" / f"{name}.sql").read_text()
            con.execute(f"create or replace table models.{name} as\n{query}")
            count = con.execute(f"select count(*) from models.{name}").fetchone()[0]
            print(f"built models.{name}: {count:,} rows")

        failed = 0
        for name, sql in CHECKS.items():
            bad = con.execute(sql).fetchone()[0]
            failed += bad > 0
            print(f"{'PASS' if bad == 0 else 'FAIL'}  {name}: {bad}")

        con.execute("rollback" if failed else "commit")
        print("checks failed, nothing saved" if failed else "saved")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
