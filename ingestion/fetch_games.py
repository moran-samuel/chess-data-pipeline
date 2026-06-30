import requests

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}


def fetch_games(username, year):

    url = f"https://api.chess.com/pub/player/{username}/games/archives"

    res = requests.get(url, headers=HEADERS)

    # print(res.status_code)
    # print(res.json())

    if res.status_code != 200:
        print(f"Error fetching archives for {username}: {res.status_code}")
        return []

    archives = res.json().get("archives", [])

    games = []

    for archive_url in archives:
        if f"/{year}/" in archive_url:
            games.extend(fetch_games_from_url(archive_url))

    return games


def fetch_games_from_url(url):

    response = requests.get(url, headers=HEADERS)

    if response.status_code != 200:
        print("Error:", response.status_code)
        return []

    return response.json().get("games", [])
