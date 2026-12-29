"""R0-B development fixture. Only the generator knows the source relationships."""
from pathlib import Path
import tempfile
import wave

import numpy as np


def fixture(path, rate, stereo=False):
    # Independent noise realizations under the same moving filter envelope.
    rng = np.random.default_rng(918)
    size = rate // 5
    time = np.arange(size) / rate
    pattern = rng.uniform(350, 1300, 20)
    backing = rng.uniform(180, 330, 20)

    def noise(centres):
        blocks = []
        for centre in centres:
            frequencies = centre + rng.normal(0, 7, 8)
            phases = rng.uniform(0, 2 * np.pi, 8)
            block = np.sin(2 * np.pi * frequencies[:, None] * time + phases[:, None])
            blocks.append(block.mean(axis=0) * np.hanning(size))
        return np.concatenate(blocks)

    bed = noise(backing)
    audio = np.zeros(40 * rate)
    events = {
        2: noise(pattern) + 0.4 * bed,
        8: noise(pattern * 2 ** (3 / 12)),
        14: noise(pattern) + 1.2 * noise(backing[::-1]),
        20: noise(pattern[::-1]) + 0.4 * bed,
        26: noise(rng.permutation(pattern)),
        32: noise(rng.uniform(400, 1500, 20)),
    }
    for second, event in events.items():
        audio[second * rate:(second + 4) * rate] = event
    if stereo:
        audio = np.column_stack((audio, -audio))
    with wave.open(str(path), "wb") as output:
        output.setparams((2 if stereo else 1, 2, rate, 0, "NONE", ""))
        output.writeframes((audio * 12000).astype("<i2").tobytes())


def check():
    from find_returns import search
    from return_audit import audit, extract

    with tempfile.TemporaryDirectory() as folder:
        cache = Path(folder) / "cache"
        source = Path(folder) / "control.wav"
        for rate, stereo in [(44100, False), (48000, True)]:
            fixture(source, rate, stereo)
            features, clock = extract(source, cache)
            for frame in (0, 1, rate * 20, clock["frames"] - 1):
                assert round(frame / rate * rate) == frame
            cached, _ = extract(source, cache)
            assert all(np.array_equal(x, y) for x, y in zip(features, cached))
            positive = audit(features, clock, search(features, 2, 4), 0.6)
            empty = audit(features, clock, search(features, 32, 4), 0.6)
            assert positive["query_frames"] == [2 * rate, 6 * rate]
            assert positive["review_ranks"] == [1, 2], positive
            assert [(c["seconds"], c["shift"]) for c in positive["candidates"][:2]] == [(8, 3), (14, 0)]
            assert empty["review_ranks"] == [], empty
            print(rate, positive["review_ranks"], empty["review_ranks"])
        entries = list(cache.glob("*.npz"))
        assert len(entries) == 2
        for entry in entries:
            entry.write_bytes(b"partial")
        recovered, _ = extract(source, cache)
        assert all(np.array_equal(x, y) for x, y in zip(features, recovered))
        source.write_bytes(source.read_bytes()[:-20])
        try:
            extract(source, cache)
        except ValueError:
            pass
        else:
            raise AssertionError("Truncated input accepted")


if __name__ == "__main__":
    check()
