# Moodify V2 Master Plan

> **For Antigravity:** REQUIRED WORKFLOW: Use `.agent/workflows/execute-plan.md` to execute this plan in single-flow mode.

**Goal:** Implement a complete scale-up of the Moodify application. This includes building a robust machine learning pipeline (merging 1.2M songs, generating 70,000 weak labels, training an XGBoost classifier, pre-computing mood predictions, and enabling instant KDTree/FAISS retrieval) and a minimalist, premium UI/UX redesign (OLED dark mode, Aurora UI, clean list view, SVG icons, and smooth transitions).

**Architecture:**
- **ML Pipeline:** We will load, clean, and merge all datasets into a single parquet file (for performance). Using the current KNN model, we generate 10k weak labels per mood (total 70k). We train an XGBoost model on these labels, run inference across all 1.2M tracks, and build an optimized KDTree/FAISS index for millisecond retrieval.
- **UI/UX Redesign:** We will style the Streamlit app to look like a modern minimalist music app (Apple Music / Google style) with a centered search input, zero border lists, SVG icons instead of emojis, and immediate touch feedback.

**Tech Stack:** Streamlit, Python, pandas, scikit-learn, xgboost, numpy, CSS, SVG

---

### Task 1: CSS Design System (OLED Dark & Aurora UI)

**Files:**
- Modify: `app.py`
- Create: `scratch/test_ui.py`

**Step 1: Write a failing test for CSS tokens**
Create `scratch/test_ui.py`:
```python
def test_css_design_tokens():
    with open("app.py", "r", encoding="utf-8") as f:
        content = f.read()
    assert "background-color: #050505" in content or "background-color: #09090b" in content
    assert "font-family: 'Inter'" in content
```

**Step 2: Run test to verify it fails**
Run: `C:\Users\User\AppData\Local\Programs\Python\Python313\python.exe -m pytest scratch/test_ui.py`
Expected: FAIL

**Step 3: Write minimal implementation**
Inject custom CSS in `app.py` to establish the OLED background `#050505`, Inter font, and radial Aurora gradients:
```css
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    color: #f4f4f5;
}
.stApp {
    background-color: #050505;
    background-image: 
        radial-gradient(at 0% 0%, rgba(59, 130, 246, 0.1) 0px, transparent 50%),
        radial-gradient(at 100% 0%, rgba(168, 85, 247, 0.12) 0px, transparent 50%);
    background-attachment: fixed;
}
```

**Step 4: Run test to verify it passes**
Run: `C:\Users\User\AppData\Local\Programs\Python\Python313\python.exe -m pytest scratch/test_ui.py`
Expected: PASS

**Step 5: Commit**
```bash
git add app.py scratch/test_ui.py
git commit -m "style: implement OLED Dark & Aurora UI base styling"
```

---

### Task 2: Replace Emojis with Lucide SVG Icons

**Files:**
- Modify: `app.py`
- Test: `scratch/test_ui.py`

**Step 1: Write a failing test for icons**
Add to `scratch/test_ui.py`:
```python
def test_svg_icons_present():
    with open("app.py", "r", encoding="utf-8") as f:
        content = f.read()
    assert "lucide-music" in content
    assert "🎵" not in content
```

**Step 2: Run test to verify it fails**
Run: `C:\Users\User\AppData\Local\Programs\Python\Python313\python.exe -m pytest scratch/test_ui.py`
Expected: FAIL

**Step 3: Write minimal implementation**
1. Add SVG constants at the top of `app.py`.
2. Replace all headings, buttons, and error messages containing emojis with their styled HTML/SVG counterparts.

**Step 4: Run test to verify it passes**
Run: `C:\Users\User\AppData\Local\Programs\Python\Python313\python.exe -m pytest scratch/test_ui.py`
Expected: PASS

**Step 5: Commit**
```bash
git add app.py
git commit -m "style: replace emojis with inline SVG icons"
```

---

### Task 3: Clean Sleek List View & Layout Spacing

**Files:**
- Modify: `app.py`
- Test: `scratch/test_ui.py`

**Step 1: Write a failing test for list layout**
Add to `scratch/test_ui.py`:
```python
def test_list_view_elements():
    with open("app.py", "r", encoding="utf-8") as f:
        content = f.read()
    assert "track-list-item" in content
    assert "result-card" not in content
```

**Step 2: Run test to verify it fails**
Run: `C:\Users\User\AppData\Local\Programs\Python\Python313\python.exe -m pytest scratch/test_ui.py`
Expected: FAIL

