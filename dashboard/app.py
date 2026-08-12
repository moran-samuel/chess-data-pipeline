import streamlit as st
import requests
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

API_URL = "http://api:8000"

st.set_page_config(
    page_title="Chess Analytics Dashboard",
    page_icon="♟️",
    layout="wide",
)

st.title("♟️ Chess Analytics Dashboard")
st.caption("Compare player statistics pulled from chess.com")

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.header("Pull Data")
    pull_player = st.text_input("chess.com username")
    pull_year = st.selectbox("Year", options=list(range(2007, 2027)), index=17)

    if "refresh" not in st.session_state:
        st.session_state.refresh = 0

    if st.button("Pull Data", use_container_width=True, type="primary"):
        if not pull_player:
            st.warning("Enter a username first.")
        else:
            with st.spinner(f"Pulling {pull_player} ({pull_year})…"):
                try:
                    response = requests.get(
                        f"{API_URL}/pull/{pull_player}/{pull_year}", timeout=60
                    )
                    if response.status_code == 200:
                        st.success(response.json().get("message", "Done!"))
                        st.session_state.refresh += 1
                        st.cache_data.clear()
                    else:
                        st.error(f"API returned status {response.status_code}")
                        st.code(response.text[:500])
                except requests.exceptions.RequestException as e:
                    st.error(f"Could not reach the API: {e}")

    st.divider()
    st.caption("Data is cached. Pull new data to refresh charts.")


# ── Data loaders ──────────────────────────────────────────────────────────────
@st.cache_data
def load_metadata(refresh_key):
    try:
        players = requests.get(f"{API_URL}/players", timeout=10).json()
        years = requests.get(f"{API_URL}/years", timeout=10).json()
        time_controls = requests.get(f"{API_URL}/time_controls", timeout=10).json()
        return players, years, time_controls
    except requests.exceptions.RequestException as e:
        st.error(f"Could not reach the API: {e}")
        return [], [], []


@st.cache_data
def load_monthly_stats(p1, p2, year, time_control):
    try:
        p1_res = requests.get(
            f"{API_URL}/monthly_stats/{p1}/{year}/{time_control}", timeout=10
        )
        p2_res = requests.get(
            f"{API_URL}/monthly_stats/{p2}/{year}/{time_control}", timeout=10
        )
        if p1_res.status_code != 200 or p2_res.status_code != 200:
            return pd.DataFrame()
        p1_data, p2_data = p1_res.json(), p2_res.json()
        if not p1_data or not p2_data:
            return pd.DataFrame()
        p1_df = pd.DataFrame(p1_data)
        p2_df = pd.DataFrame(p2_data)
        p1_df["player"] = p1
        p2_df["player"] = p2
        return pd.concat([p1_df, p2_df], ignore_index=True)
    except requests.exceptions.RequestException:
        return pd.DataFrame()


@st.cache_data
def load_rating_progression(player, year, time_control):
    try:
        res = requests.get(
            f"{API_URL}/rating_progression/{player}/{year}/{time_control}", timeout=10
        )
        if res.status_code != 200 or not res.json():
            return pd.DataFrame()
        df = pd.DataFrame(res.json())
        df["date"] = pd.to_datetime(df["date"])
        return df.set_index("date")
    except requests.exceptions.RequestException:
        return pd.DataFrame()


# ── Main content ──────────────────────────────────────────────────────────────
players, years, time_controls = load_metadata(st.session_state.refresh)

if not players:
    st.info(
        "👆 Enter a username in the sidebar and click **Pull Data** to get started."
    )
    st.stop()

# Filters row
col1, col2, col3, col4 = st.columns(4)
with col1:
    player1 = st.selectbox("Player 1", options=players)
with col2:
    player2 = st.selectbox("Player 2", options=players)
with col3:
    year = st.selectbox("Year", options=years)
with col4:
    time_control = st.selectbox("Time Control", options=time_controls)

st.divider()

# Tabs
tab1, tab2, tab3 = st.tabs(["📈 Rating Progression", "🏆 Win Rate", "🎮 Games Played"])

with tab1:
    p1_ratings = load_rating_progression(player1, year, time_control)
    p2_ratings = load_rating_progression(player2, year, time_control)

    if p1_ratings.empty and p2_ratings.empty:
        st.info("No rating data available for this selection.")
    else:
        frames = []
        if not p1_ratings.empty:
            df1 = p1_ratings.reset_index()
            df1["player"] = player1
            frames.append(df1)
        if not p2_ratings.empty:
            df2 = p2_ratings.reset_index()
            df2["player"] = player2
            frames.append(df2)

        combined = pd.concat(frames, ignore_index=True)
        combined["date"] = pd.to_datetime(combined["date"])

        fig, ax = plt.subplots(figsize=(10, 4))

        for player, group in combined.groupby("player"):
            ax.plot(group["date"], group["player_rating"], label=player, linewidth=1.5)

        ax.xaxis.set_major_locator(mdates.MonthLocator())
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
        ax.set_ylabel("Rating")
        ax.set_xlabel("")
        ax.legend()
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        fig.tight_layout()

        st.pyplot(fig)
        plt.close(fig)

with tab2:
    df = load_monthly_stats(player1, player2, year, time_control)
    if df.empty:
        st.info("No data available for this selection.")
    else:
        try:
            pivot = df.pivot_table(
                index="month", columns="player", values="win_rate", aggfunc="first"
            )
            st.line_chart(pivot, use_container_width=True)
        except Exception as e:
            st.error(f"Error creating chart: {e}")

with tab3:
    df = load_monthly_stats(player1, player2, year, time_control)
    if df.empty:
        st.info("No data available for this selection.")
    else:
        try:
            pivot = df.pivot_table(
                index="month", columns="player", values="games_played", aggfunc="first"
            )
            st.line_chart(pivot, use_container_width=True)
        except Exception as e:
            st.error(f"Error creating chart: {e}")
