from pathlib import Path
import json, numpy as np
from scipy.special import expit

root = Path("data")
d = np.load(root / "om-test.npz")
model = np.load(root / "om-head.npz")
old = json.loads((root / "instrument-ranker.json").read_text())
labels = model["classes"].tolist()
shared = [j for j, n in enumerate(labels) if n in old["labels"]]
cols = [old["labels"].index(labels[j]) for j in shared]
x = d["base"]
ranked = x + np.log(x + 0.001) @ np.array(old["w"]).T + old["b"]
prob = expit(d["X"] @ model["w"].T + model["b"])
truth = (d["y"] > 0.5) & d["mask"].astype(bool)


def hits(s, t):
    return np.take_along_axis(t, np.argsort(-s)[:, :5], axis=1).sum(1)


y = truth[:, shared]
delta = hits(prob[:, shared], y) - hits(ranked[:, cols], y)
ids, idx = np.unique(d["artists"], return_inverse=True)
rng = np.random.default_rng(713)
samples = rng.integers(0, len(ids), (5000, len(ids)))
gain = np.bincount(idx, weights=delta)[samples].sum(1)
den = np.bincount(idx, weights=y.sum(1))[samples].sum(1)
print("shared", len(shared), "gain CI", np.quantile(gain / den, [0.025, 0.975]))
print("all 20", hits(prob, truth).sum(), truth.sum())
chosen = (prob >= model["thresholds"]) & d["mask"].astype(bool)
print("TP / predictions / positives", (chosen & truth).sum(), chosen.sum(), truth.sum())
print(
    "macro F1",
    np.mean(
        [
            v["f1"]
            for v in json.loads((root / "om-results.json").read_text())[
                "per_class"
            ].values()
        ]
    ),
)
