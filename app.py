import html
import streamlit as st
import pandas as pd
import os
from recommender import (
    recommend_songs, MOOD_PROFILES, get_mood_vector,
    CSV_PATH, AUDIO_FEATURES, CONFIDENCE_THRESHOLD,
    get_mood_info
)

# ── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Moodify — Mood-Based Music Recommender",
    page_icon="🎵",
    layout="centered",
)

# ── Custom CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

/* ── Global ─────────────────────────────────────────── */
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    color: #EDEDED;
}
.stApp {
    background-color: #0A0A0A;
    background-image: 
        radial-gradient(at 0% 0%, rgba(59, 130, 246, 0.08) 0px, transparent 50%),
        radial-gradient(at 100% 0%, rgba(124, 58, 237, 0.1) 0px, transparent 50%);
    background-attachment: fixed;
}

/* ── Hide Streamlit Elements ────────────────────────── */
[data-testid="stSidebar"] {
    display: none;
}
[data-testid="stHeader"] {
    background: transparent;
}
div.block-container {
    padding-top: 4rem;
    max-width: 680px;
}

/* ── Hero Section ───────────────────────────────────── */
.hero-title {
    font-size: 3.6rem;
    font-weight: 900;
    text-align: center;
    background: linear-gradient(135deg, #3b82f6, #7c3aed, #ec4899);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 0;
    letter-spacing: -2px;
}
.hero-subtitle {
    text-align: center;
    color: #888888;
    font-size: 1.1rem;
    font-weight: 400;
    margin-top: 4px;
    margin-bottom: 2.5rem;
}

/* ── Mood Chips ─────────────────────────────────────── */
.mood-chips {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    justify-content: center;
    margin-bottom: 2.5rem;
}
.mood-chip {
    background: rgba(124, 58, 237, 0.08);
    border: 1px solid rgba(124, 58, 237, 0.2);
    color: #a78bfa;
    padding: 6px 16px;
    border-radius: 999px;
    font-size: 0.8rem;
    font-weight: 500;
    letter-spacing: 0.3px;
    transition: all 0.2s ease;
    cursor: pointer;
}
.mood-chip:hover {
    background: rgba(124, 58, 237, 0.16);
    border-color: rgba(124, 58, 237, 0.4);
}

/* ── Result List ────────────────────────────────────── */
.track-list-item {
    display: flex;
    flex-direction: column;
    padding: 14px 8px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.05);
    transition: background-color 0.2s ease;
    position: relative;
}
.track-list-item:hover {
    background-color: rgba(255, 255, 255, 0.02);
}
.track-header-row {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    width: 100%;
}
.track-meta {
    display: flex;
    align-items: center;
    gap: 12px;
}
.track-number {
    font-size: 0.9rem;
    font-weight: 500;
    color: #888888;
    min-width: 24px;
}
.track-name {
    font-size: 1.05rem;
    font-weight: 600;
    color: #EDEDED;
}
.track-artist {
    font-size: 0.95rem;
    color: #888888;
    margin-top: 2px;
    padding-left: 36px;
}
.track-album {
    font-size: 0.82rem;
    color: #555555;
    margin-top: 2px;
    padding-left: 36px;
}
.track-score-bar-bg {
    position: absolute;
    bottom: 0;
    left: 44px;
    right: 8px;
    height: 2px;
    background: transparent;
    overflow: hidden;
}
.track-score-bar {
    height: 100%;
    background: #7C3AED;
    border-radius: 1px;
}

/* ── Button Overrides ───────────────────────────────── */
div.stButton > button {
    background: #7C3AED;
    color: white;
    border: none;
    border-radius: 8px;
    padding: 0.6rem 2rem;
    font-weight: 600;
    font-size: 0.95rem;
    letter-spacing: 0.3px;
    width: 100%;
    transition: all 0.2s ease;
    min-height: 44px;
    cursor: pointer;
}
div.stButton > button:hover {
    background: #8b5cf6;
    border-color: transparent;
    box-shadow: none;
}
div.stButton > button:active {
    transform: scale(0.98);
}

