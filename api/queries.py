from sqlalchemy import text
from database.connection import engine


def get_games(limit=1000):
    with engine.connect() as conn:
        result = conn.execute(
            text("""
            SELECT * FROM games
            ORDER BY date DESC
            LIMIT :limit
        """),
            {"limit": limit},
        )

        return [dict(row._mapping) for row in result]


def get_players(limit=100):
    with engine.connect() as conn:
        result = conn.execute(
            text("""
            SELECT DISTINCT player FROM games
            LIMIT :limit
        """),
            {"limit": limit},
        )

        return [row[0] for row in result]


def get_years(limit=100):
    with engine.connect() as conn:
        result = conn.execute(
            text("""
            SELECT DISTINCT EXTRACT(YEAR FROM date) AS year FROM games
            ORDER BY year DESC
            LIMIT :limit
        """),
            {"limit": limit},
        )

        return [int(row[0]) for row in result]


def get_time_controls(limit=100):
    with engine.connect() as conn:
        result = conn.execute(
            text("""
            SELECT DISTINCT time_control FROM games
            LIMIT :limit
        """),
            {"limit": limit},
        )

        return [row[0] for row in result]


def get_rating_progression(player, year, time_control):
    with engine.connect() as conn:
        result = conn.execute(
            text("""
            SELECT
                date,
                player_rating
            FROM games
            WHERE player = :player
                AND EXTRACT(YEAR FROM date) = :year
                AND time_control = :time_control
                AND player_rating IS NOT NULL
            ORDER BY date
        """),
            {"player": player, "year": year, "time_control": time_control},
        )
        return [dict(row._mapping) for row in result]


def get_monthly_stats(player, year, time_control):
    with engine.connect() as conn:
        result = conn.execute(
            text("""
            SELECT 
                EXTRACT(MONTH FROM date) AS month,
                COUNT(*) AS games_played,
                SUM(CASE WHEN result = 'win' THEN 1 ELSE 0 END) AS wins,
                SUM(CASE WHEN result = 'win' THEN 1 ELSE 0 END) * 1.0 / COUNT(*) as win_rate,
                SUM(CASE WHEN result = 'loss' THEN 1 ELSE 0 END) AS losses,
                SUM(CASE WHEN result = 'loss' THEN 1 ELSE 0 END) * 1.0 / COUNT(*) as loss_rate,
                SUM(CASE WHEN result = 'draw' THEN 1 ELSE 0 END) AS draws,
                SUM(CASE WHEN result = 'draw' THEN 1 ELSE 0 END) * 1.0 / COUNT(*) as draw_rate,
                SUM(time_played) as time_played
            FROM games
            WHERE player = :player AND EXTRACT(YEAR FROM date) = :year AND time_control = :time_control
            GROUP BY month
            ORDER BY month
        """),
            {"player": player, "year": year, "time_control": time_control},
        )

        return [dict(row._mapping) for row in result]
