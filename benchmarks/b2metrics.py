from pathlib import Path
import json, re, numpy as np

folder = Path("data")
root = folder / "b2publisher"
labels = json.loads(
    (folder / "mtg_jamendo_instrument-discogs-effnet-1.json").read_text()
)["classes"]
items = json.loads((root / "catalog.json").read_text())
x = []
y = []
for k, item in items.items():
    p = root / (k + ".npz")
    if not p.exists():
        continue
    scores = np.load(p)["inst"]
    terms = {re.sub("[^a-z]", "", v.lower()) for v in item["instruments"].split(",")}
    y.append([label in terms or label + "s" in terms for label in labels])
    x.append(scores.mean(0))
x = np.array(x)
y = np.array(y)


def hits(a, b):
    return np.take_along_axis(b, np.argsort(-a, axis=1)[:, :5], axis=1).sum(1)


# First half for development, second half for evaluation.
n = len(x) // 2
prior = x[:n].mean(0)
powers = [0, 0.25, 0.5, 0.75, 1]
results = [hits(x[:n] / (prior + 0.001) ** p, y[:n]).sum() for p in powers]
power = powers[np.argmax(results)]
print(len(x), results, power)
for a, b in [(x[:n], y[:n]), (x[n:], y[n:])]:
    raw = hits(a, b)
    adjusted = hits(a / (prior + 0.001) ** power, b)
    print(
        raw.sum(),
        adjusted.sum(),
        b.sum(),
        np.quantile(
            np.random.default_rng(819).choice(adjusted - raw, (5000, len(a))).sum(1),
            [0.025, 0.975],
        ),
    )
(folder / "instrument-scale.json").write_text(
    json.dumps(dict(zip(labels, ((prior + 0.001) ** power).tolist())))
)
rows = json.loads((folder / "deam-check.json").read_text())
for axis in ["valence", "arousal"]:
    truth = np.array([r["truth"]["static"][axis + "_mean"] for r in rows])
    for key in ["deam", "emomusic", "mean", "constant"]:
        p = (
            np.array(
                [
                    r["pred"][axis]["comparison"].get(key, r["pred"][axis]["estimate"])
                    for r in rows
                ]
            )
            if key != "constant"
            else np.full(len(rows), 5)
        )
        print(
            axis,
            key,
            round(np.abs(truth - p).mean(), 3),
            round(np.corrcoef(truth, p)[0, 1], 3) if key != "constant" else "",
        )
