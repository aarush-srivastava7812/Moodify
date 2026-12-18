"""Measure CPU latency, alignment, reconstruction and relative stem energy."""
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
import soundfile as sf
import numpy as np
from moodify import analyze

source = Path(sys.argv[1])
audio, rate = sf.read(source,always_2d=True)
for checkpoint in sys.argv[2:]:
    with TemporaryDirectory() as cache:
        start = perf_counter()
        report, folder, _ = analyze(source.read_bytes(),cache=cache,checkpoint=checkpoint)
        print(report["isolation"]["model"],round(perf_counter()-start,2))
        for group in report["isolation"]["groups"]:
            total = np.zeros_like(audio)
            for name in group:
                part, sr = sf.read(folder/name,always_2d=True)
                assert sr == rate and part.shape == audio.shape and np.isfinite(part).all()
                total += part
                print(name,round(float(np.sum(part**2)/np.sum(audio**2)),5))
            print("relative RMS error", np.linalg.norm(audio-total)/np.linalg.norm(audio))
