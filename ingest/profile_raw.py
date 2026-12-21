"""Check raw data quality. Each check counts bad rows; 0 passes. Exits 1 on any failure."""
import sys
from pathlib import Path

import duckdb

DB = Path(__file__).resolve().parent.parent / "data" / "nfl.duckdb"
LOADED = "season in (select distinct season from raw.plays)"

CHECKS = {
    "duplicate game_id in games":
        "select count(*) - count(distinct game_id) from raw.games",
    "duplicate (game_id, play_id) in plays":
        "select count(*) - count(distinct (game_id, play_id)) from raw.plays",
    "null game_id or play_id in plays":
        "select count(*) from raw.plays where game_id is null or play_id is null",
    "plays whose game is missing from games":
        "select count(*) from raw.plays p anti join raw.games g using (game_id)",
    "finished games with no plays":
        f"""select count(*) from (select * from raw.games where {LOADED} and result is not null) g
            anti join raw.plays p using (game_id)""",
    "finished games with no spread":
        f"select count(*) from raw.games where {LOADED} and result is not null and spread_line is null",
    "result is not home_score - away_score":
        f"select count(*) from raw.games where {LOADED} and result <> home_score - away_score",
    "last play's score differs from final score":
        """with last_play as (
               select game_id, arg_max(total_home_score, order_sequence) h,
                      arg_max(total_away_score, order_sequence) a
               from raw.plays group by game_id)
           select count(*) from last_play join raw.games g using (game_id)
           where h is distinct from g.home_score or a is distinct from g.away_score""",
}

with duckdb.connect(str(DB), read_only=True) as con:
    failed = 0
    for name, sql in CHECKS.items():
        bad = con.execute(sql).fetchone()[0]
        failed += bad > 0
        print(f"{'PASS' if bad == 0 else 'FAIL'}  {name}: {bad}")
sys.exit(1 if failed else 0)
