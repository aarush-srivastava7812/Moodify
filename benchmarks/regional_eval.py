import duckdb, io, hashlib, json
import soundfile as sf, numpy as np
from moodify import effnet, dna
from scipy.signal import resample_poly
from pathlib import Path
from scipy.special import expit

root = Path("data")
encoder, _ = effnet.load(root / "discogs-effnet-bs64-1.pb")
with np.load(root / "om-head.npz") as f:
    head = dict(f)
rows = []
seen = set()
for part in ["saraga", "clean"]:
    for meta, raw in (
        duckdb.read_parquet(str(root / "b3" / (part + ".parquet")))
        .select("metadata,audio.bytes")
        .fetchall()
    ):
        a, sr = sf.read(io.BytesIO(raw), always_2d=True, dtype="float32")
        key = hashlib.sha256(a.tobytes()).hexdigest()
        if key in seen:
            continue
        seen.add(key)
        m = dna.patches(resample_poly(a.mean(1), 16000, sr))
        batch = np.zeros((64, 128, 96), np.float32)
        batch[: len(m)] = m[:, :128]
        z = encoder([batch])[1][: len(m)].copy()
        i = head["classes"].tolist().index("flute")
        p = expit(z.mean(0) @ head["w"][i] + head["b"][i])
        rows.append(
            dict(
                part=part,
                key=key,
                flute="Flute" in meta,
                score=float(p),
                hit=bool(p >= head["thresholds"][i]),
            )
        )
Path("data/b3/regional.json").write_text(json.dumps(rows))
for flag in [True, False]:
    print(
        flag,
        sum(row["flute"] == flag for row in rows),
        sum(row["hit"] for row in rows if row["flute"] == flag),
    )