**Step 3: Write minimal implementation**
1. Replace result card UI with a clean, borderless list item design.
2. Under each song, render a thin `2px` progress indicator (Mood Match Score).
3. Hide Streamlit's sidebars and decoration elements:
```css
[data-testid="stSidebar"] {
    display: none;
}
[data-testid="stHeader"] {
    background: transparent;
}
```

**Step 4: Run test to verify it passes**
Run: `C:\Users\User\AppData\Local\Programs\Python\Python313\python.exe -m pytest scratch/test_ui.py`
Expected: PASS

**Step 5: Commit**
```bash
git add app.py
git commit -m "style: implement centered Google-style search and sleek list results"
```

---

### Task 4: Premium Interactive Controls (Sliders, Inputs, Button Feedbacks)

**Files:**
- Modify: `app.py`
- Test: `scratch/test_ui.py`

**Step 1: Write a failing test**
Add to `scratch/test_ui.py`:
```python
def test_interactive_overrides():
    with open("app.py", "r", encoding="utf-8") as f:
        content = f.read()
    assert "stButton" in content
    assert "stSlider" in content
```

**Step 2: Run test to verify it fails**
Run: `C:\Users\User\AppData\Local\Programs\Python\Python313\python.exe -m pytest scratch/test_ui.py`
Expected: FAIL

**Step 3: Write minimal implementation**
Override Streamlit buttons, inputs, and sliders with high contrast custom styles, custom active scales, and borders.
Add active scale transitions (`active:scale-95`).

**Step 4: Run test to verify it passes**
Run: `C:\Users\User\AppData\Local\Programs\Python\Python313\python.exe -m pytest scratch/test_ui.py`
Expected: PASS

**Step 5: Commit**
```bash
git add app.py
git commit -m "style: add custom styling and active states to interactive inputs"
```

---

### Task 5: Data Merging & Cleaning Pipeline

**Files:**
- Create: `pipeline.py`
- Create: `scratch/test_pipeline.py`

**Step 1: Write a failing test for dataset merging**
Create `scratch/test_pipeline.py`:
```python
import os
import pandas as pd

def test_pipeline_merges_successfully():
    # Verify that the output merged parquet/csv exists and has correct columns
    assert os.path.exists("data/merged_tracks.parquet")
    df = pd.read_parquet("data/merged_tracks.parquet")
    assert "track_name" in df.columns
    assert "artists" in df.columns
    assert "valence" in df.columns
    assert len(df) > 1000000
```

**Step 2: Run test to verify it fails**
Run: `C:\Users\User\AppData\Local\Programs\Python\Python313\python.exe -m pytest scratch/test_pipeline.py`
Expected: FAIL

**Step 3: Write minimal implementation**
1. Load `tracks_featuresss.csv` (1.2M), `tracks_features.csv` (114k), and `SpotifySongs.csv` (3.7k).
2. Standardize column names (mapping `SongName` -> `track_name`, `name` -> `track_name`, `ArtistName` -> `artists`, etc.).
3. Convert all artist fields to standard string list or flat string (clean Rage Against The Machine brackets).
4. Drop rows with null audio features or all-zero audio features.
5. Deduplicate based on lowercase `track_name` and `artists`.
6. Load `songs_2000_2020_50k.csv`, match tracks, and add a `popularity` score. If a song exists in `songs_2000_2020_50k.csv`, boost its popularity.
7. Save the merged dataset to `data/merged_tracks.parquet` (much faster loading).

**Step 4: Run test to verify it passes**
Run: `C:\Users\User\AppData\Local\Programs\Python\Python313\python.exe -m pytest scratch/test_pipeline.py`
Expected: PASS

**Step 5: Commit**
```bash
git add pipeline.py
git commit -m "feat: implement data merging and cleaning pipeline"
```

---

### Task 6: Weak Supervision (KNN Match Generating 70k Labels)

**Files:**
- Modify: `pipeline.py`
- Test: `scratch/test_pipeline.py`

**Step 1: Write a failing test for weak supervision**
Add to `scratch/test_pipeline.py`:
```python
def test_weak_labels_exist():
    assert os.path.exists("data/weak_labels.parquet")
    df_labels = pd.read_parquet("data/weak_labels.parquet")
    assert "mood_label" in df_labels.columns
    assert df_labels["mood_label"].nunique() == 7  # or 8 moods
    assert len(df_labels) == 70000 or len(df_labels) == 80000
```

**Step 2: Run test to verify it fails**
Run: `C:\Users\User\AppData\Local\Programs\Python\Python313\python.exe -m pytest scratch/test_pipeline.py`
Expected: FAIL

