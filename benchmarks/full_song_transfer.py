"""Compare two instrument rankings on the same publisher tracks and vocabulary."""

from pathlib import Path
import json, re
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly
from moodify import effnet, models


def run():
    root = Path("data/b2confirm")
    items = json.loads((root / "catalog.json").read_text())
    keys = json.loads(Path("benchmarks/b2split.json").read_text())["b2confirm"]
    folder = Path("data")
    old = json.loads((folder / "instrument-ranker.json").read_text())
    encoder, _ = effnet.load(folder / "discogs-effnet-bs64-1.pb")
    head, names = effnet.load(folder / "mtg_jamendo_instrument-discogs-effnet-1.pb")
    assert names == old["labels"]
    with np.load(folder / "om-head.npz") as f:
        om = dict(f)
    shared = set(names) & set(om["classes"])
    counts = np.zeros(3, int)
    for k in keys:
        a, s = sf.read(root / (k + ".mp3"), dtype="float32", always_2d=True)
        frames = models.patches(resample_poly(a.mean(1), 16000, s))
        batch = np.zeros((64, 128, 96), np.float32)
        batch[: len(frames)] = frames[:, :128]
        z = encoder([batch])[1][: len(frames)].copy()
        base = head([z])[0].mean(0)
        prior = base + np.array(old["w"]) @ np.log(base + 0.001) + old["b"]
        current = om["w"] @ z.mean(0) + om["b"]
        terms = {
            re.sub("[^a-z]", "", t.lower()) for t in items[k]["instruments"].split(",")
        }
        truth = {t for t in shared if t in terms or t + "s" in terms}

        def hits(labels, scores):
            top = [labels[i] for i in np.argsort(-scores) if labels[i] in shared][:5]
            return len(truth.intersection(top))

        counts += [hits(names, prior), hits(om["classes"], current), len(truth)]
    print(len(keys), len(shared), counts)


if __name__ == "__main__":
    run()
