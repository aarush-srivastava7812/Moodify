import io, csv, zipfile, json, duckdb, sys, random, time
import numpy as np, soundfile as sf
from scipy.signal import resample_poly
from pathlib import Path
from moodify import dna, effnet

root = Path("data")
z = zipfile.ZipFile(root / "fma_metadata.zip")
meta = {
    r[0].zfill(6): (r[21], r[40] or "unspecified")
    for r in csv.reader(
        io.TextIOWrapper(z.open("fma_metadata/tracks.csv"), encoding="utf8")
    )
    if r[0].isdigit() and r[21]
}


def artist(k):
    return meta[k.split("_")[0]][0]


def ids(part):
    return [
        k
        for k, in duckdb.read_parquet(str(root / ("openmic-" + part + ".parquet")))
        .select("filename")
        .fetchall()
        if k.split("_")[0] in meta
    ]


used = {artist(k) for k in json.loads((root / "openmic-features.json").read_text())}
duckdb.execute("set threads=2")
duckdb.execute("set memory_limit='768MB'")
test = [k for k in ids("test") if artist(k) not in used]
random.Random(527).shuffle(test)
test = test[:800]
blocked = set(map(artist, test))
encoder, _ = effnet.load(root / "discogs-effnet-bs64-1.pb")
head, labels = effnet.load(root / "mtg_jamendo_instrument-discogs-effnet-1.pb")
for part in ["test", "train"]:
    if part == "train":
        while (root / "openmic-train.parquet").stat().st_size < 1785331179:
            time.sleep(3)
        keys = [k for k in ids("train") if artist(k) not in blocked]
        random.Random(527).shuffle(keys)
        keys = keys[:3000]
    else:
        keys = test
    out = root / ("om-" + part + ".npz")
    if out.exists():
        continue
    wanted = set(keys)
    recs = []
    vectors = []
    base = []

    def flush():
        batch = np.zeros((64, 128, 96), np.float32)
        for i, row in enumerate(current):
            batch[3 * i : 3 * i + 3] = row
        z = encoder([batch])[1][: 3 * len(current)].copy()
        vectors.extend(z.reshape(-1, 3, 1280).mean(1))
        base.extend(head([z])[0].reshape(-1, 3, len(labels)).mean(1))
        current.clear()

    current = []
    cur = duckdb.execute(
        'select filename,"true",mask,mp3_bytes from read_parquet(?)',
        [str(root / ("openmic-" + part + ".parquet"))],
    )
    while rows := cur.fetchmany(64):
        for k, y, mask, raw in rows:
            if k not in wanted:
                continue
            a, sr = sf.read(io.BytesIO(raw), dtype="float32", always_2d=True)
            x = resample_poly(a.mean(1), 16000, sr)
            frames = dna.patches(x)
            if len(frames) != 3:
                continue
            current.append(frames[:, :128])
            recs.append((k, artist(k), meta[k.split("_")[0]][1], y, mask))
            if len(current) == 21:
                flush()
            if len(recs) % 250 == 0:
                print(part, len(recs), flush=True)
    if current:
        flush()
    k, a, g, y, m = zip(*recs)
    np.savez(out, ids=k, artists=a, genre=g, y=y, mask=m, X=vectors, base=base)
    print(part, len(k), len(set(a)), flush=True)
