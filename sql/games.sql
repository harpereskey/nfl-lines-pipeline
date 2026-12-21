-- One row per finished game, all seasons since 1999.
-- game_type:   REG = regular season; WC, DIV, CON, SB = playoffs.
--              Use this, not week: week 18 was a playoff week before 2021.
-- spread_line: points the home team is favored by (negative = away team favored)
-- result:      home score minus away score

select
    game_id,
    season,
    week,
    game_type,
    home_team,
    away_team,
    spread_line,
    result,
    abs(result - spread_line) as spread_miss,
    case
        when result > spread_line then 'home'
        when result < spread_line then 'away'
        else 'push'
    end as spread_winner
from raw.games
where result is not null
order by game_id
