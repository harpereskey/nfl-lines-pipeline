-- Do spreads get more accurate as the regular season goes on?
-- Completed seasons only, so every season contributes to each phase.
-- std_error: roughly how far avg_miss could be off by chance.

with completed as (
    select season from models.games where game_type = 'SB'
)
select
    case
        when week <= 6 then 'weeks 1-6'
        when week <= 12 then 'weeks 7-12'
        else 'weeks 13+'
    end as phase,
    count(*) as games,
    round(avg(spread_miss), 2) as avg_miss,
    median(spread_miss) as median_miss,
    round(stddev(spread_miss) / sqrt(count(*)), 2) as std_error
from models.games
join completed using (season)
where game_type = 'REG'
group by phase
order by min(week)
