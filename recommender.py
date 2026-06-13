import os
import random
import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler
import faiss
from typing import Dict, Optional

# ── Constants ────────────────────────────────────────────────────────────────
AUDIO_FEATURES = [
    'valence', 'energy', 'danceability', 'tempo', 'acousticness',
    'instrumentalness', 'liveness', 'loudness', 'speechiness', 'mode', 'key'
]
METADATA_COLUMNS = ['track_id', 'track_name', 'artists', 'album_name', 'popularity', 'predicted_mood', 'mood_score']
OUTPUT_COLUMNS = ['track_id', 'track_name', 'artists', 'album_name', 'similarity_score', 'confidence']
CONFIDENCE_THRESHOLD = 0.75
CSV_PATH = os.path.join('data', 'inferred_tracks.parquet')

# Mood profiles mapping mood names to target audio features based on musical intuition:
MOOD_PROFILES: Dict[str, Dict[str, float]] = {
    "happy": {
        "valence": 0.85, "energy": 0.80, "danceability": 0.75, "tempo": 125.0,
        "acousticness": 0.20, "instrumentalness": 0.05, "liveness": 0.15,
        "loudness": -5.0, "speechiness": 0.05, "mode": 1.0, "key": 5.0
    },
    "sad": {
        "valence": 0.15, "energy": 0.20, "danceability": 0.30, "tempo": 75.0,
        "acousticness": 0.80, "instrumentalness": 0.20, "liveness": 0.10,
        "loudness": -15.0, "speechiness": 0.04, "mode": 0.0, "key": 4.0
    },
    "angry": {
        "valence": 0.10, "energy": 0.90, "danceability": 0.50, "tempo": 140.0,
        "acousticness": 0.05, "instrumentalness": 0.10, "liveness": 0.25,
        "loudness": -3.0, "speechiness": 0.15, "mode": 0.0, "key": 9.0
    },
    "calm": {
        "valence": 0.65, "energy": 0.15, "danceability": 0.40, "tempo": 70.0,
        "acousticness": 0.90, "instrumentalness": 0.60, "liveness": 0.10,
        "loudness": -18.0, "speechiness": 0.03, "mode": 1.0, "key": 0.0
    },
    "romantic": {
        "valence": 0.70, "energy": 0.40, "danceability": 0.55, "tempo": 85.0,
        "acousticness": 0.60, "instrumentalness": 0.10, "liveness": 0.15,
        "loudness": -10.0, "speechiness": 0.04, "mode": 1.0, "key": 7.0
    },
    "energetic": {
        "valence": 0.75, "energy": 0.95, "danceability": 0.85, "tempo": 130.0,
        "acousticness": 0.05, "instrumentalness": 0.05, "liveness": 0.30,
        "loudness": -4.0, "speechiness": 0.10, "mode": 1.0, "key": 1.0
    },
    "melancholic": {
        "valence": 0.25, "energy": 0.30, "danceability": 0.40, "tempo": 80.0,
        "acousticness": 0.75, "instrumentalness": 0.30, "liveness": 0.10,
        "loudness": -12.0, "speechiness": 0.04, "mode": 0.0, "key": 2.0
    },
    "focused": {
        "valence": 0.50, "energy": 0.45, "danceability": 0.45, "tempo": 100.0,
        "acousticness": 0.50, "instrumentalness": 0.85, "liveness": 0.10,
        "loudness": -14.0, "speechiness": 0.02, "mode": 0.0, "key": 6.0
    }
}

# Lazy-loaded NLP classifier
_emotion_classifier = None

MOOD_EMOJIS = {
    "happy": "🎉", "sad": "😢", "angry": "🔥", "calm": "🧘",
    "romantic": "💕", "energetic": "⚡", "melancholic": "🌧️", "focused": "🎯"
}

