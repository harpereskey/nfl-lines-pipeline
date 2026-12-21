"""Download nflverse files and load them into raw DuckDB tables.

Usage: python ingest/load_raw.py 2024 [2023 ...]
Rerunning a season replaces that season's rows, so it never duplicates data.
"""
import sys
import urllib.request
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
DB = ROOT / "data" / "nfl.duckdb"
BASE = "https://github.com/nflverse/nflverse-data/releases/download"


def download(url: str, dest: Path, refresh: bool = False) -> Path:
    if dest.exists() and not refresh:
        print(f"cached      {dest.name}")
        return dest
    print(f"downloading {dest.name}")
    # Write to a temporary name so an interrupted download is never used.
    partial = dest.with_name(dest.name + ".part")
    with urllib.request.urlopen(url, timeout=60) as response, open(partial, "wb") as out:
        while chunk := response.read(1 << 20):
            out.write(chunk)
    partial.replace(dest)
    return dest


def main(seasons: list[int]) -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    games = download(f"{BASE}/schedules/games.parquet", RAW / "games.parquet", refresh=True)
    plays = {
        s: download(f"{BASE}/pbp/play_by_play_{s}.parquet", RAW / f"play_by_play_{s}.parquet")
        for s in seasons
    }

    with duckdb.connect(str(DB)) as con:
        con.execute("create schema if not exists raw")
        con.execute("create or replace table raw.games as select * from read_parquet(?)", [str(games)])
        for season, path in plays.items():
            con.execute("begin")
            con.execute(
                "create table if not exists raw.plays as select * from read_parquet(?) limit 0",
                [str(path)],
            )
            con.execute("delete from raw.plays where season = ?", [season])
            con.execute("insert into raw.plays by name select * from read_parquet(?)", [str(path)])
            con.execute("commit")
            count = con.execute("select count(*) from raw.plays where season = ?", [season]).fetchone()[0]
            print(f"loaded      {season}: {count:,} plays")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main([int(arg) for arg in sys.argv[1:]])
