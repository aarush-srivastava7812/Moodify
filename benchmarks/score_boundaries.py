from boundaries import match, root
from scipy.signal import find_peaks
import numpy as np, json


def candidate(r, k):
    x = np.array(r["curve"])
    base = np.median(x)
    spread = np.median(abs(x - base))
    peaks = find_peaks(
        x,
        distance=6,
        prominence=max(0.06, 2 * spread),
        height=max(0.10, base + 2 * spread),
    )[0]
    peaks = [int(p) for p in peaks if 4 <= p <= 26]
    return sorted(sorted(peaks, key=lambda i: -x[i])[:k])


def evaluate(rows, predict, tol):
    tp, n, m = np.sum([match(r["ref"], predict(r), tol) for r in rows], 0)
    return [int(tp), int(n), int(m), round(float(2 * tp / (n + m)), 4)]


rows = json.loads((root / "boundaries.json").read_text())
dev = [r for r in rows if int(r["id"]) % 3 != 0]
test = [r for r in rows if int(r["id"]) % 3 == 0]
for group in (dev, test):
    print(len(group), len(set(r["id"] for r in group)))
    for name, predict in [
        ("fixed", lambda r: [10, 20]),
        ("original", lambda r: r["pred"]),
        ("one", lambda r: candidate(r, 1)),
        ("two", lambda r: candidate(r, 2)),
    ]:
        print(name, evaluate(group, predict, 0.5), evaluate(group, predict, 3))
