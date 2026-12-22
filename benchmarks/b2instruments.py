from pathlib import Path
import json, re, sys
import numpy as np
from sklearn.model_selection import KFold
from sklearn.linear_model import Ridge

folder = Path("data")
labels = json.loads(
    (folder / "mtg_jamendo_instrument-discogs-effnet-1.json").read_text()
)["classes"]


def corpus(name):
    root = folder / name
    items = json.loads((root / "catalog.json").read_text())
    x = []
    y = []
    for k in json.loads(Path("benchmarks/b2split.json").read_text())[name]:
        item = items[k]
        p = root / (k + ".npz")
        if not p.exists():
            raise FileNotFoundError(p)
        scores = np.load(p)["inst"]
        terms = {
            re.sub("[^a-z]", "", v.lower()) for v in item["instruments"].split(",")
        }
        y.append([label in terms or label + "s" in terms for label in labels])
        x.append(scores.mean(0))
    return np.array(x), np.array(y)


def hits(a, b):
    return np.take_along_axis(b, np.argsort(-a, axis=1)[:, :5], axis=1).sum(1)


def fit(x, y):
    # Regress residuals from the original head. Shrink the correction toward zero.
    a = np.log(x + 0.001)
    center = a.mean(0)
    model = Ridge(alpha=80).fit(a, y.astype(float) - x)
    return model.coef_, model.intercept_


def adjust(x, w, b):
    return np.log(x + 0.001) @ w.T + b


x, y = corpus("b2publisher")
delta = np.zeros_like(x)
for tr, te in KFold(5, shuffle=True, random_state=819).split(x):
    delta[te] = adjust(x[te], *fit(x[tr], y[tr]))
powers = [0, 0.25, 0.5, 0.75, 1]
results = [int(hits(x + p * delta, y).sum()) for p in powers]
p = powers[np.argmax(results)]
print(len(x), results, p)
w, b = fit(x, y)
if "--confirm" in sys.argv:
    a, truth = corpus("b2confirm")
    raw = hits(a, truth)
    new = hits(a + p * adjust(a, w, b), truth)
    print(
        len(a),
        raw.sum(),
        new.sum(),
        truth.sum(),
        np.quantile(
            np.random.default_rng(819).choice(new - raw, (5000, len(a))).sum(1),
            [0.025, 0.975],
        ),
    )
else:
    (folder / "instrument-candidate.json").write_text(
        json.dumps(dict(labels=labels, w=(w * p).tolist(), b=(b * p).tolist()))
    )
