import pandas as pd
from datetime import datetime


def process_games(games, username):

    records = []

    for game in games:

        try:
            white = game["white"]
            black = game["black"]

            # determine player color
            if white["username"].lower() == username.lower():
                player = white
                opponent = black
                color = "white"
            else:
                player = black
                opponent = white
                color = "black"

            # determine result
            result_map = {
                "win": "win",
                "checkmated": "loss",
                "timeout": "loss",
                "resigned": "loss",
                "stalemate": "draw",
                "agreed": "draw",
                "repetition": "draw",
                "insufficient": "draw",
                "50move": "draw",
                "timevsinsufficient": "draw",
                "abandoned": "loss",
            }

            result = result_map.get(player.get("result"), "unknown")

            # convert timestamp
            end_time = game.get("end_time")
            start_time = game.get("start_time")
            end_date = datetime.fromtimestamp(end_time) if end_time else None
            start_date = datetime.fromtimestamp(start_time) if start_time else None

            if end_date and start_date:
                seconds_played = int((end_date - start_date).total_seconds())
            else:
                seconds_played = None
            # seconds_played = int(time_played.total_seconds()) if time_played else None

            record = {
                "player": player["username"],
                "opponent": opponent["username"],
                "color": color,
                "result": result,
                "player_rating": player.get("rating"),
                "opponent_rating": opponent.get("rating"),
                "time_control": game.get("time_control"),
                "date": end_date,
                "time_played": seconds_played,
            }

            records.append(record)

        except Exception as e:
            print("Skipping game:", e)

    return pd.DataFrame(records)
