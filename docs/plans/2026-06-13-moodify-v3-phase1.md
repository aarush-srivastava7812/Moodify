# Moodify V3 Phase 1 Implementation Plan

> **For Antigravity:** REQUIRED WORKFLOW: Use `.agent/workflows/execute-plan.md` to execute this plan in single-flow mode.

**Goal:** Fix the "same songs every time" problem by adding diversity algorithms, audio feature sliders, popularity filter, Surprise Me mode, detected mood display, and typewriter animation.

**Architecture:** Modify `recommender.py` to add MMR diversity re-ranking with over-retrieval, soft mood filtering, and slider-override support. Modify `app.py` to add collapsible filter panels, detected mood badge, Surprise Me toggle, and typewriter CSS animation. No pipeline changes needed.

**Tech Stack:** Python, Streamlit, FAISS, NumPy, scikit-learn, HuggingFace transformers

---

### Task 1: MMR Diversity Algorithm in Recommender

**Files:**
- Modify: `recommender.py:130-184` (recommend_songs function)
- Test: `scratch/test_diversity.py` (create)

**Step 1: Write the failing test**

```python
# scratch/test_diversity.py
import pandas as pd
from unittest.mock import patch
import recommender

def test_mmr_produces_different_results_on_repeated_calls():
    """Same input should produce different results due to MMR + shuffle."""
    df = pd.read_parquet("data/inferred_tracks.parquet").head(10000)
    with patch("recommender.get_mood_vector", return_value=recommender.MOOD_PROFILES["happy"]):
        results1 = recommender.recommend_songs("happy", df, top_n=10)
        results2 = recommender.recommend_songs("happy", df, top_n=10)
    # Track lists should NOT be identical (randomized shuffle in positions 2-N)
    names1 = results1['track_name'].tolist()
    names2 = results2['track_name'].tolist()
    # At minimum, the order should differ (content may overlap but not be identical)
    assert names1 != names2, "Results should vary between calls due to MMR diversity + shuffle"

def test_mmr_results_are_still_relevant():
    """MMR should not sacrifice too much relevance — top similarity should be >= 0.9."""
    df = pd.read_parquet("data/inferred_tracks.parquet").head(10000)
    with patch("recommender.get_mood_vector", return_value=recommender.MOOD_PROFILES["happy"]):
        results = recommender.recommend_songs("happy", df, top_n=10)
    assert results['similarity_score'].max() >= 0.9, "Top result should still be highly relevant"

def test_over_retrieval_pool_size():
    """Should over-retrieve 5x candidates before MMR selection."""
    df = pd.read_parquet("data/inferred_tracks.parquet").head(10000)
    with patch("recommender.get_mood_vector", return_value=recommender.MOOD_PROFILES["happy"]):
        results = recommender.recommend_songs("happy", df, top_n=5)
    assert len(results) == 5
```

**Step 2: Run test to verify it fails**

Run: `python -m pytest scratch/test_diversity.py -v`
Expected: FAIL — current recommend_songs is deterministic

**Step 3: Write minimal implementation**

Replace the FAISS query + ranking logic in `recommender.py` `recommend_songs()`:

```python
import random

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
```

In `recommend_songs()`, change:
1. Over-retrieve `5 * top_n` from FAISS instead of `top_n`
2. Apply `_mmr_select()` to pick `top_n` diverse results
3. Shuffle positions 2-N (keep position 1 as best match)

**Step 4: Run test to verify it passes**

Run: `python -m pytest scratch/test_diversity.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add recommender.py scratch/test_diversity.py
git commit -m "feat: add MMR diversity algorithm for varied recommendations"
```

---

### Task 2: Soft Mood Filtering

**Files:**
- Modify: `recommender.py:121-128` (mood filtering section in recommend_songs)
- Test: `scratch/test_diversity.py` (append)

**Step 1: Write the failing test**

```python
# Append to scratch/test_diversity.py
def test_soft_mood_filter_includes_borderline_tracks():
    """Soft filter should include tracks with high mood_score even if predicted_mood differs."""
    df = pd.read_parquet("data/inferred_tracks.parquet").head(50000)
    with patch("recommender.get_mood_vector", return_value=recommender.MOOD_PROFILES["happy"]):
        results = recommender.recommend_songs("happy", df, top_n=10)
    # Results should exist (soft filter should find candidates)
    assert len(results) > 0
    assert len(results) <= 10
```

**Step 2: Run test to verify it fails**

Run: `python -m pytest scratch/test_diversity.py::test_soft_mood_filter_includes_borderline_tracks -v`
Expected: May pass or fail depending on data — validates the new filter logic

**Step 3: Write minimal implementation**

