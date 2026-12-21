"""Run a SQL file against the project database and print the result.

Usage: python run_sql.py sql/games.sql
"""
import sys
from pathlib import Path

import duckdb

DB = Path(__file__).resolve().parent / "data" / "nfl.duckdb"

if len(sys.argv) != 2:
    sys.exit(__doc__)
with duckdb.connect(str(DB), read_only=True) as con:
    try:
        con.sql(Path(sys.argv[1]).read_text()).show(max_rows=20, max_width=160)
    except duckdb.Error as error:
        sys.exit(f"SQL error: {error}")
