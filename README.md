# Moodify 🎵

## Development milestones

- [B0 and B1 verification](docs/b0-b1-verification.md) covers audio analysis, separation and the regression controls.
- [Full recordings and the F1 listening studio](docs/full-recordings.md) explains local playback and setup.
- [B2 Song DNA research](docs/b2-dna.md) tracks instrument, vocal and emotion benchmarks and their limitations.

Local research weights, private recordings and training datasets are excluded from this repository.


[Local recording analysis](docs/analysis-backend.md) Â· [Source separation and evaluation](docs/isolation.md) Â· [Web app](apps/web/) Â· [Catalog service](services/catalog/)

The original recommendation project continues below.

## What it does
Moodify is a local, content-based music recommendation engine that takes a text-based mood description and suggests matching songs from a local dataset. It bypasses the need for external APIs by processing and searching through pre-computed audio features to find tracks that mathematically align with your emotional state.

## How it works
The system relies on a predefined dictionary mapping specific mood keywords to a target vector of audio features: valence (positivity), energy, danceability, and tempo. When a user provides input, the system scans for mood keywords; if multiple are found, it averages their target vectors to create a composite profile.

To find recommendations, the app normalizes both the dataset's audio features and the target mood vector using scikit-learn's `MinMaxScaler`. It then computes the cosine similarity between the target vector and every track in the dataset. Finally, a confidence gating mechanism flags results as "low confidence" if the highest cosine similarity score in the top recommendations falls below a 0.75 threshold, preventing poor matches when the dataset lacks suitable tracks.

## Setup instructions
Ensure you have Python installed, then install the dependencies and launch the Streamlit server:

```bash
pip install -r requirements.txt
python -m streamlit run app.py
```

*Note: Make sure the dataset `tracks_features.csv` is placed inside the `data/` directory before running the app.*

## Example inputs and what to expect
- **"I'm feeling happy and energetic!"**: The app will average the high-valence/high-energy profiles for both "happy" and "energetic", returning upbeat, fast-tempo pop or dance tracks.
- **"Just looking for something calm."**: Matches the "calm" profile, heavily weighting low energy and low tempo. Expect acoustic, ambient, or classical tracks.
- **"I am feeling sleepy"**: If no recognized mood keywords are present, the app will return a "No matching mood" error instead of guessing blindly.
- **"A bit sad but also energetic"**: Will return a mixed vector. If the dataset doesn't have tracks matching this specific contradiction well, the app might throw a "Low confidence match" warning but still show the closest tracks mathematically available.

## What I'd add next
- **Sentiment analysis model**: Swapping the hardcoded keyword-matching dictionary for a lightweight NLP model (like a HuggingFace pipeline) to infer target feature vectors directly from complex, nuanced sentences.
- **User feedback loop**: Adding "Thumbs up/down" buttons to recommendations to log user preferences and incrementally adjust the base mood vectors over time based on actual listener behavior.
