"""Local Music4All-Onion experiment. Run from repository root."""

import bz2
import hashlib
import json
from pathlib import Path
import duckdb
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    average_precision_score,
    brier_score_loss,
    precision_recall_curve,
    f1_score,
)
from threadpoolctl import threadpool_limits

DATA = Path("data")
GROUPS = {
    "genre": "rock|pop|electronic|folk|metal|jazz|hip-hop|soul|dance|classical",
    "subgenre": "indie rock|synthpop|hard rock|house|post-rock|alternative rock|indie pop|drum and bass",
    "instrumentation": "guitar|piano|strings|saxophone|violin|instrumental",
    "vocal_style": "vocal jazz|screamo|singer-songwriter|vocal harmony|choir",
    "delivery": "rap|ballad|cloud rap|spoken word|freestyle",
    "production": "acoustic|lo-fi|live|experimental",
    "mood": "happy|sad|chill|melancholy|romantic",
    "atmosphere": "ambient|dark|atmospheric|dream pop|soundtrack",
    "emotion_cues": "uplifting|energetic|relaxing|aggressive|mellow",
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def dataset():
    rows = (
        duckdb.read_parquet("data/m4a-*.parquet")
        .select("track_id, artist_name, m4a_genres, m4a_tags")
        .fetchall()
    )
    meta = {
        i: (
            a.strip().casefold(),
            {
                t.strip().lower()
                for t in ((g or "") + "," + (s or "")).split(",")
                if t.strip()
            },
        )
        for i, a, g, s in rows
        if a and a.strip() and (g or s)
    }
    ids, vectors = [], []
    with bz2.open(DATA / "musicnn.bz2", "rt") as f:
        next(f)
        for line in f:
            i, values = line.split("\t", 1)
            if i in meta:
                ids.append(i)
                vectors.append(np.fromstring(values, sep="\t"))
    assert len(set(ids)) == len(ids)
    x = np.stack(vectors)
    assert x.shape[1] == 50 and np.isfinite(x).all() and x.min() >= 0
    folds = np.array(
        [int(hashlib.sha256(meta[i][0].encode()).hexdigest(), 16) % 10 for i in ids]
    )
    paths = [DATA / "musicnn.bz2", *sorted(DATA.glob("m4a-*.parquet"))]
    manifest = dict(
        files={p.name: digest(p) for p in paths}, folds=dict(zip(ids, folds.tolist()))
    )
    path = DATA / "dna-split.json"
    if path.exists() and json.loads(path.read_text()) != manifest:
        raise ValueError("Frozen split or corpus changed")
    path.write_text(json.dumps(manifest))
    with bz2.open(DATA / "ivec.bz2", "rt") as f:
        next(f)
        index = {}
        for line in f:
            key, values = line.split("\t", 1)
            index[key] = np.fromstring(values, sep="\t")
    iv = np.stack([index[i] for i in ids])
    assert iv.shape == (len(ids), 100) and np.isfinite(iv).all()
    return x, [meta[i][1] for i in ids], folds, digest(path), iv


def train():
    x, tags, fold, fingerprint, iv = dataset()
    # Preserve the earlier Music4All artist test bucket (hash modulo five = 0).
    test = fold % 5 == 0
    cal = fold % 5 == 1
    fit = ~(test | cal)
    views = [
        v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-12)
        for v in (x, np.sqrt(x))
    ]
    iv = iv / np.maximum(np.linalg.norm(iv, axis=1, keepdims=True), 1e-12)
    inputs = [v[fit] for v in views]
    iv_fit = iv[fit]
    # Fit probability mapping and choose reporting thresholds on separate artists.
    tune = fold == 6
    cal = fold == 1
    heads, metrics, skipped = {}, {}, []
    for group, labels in GROUPS.items():
        for tag in labels.split("|"):
            y = np.array([tag in row for row in tags])
            if y[fit].sum() < 35 or min(y[cal].sum(), y[tune].sum()) < 4:
                skipped.append(tag)
                continue
            models = [LogisticRegression(max_iter=200).fit(a, y[fit]) for a in inputs]
            logits = np.column_stack(
                [m.decision_function(v) for m, v in zip(models, views)]
            )
            fusion = LogisticRegression().fit(logits[cal], y[cal])
            p = fusion.predict_proba(logits[test])[:, 1]
            q = fusion.predict_proba(logits[tune])[:, 1]
            precision, recall, thresholds = precision_recall_curve(y[tune], q)
            f = 2 * precision * recall / (precision + recall + 1e-12)
            threshold = float(thresholds[np.argmax(f[:-1])])
            supported = bool(
                y[tune].sum() >= 10
                and average_precision_score(y[tune], q) > 2 * y[tune].mean()
                and brier_score_loss(y[tune], q)
                < np.mean((y[tune] - y[fit].mean()) ** 2)
            )
            other = (
                LogisticRegression(max_iter=200)
                .fit(iv_fit, y[fit])
                .decision_function(iv)
            )
            all_scores = np.column_stack([logits, other])
            combo = (
                LogisticRegression()
                .fit(all_scores[cal], y[cal])
                .decision_function(all_scores[test])
            )

            def weights(m):
                return [float(m.intercept_[0]), *m.coef_[0].tolist()]

            heads[tag] = dict(
                group=group,
                views=list(map(weights, models)),
                fusion=weights(fusion),
                prior=float(y[fit].mean()),
                threshold=threshold,
                supported=supported,
            )
            actual = y[test]
            metrics[tag] = dict(
                positives=int(actual.sum()),
                prior=float(actual.mean()),
                ap=[
                    float(average_precision_score(actual, s))
                    for s in (*logits[test].T, p)
                ],
                iv_ap=float(average_precision_score(actual, other[test])),
                combined_ap=float(average_precision_score(actual, combo)),
                f1=float(f1_score(actual, p >= threshold, zero_division=0)),
                supported=supported,
                brier=float(brier_score_loss(actual, p)),
                baseline_brier=float(np.mean((actual - y[fit].mean()) ** 2)),
            )
            print(tag, flush=True)
    stats = dict(
        split=fingerprint,
        ivec=digest(DATA / "ivec.bz2"),
        counts=[int(m.sum()) for m in (fit, cal, tune, test)],
        skipped=skipped,
        metrics=metrics,
    )
    (DATA / "dna-results.json").write_text(json.dumps(stats, indent=2))
    model = dict(
        version=2,
        split=fingerprint,
        heads=heads,
        encoder=digest(DATA / "msd-musicnn-1.onnx"),
    )
    (DATA / "dna.tmp").write_text(json.dumps(model, allow_nan=False))
    (DATA / "dna.tmp").replace(DATA / "dna.json")
    print(stats["counts"], skipped)


if __name__ == "__main__":
    with threadpool_limits(limits=1):
        train()
