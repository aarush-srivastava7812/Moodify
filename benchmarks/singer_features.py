import tarfile, io, json, hashlib
import soundfile as sf, numpy as np
from scipy.signal import resample_poly
from pathlib import Path
from moodify import dna
from moodify.vocal_features import vocal_features

folder = Path("data")
session = dna.encoder_session(
    folder / "msd-musicnn-1.onnx",
    json.loads((folder / "dna.json").read_text())["encoder"],
)
labels = "belt breathy inhaled lip_trill spoken straight trill trillo vibrato vocal_fry".split()
rows = []
batch = []
features = []


def flush():
    if not batch:
        return
    v = session.run(["embeddings"], {"melspectrogram": np.concatenate(batch)})[0]
    features.extend(vocal_features(m, z) for m, z in zip(batch, v))
    batch.clear()


for p in sorted(folder.glob("vs*.tar")):
    with tarfile.open(p) as t:
        for member in t:
            if member.name.endswith((".wav", ".flac")):
                raw = t.extractfile(member).read()
            elif member.name.endswith(".json"):
                r = json.load(t.extractfile(member))
                meta = r["metadata"]
                label = meta["targets"]["technique"].replace("vibrado", "vibrato")
                if label not in labels:
                    continue
                assert hashlib.sha256(raw).hexdigest() == r["audio"]["sha256"]
                a, sr = sf.read(io.BytesIO(raw), dtype="float32", always_2d=True)
                if len(a) < 2.95 * sr:
                    continue
                i = max(0, (len(a) - 3 * sr) // 2)
                x = resample_poly(a[i : i + 3 * sr].mean(1), 16000, sr)
                batch.append(dna.patches(x))
                rows.append(
                    (
                        meta["singer"],
                        label.replace("_", " "),
                        r["split"],
                        r["audio"]["sha256"],
                    )
                )
                if len(batch) == 4:
                    flush()
    print(p, len(rows), flush=True)
flush()
np.savez(folder / "singers.npz", X=features, rows=rows)
