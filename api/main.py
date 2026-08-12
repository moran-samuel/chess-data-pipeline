from fastapi import FastAPI
from api.queries import (
    get_games,
    get_players,
    get_rating_progression,
    get_time_controls,
    get_years,
    get_monthly_stats,
)
from ingestion.fetch_games import fetch_games
from processing.transform_games import process_games
from database.load_data import load_games
from database.session import init_schema

app = FastAPI()


@app.on_event("startup")
def on_startup():
    init_schema()


@app.get("/")
def root():
    return {"message": "Chess Data API running"}


@app.get("/games")
def games(limit: int = 10):
    return get_games(limit)


@app.get("/pull/{username}/{year}")
def pull(username: str, year: int):
    games = fetch_games(username, year)

    if games == []:
        return {"message": "No games found for this player and year"}

    df = process_games(games, username)

    # print(df.head())

    # print("Loading data into database...")
    load_games(df)
    # print("Done.")

    return {"message": "Pulling latest chess data"}


@app.get("/players")
def players(limit: int = 100):
    return get_players(limit)


@app.get("/years")
def years(limit: int = 100):
    return get_years(limit)


@app.get("/time_controls")
def time_controls(limit: int = 100):
    return get_time_controls(limit)


@app.get("/rating_progression/{player}/{year}/{time_control}")
def rating_progression(player: str, year: int, time_control: str):
    return get_rating_progression(player, year, time_control)


@app.get("/monthly_stats/{player}/{year}/{time_control}")
def monthly_stats(player: str, year: int, time_control: str):
    return get_monthly_stats(player, year, time_control)
