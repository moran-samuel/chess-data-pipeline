import time
from processing.transform_games import process_games
from database.load_data import load_games
from ingestion.fetch_games import fetch_games
from database.connection import engine
from database.session import init_schema


def wait_for_db(timeout: int = 30):
    start = time.time()
    while True:
        try:
            with engine.connect():
                return
        except Exception:
            if time.time() - start > timeout:
                raise
            print("Waiting for the database to become available...")
            time.sleep(1)


if __name__ == "__main__":
    wait_for_db()
    init_schema()

    games = fetch_games("sammoranchess", 2024)

    df = process_games(games, "sammoranchess")

    print(df.head())

    print("Loading data into database...")
    load_games(df)
    print("Done.")
