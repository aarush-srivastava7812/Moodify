"""Optional CPU HTDemucs. Only accept the pinned upstream checkpoint."""
import hashlib
import io
from pathlib import Path
from math import gcd
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

SHA = "8726e21a993978c7ba086d3872e7608d7d5bfca646ca4aca459ffda844faa8b4"
FILES = ["drums.wav", "bass.wav", "other.wav", "vocals.wav"]


SIX = "34c22ccb381c6f9fdbf324f04e1e2fe21aaaf293f5ded163a162697ff9a02ddd"
EXTRA = ["guitar.wav","piano.wav"]


def identify(path):
    with Path(path).open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if digest not in (SHA, SIX):
        raise ValueError("Unknown checkpoint")
    return digest


def isolate(audio, rate, folder, checkpoint, progress, digest):
    import torch
    from demucs.apply import apply_model
    from demucs.states import load_model

    data = checkpoint.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Unexpected HTDemucs checkpoint")
    model = load_model(torch.load(io.BytesIO(data), map_location="cpu", weights_only=False), strict=True).eval()
    del data
    names = [name+".wav" for name in model.sources]
    if set(names) != set(FILES + (EXTRA if digest == SIX else [])):
        raise ValueError("Unexpected sources")
    factor = gcd(rate, model.samplerate)
    up, down = model.samplerate//factor, rate//factor
    x = resample_poly(audio, up, down, axis=0)
    mix = torch.from_numpy(x.T).expand(2,-1).contiguous()
    mean, scale = mix.mean(), mix.std().clamp_min(1e-8)
    progress("isolation", 0)
    windows = max(1, int(np.ceil(mix.shape[-1]/int(model.segment*model.samplerate*.75))))
    completed = 0
    def advance(*_):
        nonlocal completed
        completed += 1
        progress("isolation", min(.85, .85*completed/windows))
    model.register_forward_hook(advance)
    with torch.inference_mode():
        stems = apply_model(model, ((mix-mean)/scale)[None], shifts=0, overlap=.25, device="cpu")[0]
    for i, name in enumerate(names):
        y = stems[i].numpy().T * scale.item() + mean.item()/len(names)
        if audio.shape[1] == 1:
            y = y.mean(axis=1,keepdims=True)
        y = resample_poly(y, down, up, axis=0)[:len(audio)]
        if not np.isfinite(y).all():
            raise ValueError("Nonfinite stem")
        sf.write(folder/name, y, rate, subtype="FLOAT")
        progress("isolation", .85+.15*(i+1)/len(names))
    return names

