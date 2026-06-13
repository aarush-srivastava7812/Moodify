# Moodify V3 — Full Rebuild Design

> **Date**: 2026-06-13  
> **Approach**: Phased Hybrid (C) — 3 ordered phases, each independently valuable

---

## Problem Statement

1. **Same songs every time** — the system is 100% deterministic: fixed mood profiles → hard mood filter → deterministic FAISS → popularity-biased sort
2. **No user controls** — zero filters exposed despite rich audio feature data
3. **Missing data** — genre, year, duration, explicit flag are discarded during pipeline merge
4. **Limited moods** — 8 moods, with `romantic` unreachable via NLP text input
5. **No variety mechanisms** — no randomization, no diversity injection, no shuffle mode

---

## Architecture Overview

```mermaid
flowchart TB
    subgraph "Phase 1 — Fix Core UX"
        A["User Text Input"] --> B["NLP Emotion Classifier"]
        B --> C["Mood Profile + User Slider Overrides"]
        C --> D["Soft Mood Filter (mood_score threshold)"]
        D --> E["FAISS Over-Retrieve (5x top_n)"]
        E --> F["MMR Diversity Re-ranking"]
        F --> G["Random Sample top_n"]
        G --> H["Display + Detected Mood Badge"]
    end

    subgraph "Phase 2 — Richer Data"
        I["Raw CSVs"] --> J["Extract genre/year/duration/explicit"]
        J --> K["12 Moods + 14 Features"]
        K --> L["Retrain XGBoost"]
        L --> M["Pre-built FAISS Indices per Mood"]
    end

    subgraph "Phase 3 — Premium UX"
        N["Spotify API (optional)"]
        O["Playlist Export"]
        P["Radar Charts"]
        Q["Not This Vibe Feedback"]
        R["Artist Search/Exclude"]
    end
```

---

## Phase 1: Fix Determinism + Add Filters

### 1.1 Over-Retrieval + MMR Diversity

**Current**: Retrieve exactly `top_n` from FAISS → always the same results.

**New**: Retrieve `5 x top_n` candidates, then apply **Maximal Marginal Relevance (MMR)** to select diverse results:

```
MMR(d) = lambda x Sim(d, query) - (1-lambda) x max(Sim(d, already_selected))
```

