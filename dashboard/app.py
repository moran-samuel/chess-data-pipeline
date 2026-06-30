import streamlit as st
import requests
import pandas as pd


@st.cache_data
def load_metadata(refresh_key):
    try:
        players = requests.get(f"{API_URL}/players", timeout=10).json()
        years = requests.get(f"{API_URL}/years", timeout=10).json()
        time_controls = requests.get(f"{API_URL}/time_controls", timeout=10).json()
    except requests.exceptions.RequestException as e:
        st.error(f"Could not reach the API: {e}")
        return [], [], []
    return players, years, time_controls


@st.cache_data
def load_monthly_stats(p1, p2, year, time_control):
    p1_stats = requests.get(f"{API_URL}/monthly_stats/{p1}/{year}/{time_control}")
    p2_stats = requests.get(f"{API_URL}/monthly_stats/{p2}/{year}/{time_control}")

    if p1_stats.status_code != 200 or p2_stats.status_code != 200:
        st.error("Failed to load stats from API")
        return pd.DataFrame()

    if p1_stats.status_code != 200 or p2_stats.status_code != 200:
        st.error("Failed to load stats from API")
        return pd.DataFrame()

    p1_data = p1_stats.json()
    p2_data = p2_stats.json()

    if not p1_data or not p2_data:
        st.warning("No data available for one or both players in the selected period")
        return pd.DataFrame()

    p1_df = pd.DataFrame(p1_data)
    p2_df = pd.DataFrame(p2_data)

    p1_df["player"] = p1
    p2_df["player"] = p2

    df = pd.concat([p1_df, p2_df], ignore_index=True)
    return df


API_URL = "http://api:8000"

st.title("♟️ Chess Analytics Dashboard")

# Input
pull_player = st.text_input("Enter player username")
pull_year = st.selectbox("Enter year", options=list(range(2007, 2027)))

if "refresh" not in st.session_state:
    st.session_state.refresh = 0

if st.button("Pull Data"):
    # Get stats
    try:
        response = requests.get(f"{API_URL}/pull/{pull_player}/{pull_year}", timeout=30)
        if response.status_code == 200:
            st.write(response.json())
            st.session_state.refresh += 1
        else:
            st.error(f"API returned status {response.status_code}")
            st.code(response.text[:1000])
    except requests.exceptions.RequestException as e:
        st.error(f"Could not reach the API: {e}")

players, years, time_controls = load_metadata(st.session_state.refresh)

if not players:
    st.info("No data yet. Enter a username above and click 'Pull Data' to get started.")
    st.stop()

col1, col2 = st.columns(2)

with col1:
    player1 = st.selectbox("Player 1", options=players)

with col2:
    player2 = st.selectbox("Player 2", options=players)

year = st.selectbox("Year", options=years)

time_control = st.selectbox("Time Control", options=time_controls)

chart_type = st.selectbox("Chart Type", ["Win Rate", "Time Played", "Games Played"])

df = load_monthly_stats(player1, player2, year, time_control)

if df.empty:
    st.warning("No data to display. Please select different filters or pull data.")
else:
    try:
        if chart_type == "Games Played":
            pivot = df.pivot_table(
                index="month", columns="player", values="games_played", aggfunc="first"
            )
            st.line_chart(pivot)

        elif chart_type == "Win Rate":
            pivot = df.pivot_table(
                index="month", columns="player", values="win_rate", aggfunc="first"
            )
            st.line_chart(pivot)

        # elif chart_type == "Time Played":
        #     pivot = df.pivot_table(
        #         index="month", columns="player", values="time_played", aggfunc="first"
        #     )
        #     st.line_chart(pivot)

    except Exception as e:
        st.error(f"Error creating chart: {str(e)}")
        st.write("Data shape:", df.shape)
        st.write("Data columns:", df.columns.tolist())
        st.dataframe(df)