/* ── Text Input Overrides ───────────────────────────── */
.stTextInput input {
    background-color: rgba(255, 255, 255, 0.03) !important;
    border: 1px solid rgba(255, 255, 255, 0.08) !important;
    color: #EDEDED !important;
    border-radius: 8px !important;
    padding: 10px 14px !important;
    font-size: 1rem !important;
    min-height: 44px !important;
}
.stTextInput input:focus {
    border-color: #7C3AED !important;
    box-shadow: 0 0 0 2px rgba(124, 58, 237, 0.2) !important;
}

/* ── Slider Overrides ───────────────────────────────── */
.stSlider [data-testid="stSliderTick"] {
    color: #888888 !important;
}

/* ── Alerts ─────────────────────────────────────────── */
.custom-alert {
    display: flex;
    align-items: center;
    padding: 12px 16px;
    border-radius: 8px;
    margin-bottom: 16px;
    font-size: 0.9rem;
    font-weight: 500;
}
.custom-alert-info {
    background: rgba(59, 130, 246, 0.05);
    border: 1px solid rgba(59, 130, 246, 0.2);
    color: #93c5fd;
}
.custom-alert-warning {
    background: rgba(245, 158, 11, 0.05);
    border: 1px solid rgba(245, 158, 11, 0.2);
    color: #fde047;
}
.custom-alert-error {
    background: rgba(239, 68, 68, 0.05);
    border: 1px solid rgba(239, 68, 68, 0.2);
    color: #fca5a5;
}

