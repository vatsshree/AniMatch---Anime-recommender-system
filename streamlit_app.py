import streamlit as st
import pandas as pd
import sys
import os
import time
import requests
import base64

# ---------------------------
# PATHS - MUST BE BEFORE IMPORT
# ---------------------------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE_DIR, "src"))

# Now import after path is set
from recommender import get_recommendations

DATA_PATH = os.path.join(BASE_DIR, "data", "anime.csv")
LOGO_PATH = os.path.join(BASE_DIR, "logo.png")
BG_PATH = os.path.join(BASE_DIR, "bg_pic.jpg")


st.set_page_config(
    page_title="AniMatch - Match It Watch It",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------------------
# BACKGROUND IMAGE
# ---------------------------
if os.path.exists(BG_PATH):
    with open(BG_PATH, "rb") as f:
        bg_base64 = base64.b64encode(f.read()).decode()
    st.markdown(
        f"""
        <style>
        .stApp {{
            background-image: url("data:image/jpg;base64,{bg_base64}");
            background-size: cover;
            background-position: center;
            background-attachment: fixed;
        }}
        </style>
        """,
        unsafe_allow_html=True
    )

# ---------------------------
# CLEAN CSS
# ---------------------------
st.markdown("""
<style>

/* Header */
header[data-testid="stHeader"] {
    background: rgba(0,0,0,0.5) !important;
    height: 50px !important;
}

button[kind="header"],
[data-testid="collapsedControl"] {
    visibility: visible !important;
    background: #dc2626 !important;
    color: white !important;
    border-radius: 50% !important;
    padding: 8px !important;
}

/* Main Container */
.main .block-container {
    padding-top: 1rem !important;
    background: rgba(0, 0, 0, 0.7) !important;
    backdrop-filter: blur(10px) !important;
    border-radius: 20px;
    padding: 2rem;
}

.main .block-container * {
    color: #ffffff !important;
    font-weight: 600 !important;
}

/* Headings */
h1 {
    font-size: 3rem !important;
    font-weight: 800 !important;
}

h2 {
    font-size: 2.2rem !important;
}

h3 {
    font-size: 1.8rem !important;
}

p, li, label {
    font-size: 1.1rem !important;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0a0a0a 0%, #1a1a1a 100%);
    border-right: 2px solid #dc2626;
}

[data-testid="stSidebar"] * {
    color: #ffffff !important;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #dc2626 !important;
}

/* Dropdown */
.stSelectbox > div > div {
    background: rgba(20, 20, 30, 0.85) !important;
    backdrop-filter: blur(10px) !important;
    border-radius: 12px !important;
    border: 1px solid rgba(255, 255, 255, 0.2) !important;
}

.stSelectbox div[data-baseweb="select"] * {
    color: #ffffff !important;
}

div[data-baseweb="popover"] div[role="listbox"] {
    background: rgba(20, 20, 30, 0.95) !important;
    backdrop-filter: blur(10px) !important;
}

/* Slider - ORANGE ONLY */
.stSlider {
    padding-top: 10px !important;
}

.stSlider label {
    color: #ffffff !important;
    font-size: 1.2rem !important;
    font-weight: 600 !important;
}

.stSlider > div > div > div {
    background: #ff8c00 !important;
    height: 6px !important;
}

.stSlider > div > div > div > div {
    background: #ff6600 !important;
    height: 6px !important;
}

/* Target Card */
.target-card {
    background: rgba(10, 10, 15, 0.85) !important;
    backdrop-filter: blur(10px) !important;
    border-radius: 20px !important;
    padding: 1rem !important;
    margin: 1.5rem 0 !important;
    border: 1px solid rgba(220, 38, 38, 0.4) !important;
    transition: 0.3s ease !important;
}

.target-card:hover {
    transform: translateY(-3px) !important;
    border-color: rgba(220, 38, 38, 0.7) !important;
}

.target-card b {
    color: #dc2626 !important;
    font-size: 1.2rem !important;
    display: block;
    margin-bottom: 0.3rem;
}

/* Target card image */
.target-card img {
    width: 50px;
    height: 100px;
    object-fit: cover;
    border-radius: 8px;
}

/* Anime Cards */
.anime-card {
    background: rgba(15, 15, 25, 0.85) !important;
    backdrop-filter: blur(10px) !important;
    border-radius: 14px !important;
    padding: 0.8rem !important;
    transition: 0.3s ease !important;
    border: 1px solid rgba(255, 255, 255, 0.1) !important;
    height: 100%;
    display: flex;
    flex-direction: column;
}

.anime-card:hover {
    transform: translateY(-3px) !important;
    border-color: rgba(220, 38, 38, 0.5) !important;
}

/* Fixed image container - same size for all */
.anime-card .image-container {
    width: 100%;
    aspect-ratio: 0.80;
    overflow: hidden;
    border-radius: 10px;
    margin-bottom: 0.5rem;
    background: linear-gradient(135deg, #dc2626, #b91c1c);
    display: flex;
    align-items: center;
    justify-content: center;
}

.anime-card .image-container img {
    width: 100%;
    height: 100%;
    object-fit: cover;
}

.anime-card h4 {
    color: #ffffff !important;
    font-size: 0.9rem !important;
    margin: 0.3rem 0 !important;
    line-height: 1.3;
}

.anime-card p {
    color: #cccccc !important;
    font-size: 0.75rem !important;
    margin: 0.2rem 0 !important;
}

/* Badges */
.rating-badge {
    background: rgba(220, 38, 38, 0.8) !important;
    padding: 0.15rem 0.5rem !important;
    border-radius: 20px !important;
    font-weight: bold !important;
    display: inline-block;
    margin-right: 0.4rem;
    font-size: 0.7rem !important;
}

.type-badge {
    background: rgba(100, 100, 130, 0.8) !important;
    padding: 0.15rem 0.5rem !important;
    border-radius: 20px !important;
    display: inline-block;
    font-size: 0.65rem !important;
}

/* Score Bar */
.score-bar-container {
    background: rgba(255, 255, 255, 0.2) !important;
    border-radius: 8px !important;
    height: 4px !important;
    margin: 0.5rem 0 0.2rem 0 !important;
}

.score-bar {
    background: linear-gradient(90deg, #dc2626, #f97316) !important;
    height: 100% !important;
    border-radius: 8px !important;
    transition: width 0.3s ease !important;
}

.match-score {
    font-size: 0.65rem !important;
    color: #cccccc !important;
    margin-top: 0.1rem !important;
}

/* Button */
.stButton > button {
    background: linear-gradient(135deg, #dc2626, #b91c1c) !important;
    color: white !important;
    font-size: 1.2rem !important;
    font-weight: bold !important;
    border-radius: 40px !important;
    padding: 0.7rem 2rem !important;
    width: 100% !important;
    border: none !important;
}

.stButton > button:hover {
    transform: scale(1.02) !important;
}

/* Metrics */
[data-testid="stMetricValue"] {
    color: #ffffff !important;
    font-size: 1.2rem !important;
}

[data-testid="stMetricLabel"] {
    color: #cccccc !important;
    font-size: 0.8rem !important;
}

/* Grid Columns - Better Spacing */
div[data-testid="column"] {
    display: flex !important;
    gap: 0.8rem !important;
    padding: 0.2rem !important;
}

/* Force equal height for all cards */
div[data-testid="column"] > div {
    height: 100% !important;
    display: flex !important;
    flex-direction: column !important;
}

.anime-card {
    height: 100% !important;
    display: flex !important;
    flex-direction: column !important;
}

/* Footer */
.footer {
    text-align: center !important;
    background: rgba(10, 10, 15, 0.85) !important;
    backdrop-filter: blur(10px) !important;
    border-radius: 40px !important;
    padding: 0.5rem 1.5rem !important;
    margin: 1.5rem auto !important;
    width: 50% !important;
    max-width: 500px !important;
}

.footer p {
    font-size: 0.7rem !important;
}

/* Scrollbar */
::-webkit-scrollbar {
    width: 6px;
}

::-webkit-scrollbar-track {
    background: rgba(0, 0, 0, 0.3);
    border-radius: 10px;
}

::-webkit-scrollbar-thumb {
    background: #dc2626;
    border-radius: 10px;
}

/* Header styling */
.main-header {
    text-align: center;
    padding: 1rem;
    background: rgba(255, 255, 255, 0.05);
    border-radius: 20px;
    margin-bottom: 1.5rem;
}

.main-header h1 {
    color: #ffffff !important;
    margin-bottom: 0.3rem;
}

.main-header p {
    color: #cccccc !important;
}
            


</style>
""", unsafe_allow_html=True)

# ---------------------------
# API & DATA (CACHED)
# ---------------------------
@st.cache_data(ttl=86400)
def get_anime_image(anime_name):
    try:
        url = f"https://api.jikan.moe/v4/anime?q={anime_name}&limit=1"
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            if data['data']:
                return data['data'][0]['images']['jpg']['large_image_url']
    except:
        pass
    return None

@st.cache_data(ttl=3600)
def load_data():
    return pd.read_csv(DATA_PATH)

@st.cache_data(ttl=3600)
def get_anime_list():
    df = load_data()
    return sorted(df['Name of the anime'].dropna().unique())

@st.cache_data(ttl=3600)
def get_anime_info(anime_name):
    df = load_data()
    anime_data = df[df['Name of the anime'] == anime_name].iloc[0]
    return {
        'name': anime_data['Name of the anime'],
        'rating': anime_data['Rating'],
        'genre': anime_data['Genre'],
        'studio': anime_data['Study'],
        'type': anime_data['Type'],
        'demographics': anime_data.get('Demographics', 'N/A'),
        'age': anime_data.get('Age', 'N/A')
    }

# ---------------------------
# DISPLAY FUNCTIONS
# ---------------------------
def display_cards(recommendations):
    if not recommendations:
        st.warning("No recommendations found")
        return
    
    cols = st.columns(3)
    for idx, rec in enumerate(recommendations):
        with cols[idx % 3]:
            img_url = get_anime_image(rec['name'])
            score_percent = int(rec['score'] * 100)
            
            # Fixed aspect ratio image container
            if img_url:
                image_html = f'<div class="image-container"><img src="{img_url}"></div>'
            else:
                image_html = '<div class="image-container" style="display: flex; align-items: center; justify-content: center;"><span style="color: white;">🎬</span></div>'
            
            st.markdown(f"""
            <div class="anime-card">
                {image_html}
                <h4>#{idx+1} {rec['name'][:30]}{'...' if len(rec['name']) > 30 else ''}</h4>
                <div>
                    <span class="rating-badge">⭐ {rec['rating']:.2f}</span>
                    <span class="type-badge">{rec['type']}</span>
                </div>
                <p>🎬 {rec['studio'][:22]}</p>
                <div class="score-bar-container">
                    <div class="score-bar" style="width: {rec['score']*100}%;"></div>
                </div>
                <p class="match-score">Match Score: {score_percent}%</p>
            </div>
            """, unsafe_allow_html=True)

# ---------------------------
# SIDEBAR - NORMAL TEXT (NO HIGHLIGHTING BOXES, NO THEME OPTIONS)
# ---------------------------
with st.sidebar:
    if os.path.exists(LOGO_PATH):
        st.image(LOGO_PATH, use_container_width=True)
    else:
        st.markdown("<h2 style='color: #dc2626; text-align: center;'>AniMatch</h2>", unsafe_allow_html=True)
    
    st.markdown("---")
    st.markdown("<h3>About</h3>", unsafe_allow_html=True)
    st.markdown("""
    - Hybrid Filtering System
    - ML Similarity (50%)
    - Genre Match (30%)
    - Studio Match (20%)
    - Rating Boost
    """)
    
    st.markdown("---")
    st.markdown("<h3>Statistics</h3>", unsafe_allow_html=True)
    df_stats = load_data()
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Total Anime", len(df_stats))
        st.metric("Avg Rating", f"{df_stats['Rating'].mean():.2f}")
    with col2:
        st.metric("Top Rating", f"{df_stats['Rating'].max():.2f}")
        st.metric("Studios", df_stats['Study'].nunique())
    
    st.markdown("---")
    st.markdown("<h3>Recommendation Modes</h3>", unsafe_allow_html=True)
    st.markdown("- **Combined:** Balanced recommendations with match scores")
    st.markdown("- **High Rated:** Only anime with rating ≥ 7.5")

# ---------------------------
# MAIN UI
# ---------------------------
st.markdown('<div class="main-header">', unsafe_allow_html=True)
st.markdown('<h1>AniMatch - Match It Watch It</h1>', unsafe_allow_html=True)
st.markdown('<p>Discover your next favorite anime with AI-powered recommendations</p>', unsafe_allow_html=True)
st.markdown('</div>', unsafe_allow_html=True)

col1, col2, col3 = st.columns([2, 2, 1])

with col1:
    anime_list = get_anime_list()
    anime_name = st.selectbox("Select Anime", anime_list, help="Choose your favorite anime")

with col2:
    mode = st.selectbox("Recommendation Type", ["Combined", "High Rated"])

with col3:
    num = st.slider("Number of Recommendations", 3, 15, 9)

# Show selected anime info with poster
if anime_name:
    info = get_anime_info(anime_name)
    poster = get_anime_image(anime_name)
    
    if poster:
        st.markdown(f"""
        <div class="target-card" style="display: flex; gap: 1rem; align-items: center;">
            <div style="flex: 0 0 80px;">
                <img src="{poster}" style="width: 80px; height: 110px; object-fit: cover; border-radius: 8px;">
            </div>
            <div style="flex: 1;">
                <b>📖 {info['name']}</b><br>
                ⭐ {info['rating']} | 🎬 {info['studio']} | 📺 {info['type']}<br>
                🏷️ {info['genre'][:60]}{'...' if len(info['genre']) > 60 else ''}<br>
                👥 {info['demographics']} | 🔞 {info['age']}
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="target-card">
            <b>📖 {info['name']}</b><br>
            ⭐ {info['rating']} | 🎬 {info['studio']} | 📺 {info['type']}<br>
            🏷️ {info['genre']}<br>
            👥 {info['demographics']} | 🔞 {info['age']}
        </div>
        """, unsafe_allow_html=True)

# Recommendation button
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    recommend_button = st.button("Get Recommendations", use_container_width=True)

# Process recommendations
if recommend_button:
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    try:
        if mode == "Combined":
            status_text.text("Finding similar anime...")
            progress_bar.progress(30)
            time.sleep(0.2)
            
            recommendations, target = get_recommendations(anime_name, num)
            
            progress_bar.progress(100)
            status_text.text("Done!")
            time.sleep(0.2)
            progress_bar.empty()
            status_text.empty()
            
            if recommendations:
                st.success(f"✨ Found {len(recommendations)} recommendations!")
                display_cards(recommendations)
            else:
                st.warning("No recommendations found. Try a different anime!")
                
        elif mode == "High Rated":
            status_text.text("Finding high-rated recommendations...")
            progress_bar.progress(30)
            time.sleep(0.2)
            
            recommendations, target = get_recommendations(anime_name, num * 2)
            
            progress_bar.progress(100)
            status_text.text("Done!")
            time.sleep(0.2)
            progress_bar.empty()
            status_text.empty()
            
            if recommendations:
                filtered_recs = [r for r in recommendations if r['rating'] >= 7.5][:num]
                if filtered_recs:
                    st.success(f"✨ Found {len(filtered_recs)} high-rated recommendations!")
                    display_cards(filtered_recs)
                else:
                    st.warning("No high-rated recommendations found (≥7.5)!")
            else:
                st.warning("No recommendations found!")
                    
    except Exception as e:
        progress_bar.empty()
        status_text.empty()
        st.error(f"Error: {str(e)}")
        st.info("Please try a different anime or recommendation type")

# ---------------------------
# FOOTER
# ---------------------------
st.markdown("---")
st.markdown("""
<div class="footer">
    <p>Built with ❤️ using Streamlit | Data from MyAnimeList | Hybrid Recommendation Engine</p>
    <p>2 recommendation strategies | Live posters from Jikan API</p>
</div>
""", unsafe_allow_html=True)