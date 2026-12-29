import csv
import os
import math
from datetime import datetime
from urllib.parse import quote_plus
import streamlit as st
import recommendation as rec
import base64
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
def get_base64(file):
    with open(file, "rb") as f:
        data = f.read()
    return base64.b64encode(data).decode()
# -------------------- PAGE SETTINGS --------------------
st.set_page_config(
    page_title="CineMatch | Movie Discovery",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)
bg = get_base64("background1.png")
page_bg = f"""
<style>

[data-testid="stAppViewContainer"] {{
    background: linear-gradient(rgba(0,0,0,0.75),
                                rgba(0,0,0,0.75)),
                url("data:image/png;base64,{bg}");
    background-size: cover;
    background-position: center;
    background-repeat: no-repeat;
    background-attachment: fixed;
}}

[data-testid="stHeader"] {{
    background: rgba(0,0,0,0);
}}

[data-testid="stSidebar"] {{
    background: rgba(18,18,18,0.75);
}}

</style>
"""

st.markdown(page_bg, unsafe_allow_html=True)
st.markdown("""
<style>

.login-box{
    max-width:500px;
    margin:auto;
    padding:10px 25px 20px;
    background:rgba(15,15,15,0.75);
    border-radius:20px;
    border:1px solid rgba(255,255,255,0.15);
    box-shadow:0 0 25px rgba(0,0,0,0.5);
    backdrop-filter: blur(8px);
}

.login-title{
    text-align:center;
    color:#E50914;
    font-size:58px;
    font-weight:bold;
}

.login-subtitle{
    text-align:center;
    color:white;
    font-size:20px;
    margin-bottom:10px;
}

.login-text{
    text-align:center;
    color:#cccccc;
    margin-bottom:4px;
}
</style>
""", unsafe_allow_html=True)
# -------------------- HELPERS --------------------
def fetch_poster(movie_data):
    poster_path = str(movie_data.get("poster_path", "")).strip()
    if poster_path and poster_path.lower() != "nan":
        return "https://image.tmdb.org/t/p/w500" + poster_path
    return None


def safe_number(value):
    try:
        number = float(value)
        return number if math.isfinite(number) else None
    except (TypeError, ValueError):
        return None


def get_movie_row(title):
    result = rec.movies[rec.movies["title"] == title]
    return None if result.empty else result.iloc[0]
