"""Compare transposition-invariant pitch distributions on distinct source recordings."""

from pathlib import Path
import json, numpy as np, soundfile as sf
from scipy.signal import resample_poly
from sklearn.model_selection import StratifiedKFold

root = Path("data/b3")
rows = json.loads((root / "ragas.json").read_text())
X = []
Y = []
ids = set()
for name, repo, path in rows:
    key = path.split("[")[1].split("]")[0]
    if key in ids:
        continue
    ids.add(key)
    a, s = sf.read(root / name, dtype="float32", always_2d=True)
    x = resample_poly(a.mean(1), 8000, s)
    frames = np.lib.stride_tricks.sliding_window_view(x, 4096)[::512]
    mag = np.abs(np.fft.rfft(frames * np.hanning(4096)))[:, 40:600]
    freq = np.arange(40, 600) * 8000 / 4096
    bins = np.round(36 * np.log2(freq / 440)).astype(int) % 36
    hist = np.bincount(bins, weights=mag.sum(0), minlength=36)
    X.append(hist / np.linalg.norm(hist))
    Y.append(path.split("/")[0])
x = np.array(X)
y = np.array(Y)
scores = np.max([x @ np.roll(x, i, axis=1).T for i in range(36)], 0)
for k in [1, 3]:
    hits = prior = 0
    for tr, te in StratifiedKFold(5, shuffle=True, random_state=819).split(x, y):
        labels = sorted(set(y))
        pred = np.array(
            [
                np.sort(scores[te][:, tr[y[tr] == l]], axis=1)[:, -k:].mean(1)
                for l in labels
            ]
        ).argmax(0)
        hits += sum(np.array(labels)[pred] == y[te])
        prior += sum(y[te] == max(labels, key=lambda l: sum(y[tr] == l)))
    print(k, len(x), hits, prior)
