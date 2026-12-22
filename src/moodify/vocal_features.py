import numpy as np


def vocal_features(m, v):
    base = np.r_[v, m.mean((0, 1)), m.std((0, 1)), np.diff(m, axis=1).std((0, 1))]
    # Modulation rates capture repeated changes in pitch and articulation.
    centered = m[0] - m[0].mean(0)
    spec = np.abs(np.fft.rfft(centered, axis=0))
    bands = spec.reshape(94, 12, 8).mean(2)
    return np.r_[base, np.log1p(bands[1:46].reshape(9, 5, 12).mean(1)).ravel()]
