-- Do spreads get more accurate as the season goes on?
-- Regular season only, all seasons. Run:
--   .venv/bin/python run_sql.py analysis/weekly_miss.sql

select
    week,
    count(*) as games,
    round(avg(spread_miss), 2) as avg_miss
from models.games
where game_type = 'REG'
group by week
order by week