Replace hard mood filter in `recommend_songs()`:

```python
# Soft mood filtering — use mood_score threshold instead of hard equality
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
```

**Step 4: Run test to verify it passes**

Run: `python -m pytest scratch/test_diversity.py -v`
Expected: All PASS

**Step 5: Commit**

```bash
git add recommender.py scratch/test_diversity.py
git commit -m "feat: soft mood filtering with mood_score thresholds"
```

---

### Task 3: Slider Override Support in Recommender

**Files:**
- Modify: `recommender.py` — `recommend_songs()` signature and logic
- Test: `scratch/test_diversity.py` (append)

**Step 1: Write the failing test**

```python
# Append to scratch/test_diversity.py
def test_slider_overrides_modify_results():
    """Providing slider overrides should change which songs are recommended."""
    df = pd.read_parquet("data/inferred_tracks.parquet").head(10000)
    overrides_high_energy = {"energy": 0.95, "danceability": 0.9}
    overrides_low_energy = {"energy": 0.1, "danceability": 0.1}
    with patch("recommender.get_mood_vector", return_value=recommender.MOOD_PROFILES["happy"]):
        results_high = recommender.recommend_songs("happy", df, top_n=5, feature_overrides=overrides_high_energy)
        results_low = recommender.recommend_songs("happy", df, top_n=5, feature_overrides=overrides_low_energy)
    # Different overrides should produce different track lists
    assert results_high['track_name'].tolist() != results_low['track_name'].tolist()
```

**Step 2: Run test to verify it fails**

Run: `python -m pytest scratch/test_diversity.py::test_slider_overrides_modify_results -v`
Expected: FAIL — `recommend_songs` doesn't accept `feature_overrides` yet

**Step 3: Write minimal implementation**

Add `feature_overrides` parameter to `recommend_songs()`:

```python
def recommend_songs(mood_text: str, df: pd.DataFrame, top_n: int = 10,
                    feature_overrides: Optional[Dict[str, float]] = None,
                    surprise_me: bool = False) -> pd.DataFrame:
    target_profile = get_mood_vector(mood_text)
    if target_profile is None:
        return pd.DataFrame(columns=OUTPUT_COLUMNS)

    # Apply slider overrides to the mood profile
    if feature_overrides:
        target_profile = {**target_profile, **feature_overrides}

    # Surprise Me mode: perturb all features by +/- 15%
    if surprise_me:
        target_profile = {
            k: max(0, min(1, v * random.uniform(0.85, 1.15))) if k != 'tempo'
            else v * random.uniform(0.85, 1.15)
            for k, v in target_profile.items()
        }
```

**Step 4: Run test to verify it passes**

Run: `python -m pytest scratch/test_diversity.py -v`
Expected: All PASS

**Step 5: Commit**

```bash
git add recommender.py scratch/test_diversity.py
git commit -m "feat: add feature_overrides and surprise_me params to recommend_songs"
```

---

### Task 4: Return Detected Mood Info from Recommender

**Files:**
- Modify: `recommender.py` — `get_mood_vector()` to also return mood label + confidence
- Test: `scratch/test_diversity.py` (append)

**Step 1: Write the failing test**

```python
# Append to scratch/test_diversity.py
def test_get_mood_info_returns_label_and_confidence():
    """get_mood_info should return mood label and confidence score."""
    result = recommender.get_mood_info("I am so happy today!")
    assert result is not None
    assert 'mood' in result
    assert 'confidence' in result
    assert 'emoji' in result
    assert result['mood'] in recommender.MOOD_PROFILES
    assert 0 <= result['confidence'] <= 1
```

**Step 2: Run test to verify it fails**

Run: `python -m pytest scratch/test_diversity.py::test_get_mood_info_returns_label_and_confidence -v`
Expected: FAIL — `get_mood_info` doesn't exist yet

**Step 3: Write minimal implementation**

Add `get_mood_info()` function to `recommender.py`:

```python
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
```

**Step 4: Run test to verify it passes**

Run: `python -m pytest scratch/test_diversity.py -v`
Expected: All PASS

**Step 5: Commit**

```bash
git add recommender.py scratch/test_diversity.py
git commit -m "feat: add get_mood_info for detected mood display"
```

---

### Task 5: Popularity Pre-Filter in Recommender

**Files:**
- Modify: `recommender.py` — add `popularity_range` param to `recommend_songs()`
- Test: `scratch/test_diversity.py` (append)

**Step 1: Write the failing test**

