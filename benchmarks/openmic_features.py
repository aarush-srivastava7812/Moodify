import io, json, duckdb, numpy as np, soundfile as sf
from pathlib import Path
from scipy.signal import resample_poly
from moodify import effnet, dna

folder = Path("data")
encoder, _ = effnet.load(folder / "discogs-effnet-bs64-1.pb")
head, labels = effnet.load(folder / "mtg_jamendo_instrument-discogs-effnet-1.pb")
data = (
    duckdb.read_parquet("data/DynamicSuperb.parquet")
    .select("file,label,audio.bytes")
    .fetchall()
)
features = {}
for start in range(0, len(data), 20):
    batch = np.zeros((64, 128, 96), np.float32)
    rows = data[start : start + 20]
    for i, (key, label, raw) in enumerate(rows):
        a, sr = sf.read(io.BytesIO(raw), always_2d=True, dtype="float32")
        frames = dna.patches(resample_poly(a.mean(1), 16000, sr))
        batch[3 * i : 3 * i + 3] = frames[:3, :128]
    z = encoder([batch])[1].copy()
    scores = head([z])[0].copy()
    for i, (key, label, _) in enumerate(rows):
        features[key] = dict(
            truth=label.split(", "), scores=scores[3 * i : 3 * i + 3].mean(0).tolist()
        )
(folder / "openmic-features.json").write_text(json.dumps(features))
print(len(features))
