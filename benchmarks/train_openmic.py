"""Learn only from annotated OpenMIC pairs. Hold artists out at both stages."""

from pathlib import Path
import json, numpy as np
from sklearn.model_selection import GroupKFold
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, precision_recall_curve, f1_score
from scipy.special import expit
from threadpoolctl import threadpool_limits

root = Path("data")
names = "accordion banjo bass cello clarinet cymbals drums flute guitar mallet_percussion mandolin organ piano saxophone synthesizer trombone trumpet ukulele violin voice".split()
old = json.loads((root / "instrument-ranker.json").read_text())
shared = [j for j, k in enumerate(names) if k in old["labels"]]
cols = [old["labels"].index(names[j]) for j in shared]


def metrics(y, m, p):
    return np.array(
        [
            average_precision_score(y[b, j], p[b, j]) if y[b, j].any() else np.nan
            for j, b in enumerate(m.T)
        ]
    )


def train():
    d = np.load(root / "om-train.npz")
    X = d["X"].astype(float)
    mask = d["mask"].astype(bool)
    y = d["y"] > 0.5
    artists = d["artists"]
    splits = list(GroupKFold(4).split(X, groups=artists))
    print("train", len(X), len(set(artists)), mask.sum())
    trials = []
    for c in [0.001, 0.01, 0.1]:
        pred = np.zeros_like(y, float)
        weights = []
        for j in range(len(names)):
            for tr, va in splits + [(np.arange(len(y)), None)]:
                tr = tr[mask[tr, j]]
                clf = LogisticRegression(C=c, solver="liblinear", max_iter=500).fit(
                    X[tr], y[tr, j]
                )
                if va is None:
                    weights.append(np.r_[clf.coef_[0], clf.intercept_])
                else:
                    pred[va, j] = clf.decision_function(X[va])
        ap = np.nanmean(metrics(y, mask, pred))
        print("development", c, ap, flush=True)
        trials.append((ap, c, pred, np.stack(weights)))
    _, c, pred, W = max(trials, key=lambda r: r[0])
    thresholds = []
    for j, b in enumerate(mask.T):
        cal = LogisticRegression().fit(pred[b, j, None], y[b, j])
        W[j] *= cal.coef_[0, 0]
        W[j, -1] += cal.intercept_[0]
        scores = cal.predict_proba(pred[b, j, None])[:, 1]
        pr, rc, t = precision_recall_curve(y[b, j], scores)
        thresholds.append(
            float(t[np.argmax(2 * pr[:-1] * rc[:-1] / (pr[:-1] + rc[:-1] + 1e-10))])
        )
    test = np.load(root / "om-test.npz")
    assert not set(artists) & set(test["artists"])
    assert not set(d["ids"]) & set(test["ids"])
    m = test["mask"].astype(bool)
    truth = test["y"] > 0.5
    prob = expit(test["X"] @ W[:, :-1].T + W[:, -1])
    base = test["base"]
    ranked = base + np.log(base + 0.001) @ np.array(old["w"]).T + old["b"]
    ap = metrics(truth, m, prob)
    report = dict(
        train=len(X),
        artists=len(set(artists)),
        test=len(m),
        test_artists=len(set(test["artists"])),
        C=c,
        annotated=int(m.sum()),
        per_class={},
        genres={},
    )
    for j, b in enumerate(m.T):
        report["per_class"][names[j]] = dict(
            n=int(b.sum()),
            positive=int(truth[b, j].sum()),
            ap=float(ap[j]),
            f1=float(
                f1_score(truth[b, j], prob[b, j] >= thresholds[j], zero_division=0)
            ),
        )
    common = truth[:, shared] & m[:, shared]
    for key, idx in [("all", np.ones(len(m), bool))] + [
        (g, test["genre"] == g) for g in sorted(set(test["genre"]))
    ]:
        r = dict(n=int(idx.sum()), eligible=int(common[idx].sum()))
        for name, s in [
            ("original", base[:, cols]),
            ("previous", ranked[:, cols]),
            ("new", prob[:, shared]),
        ]:
            r[name] = int(
                np.take_along_axis(
                    common[idx], np.argsort(-s[idx])[:, :5], axis=1
                ).sum()
            )
            if key == "all":
                r[name + "_ap"] = float(
                    np.nanmean(metrics(truth[:, shared], m[:, shared], s))
                )
        report["genres"][key] = r
    print(report["genres"]["all"], np.nanmean(ap), flush=True)
    (root / "om-results.json").write_text(json.dumps(report, indent=2, allow_nan=False))
    np.savez(
        root / "om-head.npz",
        classes=names,
        w=W[:, :-1],
        b=W[:, -1],
        thresholds=thresholds,
    )


if __name__ == "__main__":
    with threadpool_limits(limits=1):
        train()
