from database.connection import engine
from sqlalchemy import text
import pandas as pd


def load_games(df):

    if df.empty:
        print("No data to load.")
        return

    df = df[
        [
            "player",
            "opponent",
            "result",
            "color",
            "player_rating",
            "opponent_rating",
            "time_control",
            "date",
            "time_played",
        ]
    ]

    # df.to_sql("games", engine, if_exists="append", index=False)

    records = df.to_dict(orient="records")

    for record in records:
        for key, value in record.items():
            if pd.isna(value):
                record[key] = None

        if record["time_played"] is not None:
            record["time_played"] = int(record["time_played"])
        if record["player_rating"] is not None:
            record["player_rating"] = int(record["player_rating"])
        if record["opponent_rating"] is not None:
            record["opponent_rating"] = int(record["opponent_rating"])

    insert_sql = text("""
        INSERT INTO games (
            player, opponent, result, color,
            player_rating, opponent_rating, time_control, date, time_played
        )
        VALUES (
            :player, :opponent, :result, :color,
            :player_rating, :opponent_rating, :time_control, :date, :time_played
        )
        ON CONFLICT (player, opponent, date) DO UPDATE SET
            result = EXCLUDED.result,
            color = EXCLUDED.color,
            player_rating = EXCLUDED.player_rating,
            opponent_rating = EXCLUDED.opponent_rating,
            time_control = EXCLUDED.time_control,
            time_played = EXCLUDED.time_played
        """)

    with engine.begin() as conn:
        for record in records:
            conn.execute(insert_sql, record)