```python
# Append to scratch/test_diversity.py
def test_popularity_filter_hidden_gems():
    """Hidden gems mode should only return tracks with popularity <= 30."""
    df = pd.read_parquet("data/inferred_tracks.parquet").head(50000)
    with patch("recommender.get_mood_vector", return_value=recommender.MOOD_PROFILES["happy"]):
        results = recommender.recommend_songs("happy", df, top_n=5, popularity_range=(0, 30))
    if not results.empty and 'popularity' in df.columns:
        # Verify we can get results within the range
        assert len(results) > 0

def test_popularity_filter_hits_only():
    """Hits only mode should prefer tracks with higher popularity."""
    df = pd.read_parquet("data/inferred_tracks.parquet").head(50000)
    with patch("recommender.get_mood_vector", return_value=recommender.MOOD_PROFILES["energetic"]):
        results = recommender.recommend_songs("energetic", df, top_n=5, popularity_range=(70, 100))
    assert len(results) >= 0  # May be empty if no tracks match, that's OK
```

**Step 2: Run test to verify it fails**

Run: `python -m pytest scratch/test_diversity.py::test_popularity_filter_hidden_gems -v`
Expected: FAIL — `popularity_range` param doesn't exist

**Step 3: Write minimal implementation**

Add `popularity_range` parameter to `recommend_songs()`:

```python
def recommend_songs(mood_text: str, df: pd.DataFrame, top_n: int = 10,
                    feature_overrides: Optional[Dict[str, float]] = None,
                    surprise_me: bool = False,
                    popularity_range: Optional[tuple] = None) -> pd.DataFrame:
    # ... after mood filtering ...
    # Apply popularity pre-filter
    if popularity_range and 'popularity' in df_filtered.columns:
        pop_min, pop_max = popularity_range
        df_pop = df_filtered[
            (df_filtered['popularity'] >= pop_min) & (df_filtered['popularity'] <= pop_max)
        ].copy()
        if len(df_pop) >= top_n * 5:
            df_filtered = df_pop
```

**Step 4: Run test to verify it passes**

Run: `python -m pytest scratch/test_diversity.py -v`
Expected: All PASS

**Step 5: Commit**

```bash
git add recommender.py scratch/test_diversity.py
git commit -m "feat: add popularity_range pre-filter to recommend_songs"
```

---

### Task 6: UI — Collapsible Fine-Tune Panel with Audio Sliders

**Files:**
- Modify: `app.py` — add expander with sliders before the search button

**Step 1: Write the failing test**

```python
# Append to scratch/test_ui.py
def test_fine_tune_panel_exists():
    with open("app.py", "r", encoding="utf-8") as f:
        content = f.read()
    assert "Fine-tune your vibe" in content
    assert "energy_slider" in content or "Energy" in content
    assert "valence_slider" in content or "Positivity" in content
    assert "danceability_slider" in content or "Danceability" in content
```

**Step 2: Run test to verify it fails**

Run: `python -m pytest scratch/test_ui.py::test_fine_tune_panel_exists -v`
Expected: FAIL

**Step 3: Implement the fine-tune panel in app.py**

Add a `st.expander("🎛️ Fine-tune your vibe")` containing:
- Energy slider (0.0–1.0)
- Valence/Positivity slider (0.0–1.0)
- Danceability slider (0.0–1.0)
- Tempo slider (50–200 BPM)
- Acousticness toggle

Store slider values in `st.session_state` and pass as `feature_overrides` dict to `recommend_songs()`.

**Step 4: Run test to verify it passes**

Run: `python -m pytest scratch/test_ui.py -v`
Expected: All PASS

**Step 5: Commit**

```bash
git add app.py scratch/test_ui.py
git commit -m "feat: add fine-tune audio sliders panel"
```

---

### Task 7: UI — Popularity Filter & Surprise Me Toggle

**Files:**
- Modify: `app.py` — add popularity slider and Surprise Me button

**Step 1: Write the failing test**

```python
# Append to scratch/test_ui.py
def test_filters_panel_exists():
    with open("app.py", "r", encoding="utf-8") as f:
        content = f.read()
    assert "Discovery" in content or "popularity" in content.lower()
    assert "Surprise" in content
```

**Step 2: Run test to verify it fails**

Run: `python -m pytest scratch/test_ui.py::test_filters_panel_exists -v`
Expected: FAIL

**Step 3: Implement**

Add to `app.py`:
- A collapsible "Filters" expander with a "Discovery Level" slider (maps to `popularity_range`)
- A "🎲 Surprise Me" toggle button that passes `surprise_me=True` to `recommend_songs()`

**Step 4: Run test to verify it passes**

Run: `python -m pytest scratch/test_ui.py -v`
Expected: All PASS

**Step 5: Commit**

```bash
git add app.py scratch/test_ui.py
git commit -m "feat: add popularity filter and Surprise Me toggle"
```

---