def get_mood_info(mood_text: str) -> Optional[Dict[str, any]]:
    """Classify mood and return label, confidence, and emoji."""
    global _emotion_classifier
    if not isinstance(mood_text, str) or not mood_text.strip():
        return None

    if _emotion_classifier is None:
        try:
            from transformers import pipeline
            _emotion_classifier = pipeline("text-classification",
                model="j-hartmann/emotion-english-distilroberta-base", top_k=1)
        except ImportError as e:
            raise ImportError(f"Please install transformers and torch. (Original: {e})") from e

    results = _emotion_classifier(mood_text)
    if not results or not results[0]:
        return None

    detected_emotion = results[0][0]['label']
    confidence = results[0][0]['score']

    emotion_mapping = {
        'joy': 'happy', 'sadness': 'sad', 'anger': 'angry',
        'neutral': 'calm', 'fear': 'focused',
        'surprise': 'energetic', 'disgust': 'angry'
    }

    matched = emotion_mapping.get(detected_emotion, 'calm')
    return {
        'mood': matched,
        'confidence': confidence,
        'emoji': MOOD_EMOJIS.get(matched, '🎵'),
        'raw_emotion': detected_emotion
    }

def get_mood_vector(mood_text: str) -> Optional[Dict[str, float]]:
    """
    Uses a HuggingFace NLP emotion classifier to understand the text.
    Maps the detected emotion to our detailed audio feature profiles.
    Returns the matching feature dictionary. Returns None if no match is found.
    """
    global _emotion_classifier
    
    if not isinstance(mood_text, str) or not mood_text.strip():
        return None

    # Lazy load the pipeline so it doesn't block app startup
    if _emotion_classifier is None:
        try:
            from transformers import pipeline
            _emotion_classifier = pipeline("text-classification", model="j-hartmann/emotion-english-distilroberta-base", top_k=1)
        except ImportError as e:
            raise ImportError(f"Please install transformers and torch to use the NLP emotion classifier. (Original error: {e})") from e

    # Classify emotion
    results = _emotion_classifier(mood_text)
    if not results or not results[0]:
        return None
        
    detected_emotion = results[0][0]['label']  # e.g., 'joy', 'sadness'
    
    # Map ML emotion to our curated feature profiles
    emotion_mapping = {
        'joy': 'happy',
        'sadness': 'sad',
        'anger': 'angry',
        'neutral': 'calm',
        'fear': 'focused',
        'surprise': 'energetic',
        'disgust': 'angry'
    }
    
    matched_profile_key = emotion_mapping.get(detected_emotion, 'calm')
    return MOOD_PROFILES[matched_profile_key]

def _mmr_select(query_vec, candidate_vecs, candidate_indices, similarities, top_n, lambda_param=0.7):
    """Maximal Marginal Relevance selection for diversity."""
    selected = []
    selected_vecs = []
    remaining = list(range(len(candidate_indices)))

    for _ in range(min(top_n, len(remaining))):
        best_score = -float('inf')
        best_idx = -1

        for i in remaining:
            relevance = similarities[i]
            if selected_vecs:
                # Max similarity to already-selected items
                redundancy = max(
                    float(np.dot(candidate_vecs[i], sv))
                    for sv in selected_vecs
                )
            else:
                redundancy = 0.0

            mmr_score = lambda_param * relevance - (1 - lambda_param) * redundancy
            if mmr_score > best_score:
                best_score = mmr_score
                best_idx = i

        if best_idx >= 0:
            selected.append(candidate_indices[best_idx])
            selected_vecs.append(candidate_vecs[best_idx])
            remaining.remove(best_idx)

    return selected