/* ── Footer ─────────────────────────────────────────── */
.footer {
    text-align: center;
    color: #444444;
    font-size: 0.75rem;
    margin-top: 4rem;
    padding-bottom: 1.5rem;
}
/* ── Animations ─────────────────────────────────────────── */
@keyframes typing {
  from { width: 0 }
  to { width: 100% }
}
@keyframes blink-caret {
  from, to { border-color: transparent }
  50% { border-color: #7C3AED; }
}
.typewriter h3 {
  display: inline-block;
  overflow: hidden;
  border-right: 0.15em solid #7C3AED;
  white-space: nowrap;
  margin: 0;
  letter-spacing: 0.05em;
  animation: 
    typing 1.5s steps(40, end),
    blink-caret 0.75s step-end infinite;
}
</style>
""", unsafe_allow_html=True)


# ── Custom Alerts (No emojis) ────────────────────────────────────────────────
def render_error(message: str):
    st.markdown(f"""
    <div class="custom-alert custom-alert-error">
        <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="lucide lucide-alert-circle" style="margin-right:8px;"><circle cx="12" cy="12" r="10"/><line x1="12" x2="12" y1="8" y2="12"/><line x1="12" x2="12.01" y1="16" y2="16"/></svg>
        {message}
    </div>
    """, unsafe_allow_html=True)

def render_warning(message: str):
    st.markdown(f"""
    <div class="custom-alert custom-alert-warning">
        <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="lucide lucide-alert-triangle" style="margin-right:8px;"><path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"/><line x1="12" x2="12" y1="9" y2="13"/><line x1="12" x2="12.01" y1="17" y2="17"/></svg>
        {message}
    </div>
    """, unsafe_allow_html=True)

def render_info(message: str):
    st.markdown(f"""
    <div class="custom-alert custom-alert-info">
        <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="lucide lucide-info" style="margin-right:8px;"><circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/></svg>
        {message}
    </div>
    """, unsafe_allow_html=True)


# ── Data Loading (cached) ───────────────────────────────────────────────────
@st.cache_data
def load_data(filepath: str):
    """Load the Spotify tracks dataset."""
    if not os.path.exists(filepath):
        st.error(
            f"Data file not found at `{filepath}`. "
            "Please run the ML pipeline script to generate it."
        )
        st.stop()
    if filepath.endswith('.parquet'):
        return pd.read_parquet(filepath)
    return pd.read_csv(filepath)


# ── Helper: Render a result list item ─────────────────────────────────────────
def render_track_item(rank: int, track_name: str, artist: str, album: str, score: float):
    pct = max(0, min(100, score * 100))
    # Escape user data to prevent broken HTML from special characters in track metadata
    safe_name = html.escape(str(track_name))
    safe_artist = html.escape(str(artist))
    safe_album = html.escape(str(album))
    st.markdown(f"""
    <div class="track-list-item">
        <div class="track-header-row">
            <div class="track-meta">
                <span class="track-number">{rank}</span>
                <span class="track-name">{safe_name}</span>
            </div>
            <span style="font-size:0.85rem; color:#7C3AED; font-weight:600;">{pct:.0f}% Match</span>
        </div>
        <div class="track-artist">{safe_artist}</div>
        <div class="track-album">{safe_album}</div>
        <div class="track-score-bar-bg">
            <div class="track-score-bar" style="width: {pct:.0f}%"></div>
        </div>
    </div>
    """, unsafe_allow_html=True)


# ── UI ───────────────────────────────────────────────────────────────────────
# Initialize session state for interactive vibes and search triggers
if "mood_query" not in st.session_state:
    st.session_state.mood_query = ""
if "trigger_search" not in st.session_state:
    st.session_state.trigger_search = False

# ── UI ───────────────────────────────────────────────────────────────────────
st.markdown('<h1 class="hero-title"><svg xmlns="http://www.w3.org/2000/svg" width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" class="lucide lucide-music" style="display:inline-block; vertical-align:middle; margin-right:12px; color:#7C3AED;"><path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="16" r="3"/></svg>Moodify</h1>', unsafe_allow_html=True)
st.markdown('<p class="hero-subtitle">Tell me how you feel. I\'ll find your music.</p>', unsafe_allow_html=True)

# Mood chips — interactive preset selectors in a clean 4x2 responsive grid
mood_list = list(MOOD_PROFILES.keys())
st.markdown('<p style="text-align:center; color:#888888; font-size:0.9rem; margin-bottom:8px; font-weight:500;">Or select a vibe:</p>', unsafe_allow_html=True)

row1 = st.columns(4)
row2 = st.columns(4)
for idx, m in enumerate(mood_list):
    col = row1[idx] if idx < 4 else row2[idx - 4]
    if col.button(m.capitalize(), key=f"chip_{m}"):
        st.session_state.mood_query = f"I am feeling {m}"
        st.session_state.trigger_search = True
        st.rerun()

# Spacing
st.markdown('<div style="margin-bottom:1.5rem;"></div>', unsafe_allow_html=True)

# Input controls
mood_input = st.text_input(
    "How are you feeling right now?",
    value=st.session_state.mood_query,
    placeholder="e.g. I'm feeling happy and energetic today!",
    label_visibility="visible",
)

top_n = st.slider("Number of recommendations", min_value=5, max_value=20, value=10)

col1, col2 = st.columns(2)
with col1:
    popularity_filter = st.selectbox(
        "Popularity Filter",
        options=["Any", "Hidden Gems (Low pop)", "Hits Only (High pop)"],
        index=0
    )
with col2:
    st.markdown("<div style='margin-top:2.2rem;'></div>", unsafe_allow_html=True)
    surprise_me = st.toggle("Surprise Me (Inject randomness)", key="surprise_me")

with st.expander("Fine-tune your vibe"):
    use_overrides = st.checkbox("Enable manual fine-tuning")
    energy_slider = st.slider("Energy", 0.0, 1.0, 0.5, key="energy_slider", disabled=not use_overrides)
    valence_slider = st.slider("Positivity (Valence)", 0.0, 1.0, 0.5, key="valence_slider", disabled=not use_overrides)
    danceability_slider = st.slider("Danceability", 0.0, 1.0, 0.5, key="danceability_slider", disabled=not use_overrides)

find_clicked = st.button("Find My Music")

# Helper to render the Spotify Embed player for rich UX
def render_spotify_player(track_id: str):
    iframe_html = f"""
    <iframe src="https://open.spotify.com/embed/track/{track_id}?utm_source=generator&theme=0" 
        width="100%" 
        height="80" 
        frameborder="0" 
        allowtransparency="true" 
        allow="encrypted-media; clipboard-write; picture-in-picture" 
        style="border-radius: 8px; margin-bottom: 8px; border: none;">
    </iframe>
    """
    st.markdown(iframe_html, unsafe_allow_html=True)

# ── Results ──────────────────────────────────────────────────────────────────
if find_clicked or st.session_state.trigger_search:
    st.session_state.trigger_search = False  # Reset trigger flag
    
    if not mood_input or not mood_input.strip():
        render_error("Please describe your mood first!")
    else:
        # Pass file path explicitly to trigger load cache invalidation on rebuilds
        df = load_data(CSV_PATH)

        with st.spinner("Matching your vibe..."):
            feature_overrides = None
            if use_overrides:
                feature_overrides = {
                    "energy": energy_slider,
                    "valence": valence_slider,
                    "danceability": danceability_slider
                }
            
            pop_range = None
            if popularity_filter == "Hidden Gems (Low pop)":
                pop_range = (0, 30)
            elif popularity_filter == "Hits Only (High pop)":
                pop_range = (70, 100)

            results = recommend_songs(
                mood_input, df, top_n=top_n, 
                feature_overrides=feature_overrides,
                surprise_me=surprise_me,
                popularity_range=pop_range
            )

        if results.empty:
            render_info(
                "Couldn't match your mood. Try words like "
                "**happy, sad, calm, angry, romantic, energetic, melancholic,** or **focused**."
            )
        else:
            # Low-confidence warning
            if 'confidence' in results.columns and (results['confidence'] == 'low').any():
                render_warning(
                    "**Low confidence match** — your mood description might be too vague. "
                    "Try being more specific for better results."
                )

            st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

            # Mood info badge
            mood_info = get_mood_info(mood_input)
            if mood_info:
                st.markdown(f"""
                <div style="display:inline-block; background:rgba(124, 58, 237, 0.15); border:1px solid rgba(124, 58, 237, 0.3); padding:6px 12px; border-radius:12px; margin-bottom:1rem;" class="mood-badge">
                    <span style="font-size:1.1rem; margin-right:6px;">{mood_info['emoji']}</span>
                    <span style="color:#EDEDED; font-weight:600; text-transform:capitalize;">Detected: {mood_info['mood']}</span>
                    <span style="color:#888; font-size:0.85rem; margin-left:8px;">{mood_info['confidence']*100:.0f}% confidence</span>
                </div>
                """, unsafe_allow_html=True)

            st.markdown(
                f"<div class='typewriter'><h3>Top {len(results)} tracks for \"{mood_input}\"</h3></div>",
                unsafe_allow_html=True
            )

            for idx, row in enumerate(results.itertuples(), start=1):
                track_id = getattr(row, "track_id", None)
                if pd.notna(track_id) and str(track_id).strip() != "" and str(track_id).lower() != "none":
                    render_spotify_player(track_id)
                else:
                    render_track_item(
                        rank=idx,
                        track_name=row.track_name,
                        artist=row.artists,
                        album=row.album_name,
                        score=row.similarity_score,
                    )

            with st.expander("Why these songs?"):
                target_profile = get_mood_vector(mood_input)
                if target_profile:
                    # Show only the 0-1 range features (exclude tempo for chart clarity)
                    chart_data = pd.DataFrame({
                        "Value": [
                            target_profile['valence'],
                            target_profile['energy'],
                            target_profile['danceability'],
                            target_profile.get('acousticness', 0.0),
                            target_profile.get('instrumentalness', 0.0),
                            target_profile.get('speechiness', 0.0),
                            target_profile.get('liveness', 0.0),
                        ]
                    }, index=['Valence', 'Energy', 'Danceability', 'Acousticness', 'Instrumentalness', 'Speechiness', 'Liveness'])
                    st.bar_chart(chart_data, horizontal=True)

# ── Footer ───────────────────────────────────────────────────────────────────
st.markdown(
    '<div class="footer">Moodify · Powered by cosine similarity on Spotify audio features · No API calls — 100% local data</div>',
    unsafe_allow_html=True,
)
