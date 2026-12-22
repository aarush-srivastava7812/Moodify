import numpy as np, json, sys, time
from pathlib import Path
from moodify import dna, effnet, decode
from scipy.signal import resample_poly

folder = Path("data")
root = folder / sys.argv[1]
items = json.loads((root / "catalog.json").read_text())
encoder, _ = effnet.load(folder / "discogs-effnet-bs64-1.pb")
head, labels = effnet.load(folder / "mtg_jamendo_instrument-discogs-effnet-1.pb")
session = dna.encoder_session(
    folder / "msd-musicnn-1.onnx",
    json.loads((folder / "dna.json").read_text())["encoder"],
)
for repeat in range(40):
    for k in items:
        f = root / (k + ".mp3")
        out = f.with_suffix(".npz")
        if out.exists() or not f.exists():
            continue
        import soundfile as sf

        a, sr = sf.read(f, dtype="float32", always_2d=True)
        if abs(len(a) / sr - items[k]["duration_s"]) > 4:
            continue
        frames = dna.patches(resample_poly(a.mean(1), 16000, sr))
        b = np.zeros((64, 128, 96), np.float32)
        b[: len(frames)] = frames[:, :128]
        z = encoder([b])[1][: len(frames)].copy()
        inst = head([z])[0].copy()
        v = session.run(["embeddings"], {"melspectrogram": frames})[0]
        e = dna.emotions(v, folder)["axes"]
        np.savez(
            out, inst=inst, emotion=[e[t]["estimate"] for t in ("valence", "arousal")]
        )
        print(k, flush=True)
    if len(list(root.glob("*.npz"))) == len(items):
        break
    time.sleep(5)
