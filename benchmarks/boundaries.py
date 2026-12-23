"""One-to-one event evaluation on SALAMI uppercase annotation 1."""

import io, zipfile, json
from pathlib import Path
from scipy.signal import resample_poly
import soundfile as sf
from moodify.journey import structure

root = Path("data/b3")


def match(ref, est, tol):
    ref = sorted(ref)
    est = sorted(est)
    i = j = tp = 0
    while i < len(ref) and j < len(est):
        if abs(ref[i] - est[j]) <= tol:
            tp += 1
            i += 1
            j += 1
        elif ref[i] < est[j]:
            i += 1
        else:
            j += 1
    return tp, len(est), len(ref)


def extract(limit=320, multiscale=False):
    import duckdb
    from moodify.change import changes

    z = zipfile.ZipFile(root / "salami.zip")
    db = duckdb.connect(config={"threads": 1, "memory_limit": "512MB"})
    cur = db.execute(
        "select song_id,start_time,end_time,audio.bytes from read_parquet(?)",
        [str(root / "salami.parquet")],
    )
    rows = []
    while len(rows) < limit and (batch := cur.fetchmany(10)):
        for key, start, end, raw in batch:
            path = f"salami-data-public-master/annotations/{key}/parsed/textfile1_uppercase.txt"
            if path not in z.namelist():
                continue
            bounds = [
                float(line.split()[0])
                for line in z.read(path).decode("utf-8-sig").splitlines()
                if line.strip()
            ]
            if max(bounds) + 1 < end:
                continue
            try:
                a, s = sf.read(io.BytesIO(raw), always_2d=True, dtype="float32")
            except sf.LibsndfileError:
                continue
            if abs(len(a) / s - (end - start)) > 0.1:
                continue
            x = resample_poly(a.mean(1), 16000, s)
            if multiscale:
                extra = dict(features=changes(x, 16000).tolist())
            else:
                f = structure(x)
                extra = dict(pred=f["transitions"], curve=f["novelty_per_second"])
            if len(rows) >= limit:
                break
            rows.append(
                dict(
                    id=key,
                    start=start,
                    ref=[t - start for t in bounds if start + 4 <= t <= end - 4],
                    **extra,
                )
            )
    (root / ("changes.json" if multiscale else "boundaries.json")).write_text(
        json.dumps(rows)
    )
    print(len(rows), len(set(r["id"] for r in rows)))


if __name__ == "__main__":
    import sys

    extract(700, True) if "--changes" in sys.argv else extract()