- `lambda = 0.7` (70% relevance, 30% diversity)
- Iteratively selects the next track that balances relevance and diversity
- Final step: light random shuffle of positions 2-N (keep #1 as best match)

### 1.2 Soft Mood Filtering

**Current**: Hard filter `predicted_mood == "happy"` excludes all other tracks.

**New**: Use `mood_score` threshold instead:
- Primary pool: tracks with `predicted_mood == matched_mood` AND `mood_score >= 0.6`
- Secondary pool (if primary too small): tracks with `mood_score >= 0.3` for the target mood
- Fallback: full dataset (current behavior)

This allows "borderline" tracks that are nearly the target mood to appear, increasing variety.

### 1.3 Audio Feature Sliders

Expose in a collapsible **"Fine-tune your vibe"** panel:

| Control | Type | Range | Default | Effect |
|:---|:---|:---|:---|:---|
| Energy | Slider | 0.0-1.0 | From mood profile | Overrides energy in target vector |
| Valence (Positivity) | Slider | 0.0-1.0 | From mood profile | Overrides valence |
| Danceability | Slider | 0.0-1.0 | From mood profile | Overrides danceability |
| Tempo (BPM) | Range slider | 50-200 | From mood profile | Overrides tempo |
| Acousticness | Toggle | Acoustic / Any | Any | Sets acousticness to 0.9 or leaves from profile |

**Implementation**: When a user adjusts a slider, it overrides that dimension in the mood profile vector before FAISS search. Untouched sliders keep the NLP-detected mood's default values.

### 1.4 Popularity Filter

- Slider: "Discovery level" — from "Hits Only" (popularity >= 70) to "Hidden Gems" (popularity <= 30)
- Default: "Balanced" (no filter)
- Applied as a pre-filter before FAISS search

### 1.5 "Surprise Me" Mode

- Toggle button next to the search input
- When active: `lambda = 0.3` (30% relevance, 70% diversity), random mood profile perturbation (+/-15% on each feature), aggressive shuffle
- Produces maximally diverse results

### 1.6 Show Detected Mood

- After NLP classification, show a badge: **"Detected mood: Happy"** with confidence percentage
- Map each mood to an emoji: happy->party, sad->crying, angry->fire, calm->meditation, romantic->hearts, energetic->lightning, melancholic->rain, focused->target

### 1.7 Typewriter Animation

- On page load, typewriter-animate the input placeholder: "how are you feeling today?"
- Pure CSS/JS animation, 80ms per character
- Stops when user clicks the input field

---

## Phase 2: Pipeline Rebuild

### 2.1 Extract Missing Data from Raw CSVs

Investigate and extract from the 3 source CSVs:

| Column | Source | Usage |
|:---|:---|:---|
| `genre` | `songs_2000_2020_50k.csv` (likely has Genre column) | Genre filter, genre-based mood override |
| `release_date` / `year` | `tracks_featuresss.csv` (likely has release_date) | Year/era filter |
| `duration_ms` | `tracks_featuresss.csv` (likely has duration_ms) | Duration display, filter |
| `explicit` | `tracks_featuresss.csv` or `SpotifySongs.csv` | Explicit content filter |

**Action**: Read raw CSV headers first, then update `merge_data()` to carry these columns through.

### 2.2 Add 4 New Moods (12 Total)

| New Mood | Audio Profile Concept | NLP Emotion Mapping |
|:---|:---|:---|
| **Tired** | Very low energy, low tempo, high acousticness | `neutral` (alternate) |
| **Bored** | Mid-low everything, low danceability | preset only |
| **Nervous** | High energy, low valence, high tempo, high speechiness | `fear` (remap from focused) |
| **Stressed** | High energy, low valence, mid tempo | `disgust` (remap from angry) |

Updated NLP emotion mapping:
- `joy` -> happy, `sadness` -> sad, `anger` -> angry, `neutral` -> calm
- `fear` -> **nervous** (was: focused), `surprise` -> energetic, `disgust` -> **stressed** (was: angry)
- `romantic`, `focused`, `tired`, `bored` -> preset buttons only (no NLP mapping)

### 2.3 Expand Feature Set (14 Features)

Add to `AUDIO_FEATURES` and FAISS vectors:
- `duration_ms` (normalized)
- `explicit` (binary)
- `popularity` (normalized) — move from post-hoc re-ranking to in-vector

### 2.4 Retrain XGBoost

- Regenerate weak labels with 12 mood centroids
- Train with 14 features
- Save new `mood_classifier.pkl` and `inferred_tracks.parquet`

### 2.5 Pre-build FAISS Indices

**Current**: FAISS index rebuilt from scratch on every single query (expensive).

**New**: At pipeline time, build and save:
- 1 global FAISS index (all tracks)
- 12 per-mood FAISS indices (pre-filtered)
- Store scaled feature matrices alongside indices

Load at app startup via `st.cache_resource`. Query time drops from ~100ms to ~5ms.

### 2.6 New Filters Unlocked

| Filter | Type | Implementation |
|:---|:---|:---|
| Genre | Multi-select dropdown | Pre-filter before FAISS |
| Year/Era | Range slider (e.g., 2000-2024) | Pre-filter before FAISS |
| Explicit | Toggle (Clean only / All) | Pre-filter |

---

## Phase 3: Premium UX

### 3.1 Optional Spotify API Integration

- Settings panel for Spotify Client ID/Secret
- When configured: seed top result into `sp.recommendations()` for bonus suggestions
- Without API: everything works offline as before
- Use `spotipy` library (already in the global environment)

### 3.2 Playlist Export

- **CSV Download**: Export track_name, artists, album_name as CSV
- **M3U Download**: Generate M3U playlist file
- **Copy to Clipboard**: One-click copy of all track names
- Streamlit `st.download_button` for each format

### 3.3 Audio Feature Radar Chart

- Per-track expandable section showing a radar/spider chart of the 6 key audio features
- Use Streamlit's built-in `st.plotly_chart` with Plotly `Scatterpolar`
- Compare track's features vs. the target mood profile visually

### 3.4 "Not This Vibe" Feedback

- Thumbs-down button per track
- Stores rejected track IDs in `st.session_state`
- On next search: excluded from FAISS candidates
- Persists within session only (no database needed)

### 3.5 Artist Search/Exclude

- Text input: "Include artist" — boosts tracks by that artist in ranking
- Text input: "Exclude artist" — filters out tracks by that artist
- Applied as post-FAISS filter

### 3.6 Explicit Content Filter

- Toggle: "Clean tracks only"
- Pre-filters tracks where `explicit == True`
- Requires Phase 2 data extraction

---

## UI Layout Design

```
+-----------------------------------------------------+
|  Moodify                                [Surprise Me] |
|                                                       |
|  +-----------------------------------------------+   |
|  |  "how are you feeling today?" (typewriter)     |   |
|  +-----------------------------------------------+   |
|                                                       |
|  [Happy] [Sad] [Angry] [Calm]                        |
|  [Romantic] [Energetic] [Melancholic]                |
|  [Focused] [Tired] [Bored]                           |
|  [Nervous] [Stressed]                                |
|                                                       |
|  > Fine-tune your vibe (collapsible)                 |
|    +-- Energy:       o============o  0.8             |
|    +-- Valence:      o========o====  0.6             |
|    +-- Danceability: o==========o==  0.75            |
|    +-- Tempo:        [80 ======= 140] BPM            |
|    +-- Acoustic vibes: [OFF]                         |
|                                                       |
|  > Filters (collapsible)                             |
|    +-- Discovery:  Hits Only ===o== Hidden Gems      |
|    +-- Genre:      [All v]                           |
|    +-- Year:       [2000 ======= 2024]               |
|    +-- Explicit:   [Show All v]                      |
|    +-- Include Artist: [________]                    |
|    +-- Exclude Artist: [________]                    |
|                                                       |
|  [Find My Vibe]                  Results: [10 v]     |
|                                                       |
|  +-- Detected mood: Happy (96% confidence) --------+ |
|  |                                                   | |
|  |  1. Track Name - Artist        [play] [x] [chart]| |
|  |     Album Name    similarity: 0.98               | |
|  |                                                   | |
|  |  2. Track Name - Artist        [play] [x] [chart]| |
|  |     Album Name    similarity: 0.97               | |
|  |  ...                                             | |
|  +---------------------------------------------------+ |
|                                                       |
|  [Export CSV] [Export M3U] [Copy Names]               |
+-------------------------------------------------------+
```

---

## Risk Mitigation

| Risk | Mitigation |
|:---|:---|
| Pipeline rebuild breaks existing data | Keep current `inferred_tracks.parquet` as backup, validate new output shape matches |
| Raw CSVs don't have genre/year columns | Check headers first; if missing, skip those filters gracefully |
| More moods dilute XGBoost accuracy | Validate accuracy on held-out set before deploying; keep 8-mood model as fallback |
| FAISS index files too large | Per-mood indices are smaller than one global index; compress with `faiss.write_index` |
| Spotify API rate limits | Cache responses, graceful fallback to offline mode |

---

## Success Criteria

- [ ] Same mood text input produces **different** recommendations on consecutive runs
- [ ] At least 5 adjustable filters are functional in the UI
- [ ] Genre and year filters work (Phase 2)
- [ ] Playlist export downloads a valid CSV/M3U file
- [ ] Radar chart renders for any recommended track
- [ ] App still works fully offline with no API keys