**Step 3: Write minimal implementation**
Using our audio features and standard `MOOD_PROFILES`, compute KNN similarity between the mood vectors and the 1.2M tracks. Retrieve the top 10,000 closest matches for each of the moods. Label them with the mood, and save this dataset as `data/weak_labels.parquet`.

**Step 4: Run test to verify it passes**
Run: `C:\Users\User\AppData\Local\Programs\Python\Python313\python.exe -m pytest scratch/test_pipeline.py`
Expected: PASS

**Step 5: Commit**
```bash
git add pipeline.py
git commit -m "feat: generate 70k weak mood labels using KNN"
```

---

### Task 7: Train XGBoost Classifier

**Files:**
- Modify: `pipeline.py`
- Test: `scratch/test_pipeline.py`

**Step 1: Write a failing test for model training**
Add to `scratch/test_pipeline.py`:
```python
def test_xgboost_model_saved():
    assert os.path.exists("data/mood_classifier.json") or os.path.exists("data/mood_classifier.pkl")
```

**Step 2: Run test to verify it fails**
Run: `C:\Users\User\AppData\Local\Programs\Python\Python313\python.exe -m pytest scratch/test_pipeline.py`
Expected: FAIL

**Step 3: Write minimal implementation**
1. Split the 70,000 labeled tracks (80% train, 20% test).
2. Fit an `XGBClassifier` to predict the mood label from the 11 audio features.
3. Print accuracy and classification report. Ensure accuracy is >90%.
4. Save the trained model to `data/mood_classifier.pkl`.

**Step 4: Run test to verify it passes**
Run: `C:\Users\User\AppData\Local\Programs\Python\Python313\python.exe -m pytest scratch/test_pipeline.py`
Expected: PASS

**Step 5: Commit**
```bash
git add pipeline.py
git commit -m "feat: train and evaluate XGBoost mood classifier model"
```

---

### Task 8: Global Inference & Pre-computation

**Files:**
- Modify: `pipeline.py`
- Test: `scratch/test_pipeline.py`

**Step 1: Write a failing test for inference**
Add to `scratch/test_pipeline.py`:
```python
def test_global_inference():
    assert os.path.exists("data/inferred_tracks.parquet")
    df = pd.read_parquet("data/inferred_tracks.parquet")
    assert "predicted_mood" in df.columns
    assert "mood_score" in df.columns
```

**Step 2: Run test to verify it fails**
Run: `C:\Users\User\AppData\Local\Programs\Python\Python313\python.exe -m pytest scratch/test_pipeline.py`
Expected: FAIL

**Step 3: Write minimal implementation**
1. Load the trained XGBoost model.
2. Predict the mood and class probabilities for all 1.2M tracks in `data/merged_tracks.parquet`.
3. Save the results to `data/inferred_tracks.parquet` containing standard columns, `predicted_mood`, and the classification confidence score (`mood_score`).

**Step 4: Run test to verify it passes**
Run: `C:\Users\User\AppData\Local\Programs\Python\Python313\python.exe -m pytest scratch/test_pipeline.py`
Expected: PASS

**Step 5: Commit**
```bash
git add pipeline.py
git commit -m "feat: run global inference to classify moods for 1.2M tracks"
```

---

### Task 9: KDTree/FAISS Fast Retrieval Index & Integration

**Files:**
- Modify: `recommender.py`
- Modify: `app.py`
- Test: `scratch/test_pipeline.py`

**Step 1: Write failing integration test**
Add to `scratch/test_pipeline.py`:
```python
import recommender

def test_fast_retrieval():
    df = recommender.load_inferred_tracks()
    recs = recommender.recommend_songs_fast("happy", df, top_n=5)
    assert len(recs) == 5
    assert "similarity_score" in recs.columns
```

**Step 2: Run test to verify it fails**
Run: `C:\Users\User\AppData\Local\Programs\Python\Python313\python.exe -m pytest scratch/test_pipeline.py`
Expected: FAIL

**Step 3: Write minimal implementation**
1. Load `data/inferred_tracks.parquet` in `recommender.py`.
2. Build a KDTree (from `scikit-learn` or FAISS if available) on the audio features of the dataset for millisecond-level similarity searches.
3. Update `recommend_songs` to use the pre-computed mood classes first, and filter matches to the target predicted mood, sorting by similarity to the user's emotion or target vector.
4. Integrate the new recommender with the Streamlit app `app.py`.

**Step 4: Run test to verify it passes**
Run: `C:\Users\User\AppData\Local\Programs\Python\Python313\python.exe -m pytest scratch/test_pipeline.py`
Expected: PASS

**Step 5: Commit**
```bash
git add recommender.py app.py
git commit -m "feat: implement high-speed KDTree index for 1.2M retrieval"
```
