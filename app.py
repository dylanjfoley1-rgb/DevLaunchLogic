import os
from pathlib import Path

import pandas as pd
import streamlit as st

st.set_page_config(page_title="DevLaunchLogic", page_icon="🎮", layout="wide")

CSV_PATH = Path(__file__).parent / "steam_games.csv"
MODELS = ["gemini-3.5-flash-lite", "gemini-3.1-flash-lite", "gemini-flash-lite-latest"]


@st.cache_data
def load_data():
    return pd.read_csv(CSV_PATH)


games = load_data()


# ---------------------------------------------------------------------------
# Analysis functions (unchanged from the notebook)
# ---------------------------------------------------------------------------
def game_cost(df, target_genre='RPG'):
    genre_df = df[df['genres'].str.contains(target_genre, na=False)].copy()
    free_df = genre_df[genre_df['price'] == 0].groupby('release_year')['price'].count()
    total_paid_df = genre_df[genre_df['price'] > 0].groupby('release_year')['price'].count()
    paid_df = genre_df[genre_df['price'] > 0]
    avg_price_by_year = paid_df.groupby('release_year')['price'].mean()
    game_count_by_year = genre_df.groupby('release_year')['price'].count()
    summary_df = pd.DataFrame({
        'Average Paid Price': avg_price_by_year,
        'Free Games': free_df,
        'Paid Games': total_paid_df,
        'Total Games': game_count_by_year,
    }).round(2)
    return summary_df


class CCUAnalyzer:
    def __init__(self, df, target_genre='RPG'):
        self.df = df
        self.target_genre = target_genre

    def filter_by_genre(self):
        set = self.df[self.df['genres'].str.contains(self.target_genre, na=False)].copy()
        return set[set['peak_ccu'] > 0]

    def higher_peak_ccu(self):
        genre_df = self.filter_by_genre()
        free_df = genre_df[genre_df['price'] == 0]
        paid_df = genre_df[genre_df['price'] > 0]
        free_peak_ccu = free_df.groupby('release_year')['peak_ccu'].max()
        paid_peak_ccu = paid_df.groupby('release_year')['peak_ccu'].max()
        summary_df = pd.DataFrame({
            'Free Peak CCU': free_peak_ccu,
            'Paid Peak CCU': paid_peak_ccu,
        }).round(2)
        return summary_df


def review_analysis(df, target_genre='RPG'):
    genre_df = df[df['genres'].str.contains(target_genre, na=False)].copy()
    free_df = genre_df[genre_df['price'] == 0]
    paid_df = genre_df[genre_df['price'] > 0]
    free_review_avg = round(free_df["num_reviews_total"].mean(), 2)
    paid_review_avg = round(paid_df["num_reviews_total"].mean(), 2)
    free_pct_pos = round(free_df["pct_pos_total"].median(), 2)
    paid_pct_pos = round(paid_df["pct_pos_total"].median(), 2)
    summary_df = pd.DataFrame(
        {'Free Games': [free_review_avg, free_pct_pos],
         'Paid Games': [paid_review_avg, paid_pct_pos]},
        index=["Average Reviews", "Median Positive Percentage"],
    ).round(2)
    return summary_df


# ---------------------------------------------------------------------------
# Gemini recommendation
# ---------------------------------------------------------------------------
def get_api_key():
    try:
        return st.secrets["GOOGLE_API_KEY"]
    except Exception:
        return os.environ.get("GOOGLE_API_KEY")


def get_recommendation(results_df):
    from google import genai

    key = get_api_key()
    if not key:
        raise RuntimeError("GOOGLE_API_KEY is not set in Streamlit secrets.")
    client = genai.Client(api_key=key)
    prompt = (
        "You are a game market analyst tool for a game developer evaluating "
        f"Free-to-Play vs. Paid based on these results: {results_df.to_string()}."
        "Give 2 sentences on what a developer should do strategically and "
        "acknowledge any limitations"
    )
    last_error = None
    for model in MODELS:
        try:
            response = client.models.generate_content(model=model, contents=prompt)
            return response.text
        except Exception as e:
            last_error = e
    raise last_error


# ---------------------------------------------------------------------------
# UI
# ---------------------------------------------------------------------------
st.title("🎮 DevLaunchLogic")
st.write(
    "Helps developers decide whether to launch a **free-to-play** or "
    "**pay-to-play** game by comparing pricing, peak concurrent users, and "
    "reviews across Steam games in the same genre."
)

# Build genre list from the data
all_genres = (
    games["genres"].dropna().str.split(r"[,;|]").explode().str.strip()
)
genre_options = sorted(g for g in all_genres.unique() if g)
default_idx = genre_options.index("RPG") if "RPG" in genre_options else 0

with st.sidebar:
    st.header("Your game")
    target_genre = st.selectbox("Target genre", genre_options, index=default_idx)
    st.caption(f"Dataset: {len(games):,} Steam games")

cost_results = game_cost(games, target_genre)
ccu_results = CCUAnalyzer(games, target_genre).higher_peak_ccu()
review_results = review_analysis(games, target_genre)

if cost_results.empty:
    st.warning(f"No games found for genre '{target_genre}'. Try another genre.")
    st.stop()

tab_price, tab_ccu, tab_reviews, tab_ai = st.tabs(
    ["💰 Pricing", "👥 Peak CCU", "⭐ Reviews", "🤖 AI Recommendation"]
)

with tab_price:
    st.subheader(f"What {target_genre} games cost, by release year")
    st.line_chart(cost_results["Average Paid Price"])
    st.dataframe(cost_results, use_container_width=True)

with tab_ccu:
    st.subheader("Which model hits the highest peak concurrent users?")
    st.line_chart(ccu_results)
    st.dataframe(ccu_results, use_container_width=True)
    st.caption("Blank values mean no free (or paid) games with CCU data that year.")

with tab_reviews:
    st.subheader("Free vs. paid reviews")
    st.dataframe(review_results, use_container_width=True)

with tab_ai:
    st.subheader("Strategic recommendation")
    st.write("Gemini reads the three tables above and gives a short recommendation.")
    if st.button("Generate recommendation"):
        results = pd.concat([review_results, ccu_results, cost_results], axis=1)
        with st.spinner("Asking Gemini..."):
            try:
                st.session_state["rec"] = (target_genre, get_recommendation(results))
            except Exception as e:
                st.session_state["rec"] = None
                st.warning(f"Gemini recommendation unavailable right now: {e}")

    rec = st.session_state.get("rec")
    if rec and rec[0] == target_genre:
        st.info(rec[1])
