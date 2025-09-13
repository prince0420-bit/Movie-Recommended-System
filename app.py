import streamlit as st
import pickle
import requests
import pandas as pd
import random

# ------------------ Page Config ------------------
st.set_page_config(page_title="🎬 Movie Recommender", layout="wide")

# ------------------ CSS Styling ------------------
st.markdown("""
    <style>
    body {
        background-color: #141414;
        color: white;
        font-family: 'Segoe UI', sans-serif;
    }
    .recommend-card {
        background-color: #1f1f1f;
        border-radius: 15px;
        padding: 10px;
        margin: 10px;
        box-shadow: 0px 4px 12px rgba(0,0,0,0.5);
        transition: transform 0.3s ease-in-out;
        text-align: center;
    }
    .recommend-card:hover {
        transform: scale(1.07);
        background-color: #292929;
    }
    .movie-title {
        font-size: 16px;
        font-weight: bold;
        margin-top: 8px;
        color: #ffffff;
    }
    .tmdb-link {
        font-size: 13px;
        color: #e50914;
        text-decoration: none;
    }
    .tmdb-link:hover {
        text-decoration: underline;
        color: #ff4c4c;
    }
    .stButton>button {
        background: linear-gradient(45deg, #e50914, #b20710);
        color: white;
        border-radius: 12px;
        padding: 10px 20px;
        border: none;
        font-weight: bold;
        font-size: 16px;
        transition: 0.3s;
    }
    .stButton>button:hover {
        background: linear-gradient(45deg, #ff1f1f, #d40b0b);
        transform: scale(1.05);
    }
    </style>
""", unsafe_allow_html=True)

# ------------------ Fallback Posters ------------------
FALLBACK_POSTERS = [
    "https://via.placeholder.com/500x750?text=Poster+Not+Available",
    "https://via.placeholder.com/500x750/000000/FFFFFF?text=No+Image",
    "https://via.placeholder.com/500x750/FF0000/FFFFFF?text=Error"
]

# ------------------ Fetch Poster ------------------
def fetch_poster(movie_id):
    url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key=4e29a8870cd51f655b1d7e1ebb6d99f6&language=en-US"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        poster_path = data.get('poster_path')
        if poster_path:
            return "https://image.tmdb.org/t/p/w500/" + poster_path
    except Exception as e:
        st.warning(f"⚠️ Could not fetch poster for movie_id={movie_id}. Error: {e}")
    return random.choice(FALLBACK_POSTERS)

# ------------------ Recommend Movies ------------------
def recommend(movie):
    index = movies[movies['title'] == movie].index[0]
    distances = sorted(list(enumerate(similarity[index])), reverse=True, key=lambda x: x[1])
    recommended_movie_names = []
    recommended_movie_poster = []
    recommended_movie_ids = []
    for i in distances[1:6]:
        movie_id = movies.iloc[i[0]].movie_id
        recommended_movie_ids.append(movie_id)
        recommended_movie_poster.append(fetch_poster(movie_id))
        recommended_movie_names.append(movies.iloc[i[0]].title)
    return recommended_movie_names, recommended_movie_poster, recommended_movie_ids

# ------------------ UI Header ------------------
st.markdown("<h1 style='text-align:center; color:#e50914;'>🍿 Movie Recommender</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center; font-size:18px;'>Find movies similar to your favorites 🎥</p>", unsafe_allow_html=True)

# ------------------ Load Data ------------------
movies_dict = pickle.load(open('movie_dict (2).pkl', 'rb'))
movies = pd.DataFrame(movies_dict)
similarity = pickle.load(open('similarity.pkl', 'rb'))

# ------------------ Select Movie ------------------
movie_list = movies['title'].values
selected_movie = st.selectbox("🔍 Search a movie:", movie_list)

# ------------------ Show Recommendations ------------------
if st.button('✨ Show Recommendations'):
    names, posters, ids = recommend(selected_movie)

    cols = st.columns(5)
    for i, col in enumerate(cols):
        with col:
            st.markdown(
                f"""
                <div class="recommend-card">
                    <img src="{posters[i]}" style="width:100%; border-radius:12px;">
                    <div class="movie-title">{names[i]}</div>
                    <a href="https://www.themoviedb.org/movie/{ids[i]}" target="_blank" class="tmdb-link">🔗 View on TMDB</a>
                </div>
                """,
                unsafe_allow_html=True
            )
