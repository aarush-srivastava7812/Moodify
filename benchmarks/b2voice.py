"""Exploratory clip-level technique evaluation. Never use these weights on a full mix."""

import io, json, duckdb
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report, accuracy_score
from moodify import dna
from threadpoolctl import threadpool_limits

folder = Path("data")
session = dna.encoder_session(
    folder / "msd-musicnn-1.onnx",
    json.loads((folder / "dna.json").read_text())["encoder"],
)
X = []
Y = []
for raw, label in duckdb.sql(
    "select audio.bytes,label from read_parquet('data/b2voice.parquet') order by file"
).fetchall():
    a, sr = sf.read(io.BytesIO(raw), dtype="float32", always_2d=True)
    m = dna.patches(resample_poly(a.mean(1), 16000, sr))
    v = session.run(["embeddings"], {"melspectrogram": m})[0].mean(0)
    X.append(np.r_[v, m.mean((0, 1)), m.std((0, 1)), np.diff(m, axis=1).std((0, 1))])
    Y.append(label)
x = np.array(X)
y = np.array(Y)
with threadpool_limits(limits=1):
    for name, data in [
        ("encoder", x[:, :200]),
        ("spectral", x[:, 200:]),
        ("combined", x),
    ]:
        model = make_pipeline(
            StandardScaler(), LogisticRegression(C=0.05, max_iter=500)
        )
        pred = cross_val_predict(
            model, data, y, cv=StratifiedKFold(2, shuffle=True, random_state=819)
        )
        report = classification_report(y, pred, output_dict=True, zero_division=0)
        (folder / ("voice-" + name + ".json")).write_text(json.dumps(report))
        print(name, report["accuracy"], report["macro avg"]["f1-score"])
    print(
        {k: round(v["f1-score"], 2) for k, v in report.items() if isinstance(v, dict)}
    )
    model.fit(x, y)
    scale, clf = model.steps[0][1], model.steps[1][1]
    w = clf.coef_ / scale.scale_
    (folder / "voice-technique.json").write_text(
        json.dumps(
            dict(
                labels=clf.classes_.tolist(),
                w=w.tolist(),
                b=(clf.intercept_ - w @ scale.mean_).tolist(),
                f1={k: report[k]["f1-score"] for k in clf.classes_},
            )
        )
    )
