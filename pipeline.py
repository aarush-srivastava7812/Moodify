import os
import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler
from sklearn.neighbors import NearestNeighbors
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
import xgboost as xgb
import pickle

AUDIO_FEATURES = [
    'valence', 'energy', 'danceability', 'tempo', 'acousticness',
    'instrumentalness', 'liveness', 'loudness', 'speechiness', 'mode', 'key'
]

MOOD_PROFILES = {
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

# Mapping mood names to integer labels for XGBoost classification
MOOD_TO_INT = {mood: idx for idx, mood in enumerate(MOOD_PROFILES.keys())}
INT_TO_MOOD = {idx: mood for mood, idx in MOOD_TO_INT.items()}


def clean_artist_string(s):
    if not isinstance(s, str):
        return "Unknown"
    s = s.strip()
    if s.startswith("[") and s.endswith("]"):
        # Parse list string manually to handle single/double quotes safely
        s = s[1:-1].strip()
        parts = [p.strip().strip("'\"").strip() for p in s.split(",")]
        return ", ".join([p for p in parts if p])
    return s


def merge_data():
    print("Step 1/4: Merging and cleaning datasets...")
    
    # 1. Load SpotifySongs.csv
    print("Loading SpotifySongs.csv...")
    df_spotify = pd.read_csv(os.path.join('data', 'SpotifySongs.csv'))
    # Standardize column mappings
    spotify_map = {
        'SongName': 'track_name',
        'ArtistName': 'artists',
        'Popularity': 'popularity',
        'Danceability': 'danceability',
        'Energy': 'energy',
        'Key': 'key',
        'Loudness': 'loudness',
        'Mode': 'mode',
        'Speechiness': 'speechiness',
        'Acousticness': 'acousticness',
        'Instrumentalness': 'instrumentalness',
        'Liveness': 'liveness',
        'Valence': 'valence',
        'Tempo': 'tempo'
    }
    df_spotify = df_spotify.rename(columns=spotify_map)
    df_spotify = df_spotify[list(spotify_map.values())].copy()
    df_spotify['album_name'] = 'Unknown'
    df_spotify['track_id'] = None
    
    # 2. Load tracks_features.csv
    print("Loading tracks_features.csv...")
    df_features = pd.read_csv(os.path.join('data', 'tracks_features.csv'))
    features_cols = ['track_id', 'track_name', 'artists', 'album_name', 'popularity'] + AUDIO_FEATURES
    df_features = df_features[features_cols].copy()
    
    # 3. Load tracks_featuresss.csv (large dataset)
    print("Loading tracks_featuresss.csv (1.2M tracks)...")
    df_large = pd.read_csv(os.path.join('data', 'tracks_featuresss.csv'))
    large_map = {
        'id': 'track_id',
        'name': 'track_name',
        'album': 'album_name',
        'artists': 'artists'
    }
    df_large = df_large.rename(columns=large_map)
    df_large['popularity'] = 0
    large_cols = ['track_id', 'track_name', 'artists', 'album_name', 'popularity'] + AUDIO_FEATURES
    df_large = df_large[large_cols].copy()
    
    # 4. Concatenate all datasets
    print("Merging dataframes...")
    df_master = pd.concat([df_spotify, df_features, df_large], ignore_index=True)
    
    # 5. Data cleaning
    print("Cleaning columns and dropping null values...")
    df_master = df_master.dropna(subset=AUDIO_FEATURES + ['track_name', 'artists'])
    
    # Drop rows where all features are zero (empty data)
    zero_mask = (df_master[AUDIO_FEATURES] == 0).all(axis=1)
    df_master = df_master[~zero_mask].copy()
    
    # Clean string fields
    df_master['track_name'] = df_master['track_name'].astype(str).str.strip()
    df_master['artists'] = df_master['artists'].apply(clean_artist_string)
    df_master['album_name'] = df_master['album_name'].astype(str).str.strip().fillna("Unknown")
    
    # 6. Deduplication
    print("Deduplicating tracks by lowercase name and artists...")
    df_master['dedup_key'] = df_master['track_name'].str.lower() + " - " + df_master['artists'].str.lower()
    df_master = df_master.drop_duplicates(subset='dedup_key', keep='first').copy()
    df_master = df_master.drop(columns=['dedup_key'])
    
    # 7. Apply songs_2000_2020_50k.csv popularity booster
    booster_path = os.path.join('data', 'songs_2000_2020_50k.csv')
    if os.path.exists(booster_path):
        print("Applying popularity booster from songs_2000_2020_50k.csv...")
        df_booster = pd.read_csv(booster_path)
        df_booster['lookup_key'] = df_booster['Title'].astype(str).str.lower().str.strip() + " - " + df_booster['Artist'].astype(str).str.lower().str.strip()
        lookup_dict = dict(zip(df_booster['lookup_key'], df_booster['Popularity']))
        
        merged_key = df_master['track_name'].str.lower().str.strip() + " - " + df_master['artists'].str.lower().str.strip()
        boosted_pop = merged_key.map(lookup_dict)
        
        # Max out popularity between existing and booster, plus add a 15-point boost for catalog relevance
        df_master['popularity'] = df_master['popularity'].fillna(0)
        boosted_pop_filled = boosted_pop.fillna(0)
        
        # Add 15-point boost if found in the popular 50k songs dataset
        is_boosted = boosted_pop.notna()
        df_master['popularity'] = np.where(
            is_boosted,
            np.minimum(100, np.maximum(df_master['popularity'], boosted_pop_filled) + 15),
            df_master['popularity']
        )
        
    # Save output
    output_path = os.path.join('data', 'merged_tracks.parquet')
    print(f"Saving merged dataset to {output_path} ({len(df_master)} rows)...")
    df_master.to_parquet(output_path, index=False)
    print("Merged data saved successfully.")


def generate_weak_labels():
    print("Step 2/4: Generating weak labels via KNN...")
    df = pd.read_parquet(os.path.join('data', 'merged_tracks.parquet'))
    
    # Normalize features for distance calculation
    scaler = MinMaxScaler()
    scaled_features = scaler.fit_transform(df[AUDIO_FEATURES].values)
    
    # We want to select the top 10,000 matches for each mood
    knn = NearestNeighbors(n_neighbors=10000, metric='cosine')
    knn.fit(scaled_features)
    
    selected_indices = set()
    label_records = []
    
    for mood, target_profile in MOOD_PROFILES.items():
        print(f"Querying closest tracks for mood: {mood}...")
        target_vals = [target_profile[f] for f in AUDIO_FEATURES]
        scaled_target = scaler.transform([target_vals])
        
        distances, indices = knn.kneighbors(scaled_target)
        
        # Get the top 10,000 indices
        mood_indices = indices[0]
        for idx in mood_indices:
            label_records.append({
                'row_index': idx,
                'mood_label': mood
            })
            
    df_labels_meta = pd.DataFrame(label_records)
    # If a track got matched to multiple moods, keep the one it was closest to (or first)
    # We can deduplicate based on row_index
    df_labels_meta = df_labels_meta.drop_duplicates(subset='row_index', keep='first')
    
    # Extract rows from master df
    df_weak = df.iloc[df_labels_meta['row_index']].copy()
    df_weak['mood_label'] = df_labels_meta['mood_label'].values
    
    output_path = os.path.join('data', 'weak_labels.parquet')
    print(f"Saving weak labeled dataset ({len(df_weak)} rows) to {output_path}...")
    df_weak.to_parquet(output_path, index=False)
    print("Weak labels saved successfully.")


def train_xgboost():
    print("Step 3/4: Training XGBoost mood classifier...")
    df_weak = pd.read_parquet(os.path.join('data', 'weak_labels.parquet'))
    
    # Prepare features and target
    X = df_weak[AUDIO_FEATURES].values
    y = df_weak['mood_label'].map(MOOD_TO_INT).values
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    print("Fitting XGBoost Classifier...")
    model = xgb.XGBClassifier(
        n_estimators=150,
        max_depth=6,
        learning_rate=0.1,
        objective='multi:softprob',
        num_class=len(MOOD_PROFILES),
        random_state=42
    )
    
    model.fit(X_train, y_train)
    
    # Evaluate
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    print(f"\nModel Test Accuracy: {accuracy:.4f}")
    
    target_names = list(MOOD_PROFILES.keys())
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=target_names))
    
    # Save model
    model_path = os.path.join('data', 'mood_classifier.pkl')
    print(f"Saving XGBoost model to {model_path}...")
    with open(model_path, 'wb') as f:
        pickle.dump(model, f)
    print("Model saved successfully.")


