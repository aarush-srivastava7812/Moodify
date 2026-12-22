import numpy as np, json
from pathlib import Path
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, f1_score
from sklearn.model_selection import GroupKFold, cross_val_predict
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from threadpoolctl import threadpool_limits

root = Path("data")
d = np.load(root / "singers.npz")
s, y, split, ids = d["rows"].T
x = d["X"]
tr = split == "train"
te = split == "test"
assert not set(s[tr]) & set(s[te]) and not set(ids[tr]) & set(ids[te])
print(tr.sum(), te.sum(), len(set(s[tr])), len(set(s[te])))
with threadpool_limits(limits=1):
    results = []
    for n, c in [(200, 0.05), (488, 0.05), (596, 0.05), (596, 0.005), (596, 0.5)]:
        pipe = make_pipeline(StandardScaler(), LogisticRegression(C=c, max_iter=800))
        out = cross_val_predict(pipe, x[tr, :n], y[tr], groups=s[tr], cv=GroupKFold(5))
        metric = f1_score(y[tr], out, average="macro")
        results.append((metric, n, c, pipe))
        print(n, c, round(metric, 4), flush=True)
    best = max(results, key=lambda r: r[0])
    for metric, n, c, pipe in [results[1], best]:
        pipe.fit(x[tr, :n], y[tr])
        pred = pipe.predict(x[te, :n])
        report = classification_report(y[te], pred, output_dict=True, zero_division=0)
        print(n, c, report["accuracy"], report["macro avg"]["f1-score"])
    print(
        {k: round(v["f1-score"], 3) for k, v in report.items() if isinstance(v, dict)}
    )
    print(
        {
            k: round(float((pred[s[te] == k] == y[te][s[te] == k]).mean()), 3)
            for k in set(s[te])
        }
    )
    scale, clf = pipe.steps[0][1], pipe.steps[1][1]
    w = clf.coef_ / scale.scale_
    (root / "singer-technique.json").write_text(
        json.dumps(
            dict(
                labels=clf.classes_.tolist(),
                w=w.tolist(),
                b=(clf.intercept_ - w @ scale.mean_).tolist(),
                f1={k: report[k]["f1-score"] for k in clf.classes_},
            )
        )
    )
    (root / "singer-report.json").write_text(json.dumps(report, indent=2))
