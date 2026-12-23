from boundaries import match, root
import numpy as np, json
from scipy.signal import find_peaks

rows = json.loads((root / "changes.json").read_text())
seen = {r["id"] for r in rows[:320]}
dev = [r for r in rows if r["id"] in seen]
test = [r for r in rows if r["id"] not in seen]


def scores(rows, fn):
    pairs = [(r["ref"], fn(r)) for r in rows]
    out = []
    for tol in [0.5, 3]:
        tp, n, m = np.sum([match(a, b, tol) for a, b in pairs], 0)
        out.append(round(float(2 * tp / (n + m)), 4))
    return out


def predict(r, k, dist, floor):
    x = np.array(r["features"])[:, k]
    return [p for p in find_peaks(x, distance=dist, height=floor)[0] if 4 <= p <= 26]


trials = []
for k in range(4):
    for dist in [5, 7, 9]:
        for floor in [0.1, 0.3, 0.5, 0.8, 1.2]:
            f = scores(dev, lambda r: predict(r, k, dist, floor))
            trials.append((sum(f), k, dist, floor))
_, *best = max(trials)
print(best)
for rows in [dev, test]:
    print(
        len(rows),
        len(set(r["id"] for r in rows)),
        scores(rows, lambda r: [10, 20]),
        scores(rows, lambda r: predict(r, *best)),
    )