# -------------------- PROFESSIONAL CINEMA THEME --------------------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap');

    .stApp {
       color: #f5f2ed;
       font-family: 'DM Sans', sans-serif;
       background: transparent;
    }
    [data-testid="stHeader"] { background: rgba(0,0,0,0); }
    [data-testid="stSidebar"] {
        background: #10141d;
        border-right: 1px solid rgba(220, 170, 100, .18);
    }
    h1, h2, h3 { color: #fff7ec !important; }
    h1 { font-family: 'Playfair Display', serif !important; letter-spacing: .3px; }
    p, label, .stCaption { color: #d1d3d8; }
    .hero {
        padding:40px;
        max-width:850px;
        margin:auto;
        border: 1px solid rgba(226, 176, 112, .28);
        border-radius: 22px;
        background: linear-gradient(110deg, rgba(53, 35, 32, .92), rgba(22, 29, 41, .96));
        box-shadow: 0 18px 50px rgba(0,0,0,.25);
        margin: 8px 0 24px 0;
    }
    .hero-kicker {
        color: #e4b978;
        text-transform: uppercase;
        letter-spacing: 3px;
        font-size: 11px;
        font-weight: 700;
    }
    .hero-title {
        color: #fff8ee;
        font-family: 'Playfair Display', serif;
        font-size: clamp(32px, 5vw, 48px);
        font-weight: 700;
        margin: 8px 0;
    }
    .hero-copy { color: #d5d3d0; font-size: 15px; }
    .section-label {
        color: #e4b978;
        text-transform: uppercase;
        letter-spacing: 2px;
        font-size: 11px;
        font-weight: 700;
        margin-bottom: 5px;
    }
    .movie-panel {
        background: rgba(26, 32, 43, .88);
        border: 1px solid rgba(226, 176, 112, .18);
        border-radius: 18px;
        padding: 16px;
        margin-bottom: 14px;
    }
    .movie-title {
        color: #fff8ee;
        font-weight: 700;
        font-size: 16px;
        min-height: 42px;
        margin: 10px 0 5px 0;
    }
    .movie-meta { color: #e4b978; font-size: 12px; margin: 3px 0; }
    .movie-overview { color: #c7cbd2; font-size: 12px; line-height: 1.5; }
    div.stButton > button, div.stLinkButton > a {
        border-radius: 10px;
        border: 1px solid rgba(228,185,120,.45);
        background: linear-gradient(135deg, #bd8244, #8f552f);
        color: #fff !important;
        font-weight: 700;
        min-height: 42px;
    }
    div.stButton > button:hover, div.stLinkButton > a:hover {
        border-color: #f1d2a3;
        background: linear-gradient(135deg, #d49a59, #a56538);
        color: #fff !important;
    }
    div[data-baseweb="input"] > div, div[data-baseweb="select"] > div {
        background: #171e2a;
        border-color: #414958;
        border-radius: 10px;
    }
    hr { border-color: rgba(226,176,112,.18); }
    </style>
    """,
    unsafe_allow_html=True,
)
# ---------------- LOGIN PAGE ----------------

if not st.session_state.logged_in:

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown("""
    <div class="login-title">
        🎬 CineMatch
    </div>

    <div class="login-subtitle">
        Movie Recommendation System
    </div>

    <div style="text-align:center;
                color:white;
                font-size:30px;
                font-weight:bold;
                margin-top:20px;">
        Welcome Back!
    </div>

    <div class="login-text">
        Sign in to continue
    </div>
    """, unsafe_allow_html=True)
    left, center, right = st.columns([1,2,1])
    with center:
        st.markdown('<div class="login-box">', unsafe_allow_html=True)

        username = st.text_input("👤 Username")

        password = st.text_input(
            "🔒 Password",
            type="password"
        )
        if st.button("🔐 Login", use_container_width=True):

            if username == "admin" and password == "1234":
                st.session_state.logged_in = True
                st.session_state.username = username
                st.rerun()
            else:
                st.error("Invalid Username or Password")

        st.markdown("</div>", unsafe_allow_html=True)

    st.stop()

# -------------------- HEADER --------------------
st.markdown("""
<div style="
background:rgba(15,15,15,0.75);
padding:40px;
border-radius:25px;
text-align:center;
max-width:900px;
margin:auto;
backdrop-filter:blur(10px);
">

<h1 style="font-size:60px;color:white;">
🎬 CineMatch
</h1>

<h3 style="color:#ff4b4b;">
Discover Your Next Favourite Movie
</h3>

<p style="font-size:20px;color:white;">
Find movies you'll love based on genre, keywords and movie descriptions.
</p>

</div>
""", unsafe_allow_html=True)

# -------------------- SIDEBAR --------------------
with st.sidebar:
    st.markdown("## 🎞️ CineMatch")
    st.caption("A smarter way to discover your next movie.")
    st.divider()
    st.markdown("**How it works**")
    st.write("1. Search and select a movie.")
    st.write("2. Get five similar recommendations.")
    st.write("3. Explore trailers and streaming options.")
    st.write("4. Save movies to your watch history.")
    st.divider()
    st.caption("Built with Python, Pandas, Scikit-learn and Streamlit.")
    st.divider()
    st.markdown("### 👤 User")
    st.success(f"Logged in as: {st.session_state.username}")
    if st.button("🚪 Logout", use_container_width=True):
        st.session_state.logged_in = False
        st.rerun()

# -------------------- MOVIE SEARCH --------------------
st.markdown('<div class="section-label">01 / Choose a movie</div>', unsafe_allow_html=True)
st.markdown("<br>", unsafe_allow_html=True)

st.markdown("""
<h2 style="text-align:center;color:white;">
🍿 Find Your Next Favourite Movie
</h2>

<p style="text-align:center;color:#d0d0d0;font-size:18px;">
Choose a movie and discover five similar recommendations.
</p>
""", unsafe_allow_html=True)
movie_list = rec.movies["title"].sort_values().tolist()
selected_movie = st.selectbox(
    "🎥 Select a Movie",
    movie_list,
    label_visibility="collapsed"
)


movie_query = st.text_input(
    "Search movie",
    placeholder="Try Lagaan, 3 Idiots, Baahubali...",
    label_visibility="collapsed",
)

selected_movie = None
if movie_query.strip():
    matching_movies = (
        rec.movies[
            rec.movies["title"].astype(str).str.contains(
                movie_query.strip(), case=False, na=False, regex=False
            )
        ]["title"]
        .dropna()
        .drop_duplicates()
        .tolist()[:30]
    )

    if matching_movies:
        selected_movie = st.selectbox("Choose the exact movie", matching_movies)
    else:
        st.warning("No matching movie found. Try another title.")

if selected_movie:
    selected_info = get_movie_row(selected_movie)
    st.markdown("---")
    left, right = st.columns([1, 2], gap="large")

    with left:
        st.markdown("## 🎬 Quick Facts")
        if selected_info is not None:

            language = selected_info.get("original_language", "N/A").upper()
            genres = selected_info.get("genres", "")
            st.write(f"🌐 **Language:** {language}")
            st.write(f"🎭 **Genres:** {', '.join(genres.split())}")
            release_date = selected_info.get("release_date")
            if isinstance(release_date, str) and len(release_date) >= 4:
                st.write(f"📅 **Release Year:** {release_date[:4]}")

            rating = safe_number(selected_info.get("vote_average"))
            if rating is not None:
                st.write(f"⭐ **Rating:** {rating:.1f}/10")

            runtime = safe_number(selected_info.get("runtime"))
            if runtime is not None:
                st.write(f"⏱ **Runtime:** {int(runtime)} min")
    with right:
        st.markdown('<div class="section-label">Selected film</div>', unsafe_allow_html=True)
        st.subheader(selected_movie)

        if selected_info is not None:
            release_date = selected_info.get("release_date")
            if isinstance(release_date, str) and len(release_date) >= 4 and release_date[:4].isdigit():
                st.markdown(f"**Release year:** {release_date[:4]}")
            overview = selected_info.get("overview")
            if isinstance(overview, str) and overview.strip() and overview.lower() != "nan":
                st.write(overview)
            else:
                st.caption("No overview is available for this movie.")

        st.markdown("#### Explore this movie")
        trailer_url = "https://www.youtube.com/results?search_query=" + quote_plus(
            f"{selected_movie} official trailer"
        )
        justwatch_url = "https://www.justwatch.com/in/search?q=" + quote_plus(selected_movie)

        action1, action2 = st.columns(2)
        with action1:
            st.link_button("▶ Search Trailer on YouTube", trailer_url, use_container_width=True)
        with action2:
            st.link_button("🍿 Find Where to Watch", justwatch_url, use_container_width=True)

        st.caption(
            "The trailer button opens YouTube search results for the official trailer. "
            "Choose a result to play it."
        )


# -------------------- WATCH HISTORY --------------------
st.markdown("---")
st.markdown('<div class="section-label">02 / Your collection</div>', unsafe_allow_html=True)
st.subheader("📚 Watching history")

history_file = "watch_history.csv"

if selected_movie:
    if st.button("✓ Mark selected movie as watched", use_container_width=False):
        history = []
        if os.path.exists(history_file):
            with open(history_file, "r", newline="", encoding="utf-8") as file:
                history = list(csv.DictReader(file))

        already_watched = any(row.get("Movie") == selected_movie for row in history)
        if already_watched:
            st.info("This movie is already in your watching history.")
        else:
            file_exists_with_data = os.path.exists(history_file) and os.path.getsize(history_file) > 0
            with open(history_file, "a", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)
                if not file_exists_with_data:
                    writer.writerow(["Movie", "Date Watched"])
                writer.writerow([selected_movie, datetime.now().strftime("%d-%m-%Y %H:%M")])
            st.success("Added to your watching history!")
            st.rerun()

if os.path.exists(history_file):
    with open(history_file, "r", newline="", encoding="utf-8") as file:
        watched_movies = list(csv.DictReader(file))
    if watched_movies:
        st.dataframe(watched_movies, use_container_width=True, hide_index=True)
    else:
        st.info("Your watch history is empty. Mark a movie as watched to save it.")
else:
    st.info("Your watch history is empty. Mark a movie as watched to save it.")


# -------------------- RECOMMENDATIONS --------------------
st.markdown("---")
st.markdown('<div class="section-label">03 / Personal recommendations</div>', unsafe_allow_html=True)
st.subheader("✨ Movies you may like")

if "recommendations" not in st.session_state:
    st.session_state.recommendations = []
if "recommendation_source" not in st.session_state:
    st.session_state.recommendation_source = ""

if st.button("🎬 Get Recommendations", type="primary", use_container_width=True):
    if selected_movie:
        with st.spinner("Finding movies with a similar feel..."):
            st.session_state.recommendations = rec.recommend(selected_movie, 5)
            st.session_state.recommendation_source = selected_movie
    else:
        st.warning("Search for and select a movie first.")

recommendations = st.session_state.recommendations
if recommendations:
    st.caption(f"Because you selected: {st.session_state.recommendation_source}")
    cols = st.columns(5, gap="medium")

    for index, movie_title in enumerate(recommendations):
        with cols[index]:
            movie_info = get_movie_row(movie_title)
            if movie_info is None:
                continue

            st.markdown('<div class="movie-panel">', unsafe_allow_html=True)
            poster = fetch_poster(movie_info)
            if poster:
                st.image(poster, use_container_width=True)
            else:
                st.markdown(
                    '<div style="height:190px;display:flex;align-items:center;'
                    'justify-content:center;background:#202938;border-radius:10px;'
                    'font-size:42px;">🎬</div>',
                    unsafe_allow_html=True,
                )

            st.markdown(f'<div class="movie-title">{movie_title}</div>', unsafe_allow_html=True)

            release_date = movie_info.get("release_date")
            if isinstance(release_date, str) and len(release_date) >= 4 and release_date[:4].isdigit():
                st.markdown(
                    f'<div class="movie-meta">📅 {release_date[:4]}</div>',
                    unsafe_allow_html=True,
                )

            rating = safe_number(movie_info.get("vote_average"))
            runtime = safe_number(movie_info.get("runtime"))
            if rating is not None and rating > 0:
                st.markdown(
                    f'<div class="movie-meta">⭐ {rating:.1f}/10</div>',
                    unsafe_allow_html=True,
                )
            if runtime is not None and runtime > 0:
                st.markdown(
                    f'<div class="movie-meta">⏱️ {int(runtime)} min</div>',
                    unsafe_allow_html=True,
                )

            overview = movie_info.get("overview")
            if isinstance(overview, str) and overview.strip() and overview.lower() != "nan":
                short_overview = overview.strip()
                if len(short_overview) > 145:
                    short_overview = short_overview[:145].rsplit(" ", 1)[0] + "..."
                st.markdown(
                    f'<div class="movie-overview">{short_overview}</div>',
                    unsafe_allow_html=True,
                )
            st.markdown("</div>", unsafe_allow_html=True)

            trailer_link = "https://www.youtube.com/results?search_query=" + quote_plus(
                f"{movie_title} official trailer"
            )
            st.link_button("▶ Trailer", trailer_link, use_container_width=True)

# -------------------- FOOTER --------------------
st.markdown(
    """
    <div style="text-align:center;color:#9da3ad;padding:20px 0;">
        <h4>🎬 CineMatch</h4>
        <p>Content-Based Movie Recommendation System</p>
        <p>Developed using Python • Streamlit • Pandas • Scikit-learn</p>
    </div>
    """,
    unsafe_allow_html=True,
)