"""Local spectral change at several temporal scales."""

import numpy as np


def changes(x, rate):
    # 250 ms frames. Eight seconds of context on either side when available.
    frames = np.pad(x, (0, (-len(x)) % (rate // 4))).reshape(-1, rate // 4)
    power = np.abs(np.fft.rfft(frames * np.hanning(frames.shape[1]))) ** 2
    bins = np.unique(np.geomspace(10, power.shape[1] - 1, 65).astype(int))
    bands = np.log1p(np.add.reduceat(power, bins, axis=1)[:, :-1])
    out = []
    for i in range(0, len(bands), 4):
        contrasts = []
        for n in [4, 12, 24, 32]:
            a = bands[max(0, i - n) : i]
            b = bands[i : i + n]
            if not len(a):
                contrasts.append(0.0)
                continue
            delta = np.linalg.norm(a.mean(0) - b.mean(0))
            scale = np.linalg.norm(a.std(0)) + np.linalg.norm(b.std(0))
            contrasts.append(delta / (scale + 2))
        out.append(contrasts)
    return np.asarray(out)