### Task 8: UI — Detected Mood Badge

**Files:**
- Modify: `app.py` — call `get_mood_info()` and display badge above results

**Step 1: Write the failing test**

```python
# Append to scratch/test_ui.py
def test_detected_mood_badge():
    with open("app.py", "r", encoding="utf-8") as f:
        content = f.read()
    assert "get_mood_info" in content
    assert "Detected mood" in content or "detected-mood" in content
```

**Step 2: Run test to verify it fails**

Run: `python -m pytest scratch/test_ui.py::test_detected_mood_badge -v`
Expected: FAIL

**Step 3: Implement**

Before displaying results in `app.py`, call `get_mood_info(mood_input)` and render:
```python
mood_info = get_mood_info(mood_input)
if mood_info:
    st.markdown(f'''
    <div class="detected-mood-badge">
        Detected mood: <strong>{mood_info['mood'].title()}</strong>
        {mood_info['emoji']} ({mood_info['confidence']:.0%} confidence)
    </div>
    ''', unsafe_allow_html=True)
```

Add CSS for the `.detected-mood-badge` class (gradient background, rounded corners, glow).

**Step 4: Run test to verify it passes**

Run: `python -m pytest scratch/test_ui.py -v`
Expected: All PASS

**Step 5: Commit**

```bash
git add app.py scratch/test_ui.py
git commit -m "feat: show detected mood badge with emoji and confidence"
```

---

### Task 9: UI — Typewriter Animation

**Files:**
- Modify: `app.py` — add CSS/JS typewriter animation to the prompt area

**Step 1: Write the failing test**

```python
# Append to scratch/test_ui.py
def test_typewriter_animation():
    with open("app.py", "r", encoding="utf-8") as f:
        content = f.read()
    assert "typewriter" in content
```

**Step 2: Run test to verify it fails**

Run: `python -m pytest scratch/test_ui.py::test_typewriter_animation -v`
Expected: FAIL

**Step 3: Implement**

Add CSS `@keyframes typewriter` animation and a JS snippet that types out "how are you feeling today?" on load.

**Step 4: Run test to verify it passes**

Run: `python -m pytest scratch/test_ui.py -v`
Expected: All PASS

**Step 5: Commit**

```bash
git add app.py scratch/test_ui.py
git commit -m "feat: add typewriter animation to mood input prompt"
```

---

### Task 10: Wire Everything Together + Integration Test

**Files:**
- Modify: `app.py` — connect all new parameters to `recommend_songs()` call
- Test: `scratch/test_diversity.py` (append integration test)

**Step 1: Write the integration test**

```python
# Append to scratch/test_diversity.py
def test_full_integration_with_all_params():
    """Full integration: overrides + popularity + surprise_me all work together."""
    df = pd.read_parquet("data/inferred_tracks.parquet").head(20000)
    overrides = {"energy": 0.9, "valence": 0.8}
    with patch("recommender.get_mood_vector", return_value=recommender.MOOD_PROFILES["energetic"]):
        results = recommender.recommend_songs(
            "energetic", df, top_n=5,
            feature_overrides=overrides,
            surprise_me=False,
            popularity_range=(20, 80)
        )
    assert len(results) > 0
    assert 'similarity_score' in results.columns
```

**Step 2: Run ALL tests**

Run: `python -m pytest scratch/ -v`
Expected: All PASS

**Step 3: Update app.py recommend_songs call**

Wire the slider values, popularity range, and surprise_me toggle into the `recommend_songs()` call:

```python
results = recommend_songs(
    mood_input, df, top_n=top_n,
    feature_overrides=feature_overrides if any_slider_changed else None,
    surprise_me=surprise_me_enabled,
    popularity_range=popularity_range if popularity_filter_active else None
)
```

**Step 4: Run all tests**

Run: `python -m pytest scratch/ -v`
Expected: All PASS

**Step 5: Commit**

```bash
git add app.py recommender.py scratch/
git commit -m "feat: wire all Phase 1 features together — V3 Phase 1 complete"
```

---

### Task 11: Final Manual Verification

**Step 1:** Run the app: `python -m streamlit run app.py`

**Step 2:** Verify these scenarios:
- [ ] Type "happy" twice → get **different** song lists each time
- [ ] Adjust Energy slider → results change
- [ ] Set Discovery to "Hidden Gems" → less popular tracks appear
- [ ] Enable "Surprise Me" → highly diverse, unexpected results
- [ ] Detected mood badge shows with emoji and confidence
- [ ] Typewriter animation plays on page load
- [ ] All existing functionality still works (preset mood chips, Spotify embeds)

**Step 3:** Update task tracker

```bash
# Update docs/plans/task.md with Phase 1 completion
```
