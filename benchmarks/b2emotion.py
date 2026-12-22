import httpx, tarfile, io, json, hashlib
from pathlib import Path
import soundfile as sf
from moodify import dna
from scipy.signal import resample_poly

folder = Path("data")
session = dna.encoder_session(
    folder / "msd-musicnn-1.onnx",
    json.loads((folder / "dna.json").read_text())["encoder"],
)
import sys

shard = int(sys.argv[1]) if len(sys.argv) > 1 else 0
url = f"https://huggingface.co/datasets/ltuncay/chime-deam/resolve/main/data/unspecified/shard-{shard:06d}.tar"


class Reader:
    def read(self, n):
        return next(chunks, b"")


rows = []
with httpx.stream(
    "GET",
    url,
    headers={"Range": "bytes=0-599999999"},
    follow_redirects=True,
    timeout=90,
) as r:
    r.raise_for_status()
    chunks = r.iter_bytes(10240)
    with tarfile.open(fileobj=Reader(), mode="r|") as tar:
        for member in tar:
            if member.name.endswith((".wav", ".flac")):
                raw = tar.extractfile(member).read()
            elif member.name.endswith(".json"):
                info = json.load(tar.extractfile(member))
                assert hashlib.sha256(raw).hexdigest() == info["audio"]["sha256"]
                a, s = sf.read(io.BytesIO(raw), always_2d=True, dtype="float32")
                x = dna.patches(resample_poly(a.mean(1), 16000, s))
                import numpy as np

                v = np.concatenate(
                    [
                        session.run(["embeddings"], {"melspectrogram": x[i : i + 4]})[0]
                        for i in range(0, len(x), 4)
                    ]
                )
                t = info["metadata"]["targets"]
                row = dict(
                    id=info["key"],
                    truth={k: y for k, y in t.items() if k != "dynamic"},
                    pred=dna.emotions(v, folder)["axes"],
                )
                for axis in row["pred"].values():
                    axis["estimate"] = axis.get("raw_mean", axis["estimate"])
                rows.append(row)
                (
                    folder
                    / (f"deam-check-{shard}.json" if shard else "deam-check.json")
                ).write_text(json.dumps(rows))
                print(row["truth"] if len(rows) == 1 else len(rows), flush=True)
                if len(rows) >= 32:
                    break
