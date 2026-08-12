Chess Analytics Dashboard

An end-to-end data pipeline and analytics dashboard for chess.com game history. Pulls a player's games via the chess.com public API, processes and loads them into PostgreSQL, and visualizes performance trends through an interactive Streamlit dashboard.

Features
Data ingestion — pulls a player's full game archive for a given year from the chess.com public API
Processing — parses raw game data into structured records (result, color, ratings, time control, game duration)
Storage — loads data into PostgreSQL with upsert handling, so re-pulling data is safe and idempotent
Dashboard — compare two players side by side across three tabs:
Rating Progression — per-game rating trajectory on a single chart with one line per player
Win Rate — monthly win rate comparison
Games Played — monthly game volume comparison
Filterable by year and time control (bullet, blitz, rapid, daily)
API layer — FastAPI backend exposing pull and query endpoints, decoupled from the dashboard
Tech Stack
Python — data processing and pipeline orchestration
FastAPI — REST API for data ingestion and querying
PostgreSQL — relational storage with indexed queries
SQLAlchemy — database access layer
Streamlit — interactive dashboard frontend
Matplotlib — chart rendering for the rating progression view
Docker / Docker Compose — containerized multi-service setup
Architecture
chess.com API → ingestion → processing → PostgreSQL → FastAPI → Streamlit

The pipeline runs as three containerized services:

db — PostgreSQL database
api — FastAPI service handling data pulls and queries, applies the schema on startup
dashboard — Streamlit frontend that calls the API
Getting Started
Prerequisites
Docker and Docker Compose
Run locally
bash
docker-compose up --build

Once running:

Dashboard: http://localhost:8501
API docs: http://localhost:8000/docs
Pulling data

From the sidebar, enter a chess.com username and select a year, then click Pull Data. This triggers the API to fetch that player's games for the given year and load them into the database.

You can also pull data directly via the API:

bash
curl http://localhost:8000/pull/{username}/{year}
Project Structure
chess-data-pipeline/
├── api/                # FastAPI app and database queries
│   ├── main.py
│   └── queries.py
├── dashboard/          # Streamlit frontend
│   └── app.py
├── database/           # DB connection, schema, and load logic
│   ├── connection.py
│   ├── load_data.py
│   ├── schema.sql
│   └── session.py
├── ingestion/          # chess.com API client
│   └── fetch_games.py
├── processing/         # Raw game parsing/transformation
│   └── transform_games.py
├── pipeline/           # Standalone pipeline runner (non-API path)
│   └── run_pipeline.py
├── docker-compose.yml
└── requirements.txt
Dashboard

The dashboard is organised into a sidebar and three tabs:

Sidebar — enter a chess.com username and year to pull game data into the database
Rating Progression tab — plots per-game rating for both players on a single Matplotlib chart, with month labels on the x-axis and a colour-coded legend
Win Rate tab — monthly win rate as a line chart, one line per player
Games Played tab — monthly game count as a line chart, one line per player

All charts share the same Year and Time Control filters, applied via dropdowns in the main view.

Notes & Known Limitations
Game duration (time_played) is only reliably available for daily/correspondence games. The chess.com API does not return a start_time for most blitz/bullet games, so this field is NULL for the majority of games. A more accurate duration metric could be derived from %clk annotations embedded in each game's PGN — a planned future improvement.
Data is pulled per player, per year. Bulk historical backfills would benefit from a queued/batched approach to respect chess.com's rate limits.
Future Improvements
Parse PGN clock annotations for accurate per-game and per-move timing data
Add opening-based win rate breakdown
Support comparing more than two players at once
Add automated tests for the ingestion and processing layers