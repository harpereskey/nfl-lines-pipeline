-- One row per finished game.
-- spread_line: points the home team is favored by (negative = away team favored)
-- result:      home score minus away score

select
    game_id,
    season,
    week,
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
where season = 2024
  and result is not null
order by game_id