def recommend_songs(mood_text: str, df: pd.DataFrame, top_n: int = 10,
                    feature_overrides: Optional[Dict[str, float]] = None,
                    surprise_me: bool = False,
                    popularity_range: Optional[tuple] = None) -> pd.DataFrame:
    """
    Recommends songs using FAISS retrieval from the inferred dataset.
    """
    base_profile = get_mood_vector(mood_text)
    if base_profile is None:
        return pd.DataFrame(columns=OUTPUT_COLUMNS)

    # Find the matching mood key from the original profile before overrides
    matched_mood_key = "calm"
    for k, v in MOOD_PROFILES.items():
        if v == base_profile:
            matched_mood_key = k
            break

    target_profile = base_profile.copy()

    # Apply slider overrides to the mood profile
    if feature_overrides:
        target_profile.update(feature_overrides)

    # Surprise Me mode: perturb all features by +/- 15%
    if surprise_me:
        target_profile = {
            k: max(0, min(1, v * random.uniform(0.85, 1.15))) if k != 'tempo'
            else v * random.uniform(0.85, 1.15)
            for k, v in target_profile.items()
        }

    # Filter by predicted mood with soft thresholds
    if 'predicted_mood' in df.columns and 'mood_score' in df.columns:
        # Primary: exact mood match with high confidence
        df_filtered = df[(df['predicted_mood'] == matched_mood_key) & (df['mood_score'] >= 0.6)].copy()
        # If too few results, relax to lower confidence
        if len(df_filtered) < top_n * 10:
            df_filtered = df[(df['predicted_mood'] == matched_mood_key) & (df['mood_score'] >= 0.3)].copy()
        # Final fallback: all tracks
        if len(df_filtered) < top_n * 5:
            df_filtered = df.copy()
    elif 'predicted_mood' in df.columns:
        df_filtered = df[df['predicted_mood'] == matched_mood_key].copy()
    else:
        df_filtered = df.copy()

    if df_filtered.empty:
        df_filtered = df.copy()

    # Apply popularity pre-filter
    if popularity_range and 'popularity' in df_filtered.columns:
        pop_min, pop_max = popularity_range
        df_pop = df_filtered[
            (df_filtered['popularity'] >= pop_min) & (df_filtered['popularity'] <= pop_max)
        ].copy()
        if len(df_pop) >= top_n * 5:
            df_filtered = df_pop

    # Drop NaNs in features
    df_filtered = df_filtered.dropna(subset=AUDIO_FEATURES).copy()
    if df_filtered.empty:
        return pd.DataFrame(columns=OUTPUT_COLUMNS)

    # Fit MinMaxScaler
    scaler = MinMaxScaler()
    scaled_features = scaler.fit_transform(df_filtered[AUDIO_FEATURES].values).astype('float32')
    scaled_features = np.ascontiguousarray(scaled_features)

    target_vals = np.array([[target_profile[f] for f in AUDIO_FEATURES]], dtype='float32')
    scaled_target = scaler.transform(target_vals).astype('float32')
    scaled_target = np.ascontiguousarray(scaled_target)

    # Normalize vectors for cosine similarity (dot product on normalized space)
    faiss.normalize_L2(scaled_features)
    faiss.normalize_L2(scaled_target)

    # Build IndexFlatIP (Inner Product)
    index = faiss.IndexFlatIP(len(AUDIO_FEATURES))
    index.add(scaled_features)

    # Search (Over-retrieve 5x)
    k_search = min(top_n * 5, len(df_filtered))
    if k_search <= 0:
        return pd.DataFrame(columns=OUTPUT_COLUMNS)

    distances, indices = index.search(scaled_target, k_search)
    
    similarities = distances.flatten()
    candidate_indices = indices.flatten()
    candidate_vecs = scaled_features[candidate_indices]

    # MMR selection
    selected_indices = _mmr_select(scaled_target[0], candidate_vecs, candidate_indices, similarities, top_n)
    
    # Shuffle positions 2-N for added variety
    if len(selected_indices) > 1:
        rest = selected_indices[1:]
        random.shuffle(rest)
        selected_indices = [selected_indices[0]] + rest

    # Map selected indices back to similarities
    idx_to_sim = {candidate_indices[i]: similarities[i] for i in range(len(candidate_indices))}
    
    # Build recommendations
    top_songs = df_filtered.iloc[selected_indices].copy()
    top_songs['similarity_score'] = [idx_to_sim[idx] for idx in selected_indices]

    # Tag confidence
    if len(top_songs) > 0:
        top_score = top_songs['similarity_score'].iloc[0]
        confidence = 'low' if top_score < CONFIDENCE_THRESHOLD else 'high'
    else:
        confidence = 'low'
    
    top_songs['confidence'] = confidence

    return top_songs[OUTPUT_COLUMNS]