def global_inference():
    print("Step 4/4: Running global inference on all 1.2M tracks...")
    df = pd.read_parquet(os.path.join('data', 'merged_tracks.parquet'))
    
    # Load model
    model_path = os.path.join('data', 'mood_classifier.pkl')
    with open(model_path, 'rb') as f:
        model = pickle.load(f)
        
    print("Predicting moods...")
    X = df[AUDIO_FEATURES].values
    preds = model.predict(X)
    probs = model.predict_proba(X)
    
    # Map predictions to mood names
    predicted_moods = [INT_TO_MOOD[p] for p in preds]
    # Grab the confidence score (probability of the predicted class)
    max_probs = np.max(probs, axis=1)
    
    df['predicted_mood'] = predicted_moods
    df['mood_score'] = max_probs
    
    output_path = os.path.join('data', 'inferred_tracks.parquet')
    print(f"Saving final inferred tracks dataset ({len(df)} rows) to {output_path}...")
    df.to_parquet(output_path, index=False)
    print("Global inference and pre-computation complete!")


if __name__ == "__main__":
    import sys
    action = sys.argv[1] if len(sys.argv) > 1 else 'all'
    
    if action == 'merge' or action == 'all':
        merge_data()
    if action == 'weak' or action == 'all':
        generate_weak_labels()
    if action == 'train' or action == 'all':
        train_xgboost()
    if action == 'infer' or action == 'all':
        global_inference()
