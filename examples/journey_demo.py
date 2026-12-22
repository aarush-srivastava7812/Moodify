"""Offline smoke test with a known A-B-A phrase. No downloads or weights."""

import io
import numpy as np
import soundfile as sf
from moodify.journey import analyze, RATE

t = np.arange(RATE) / RATE
phrase = np.concatenate(
    [0.4 * np.sin(2 * np.pi * hz * t) for hz in [220, 440, 550, 660] * 3]
)
bridge = 0.4 * np.sin(2 * np.pi * 1800 * np.arange(12 * RATE) / RATE)
buf = io.BytesIO()
sf.write(buf, np.r_[phrase, bridge, phrase], RATE, format="WAV")
report, _ = analyze(buf.getvalue())
print("Transitions (seconds)", report["transitions"])
print("Repeated phrases", report["hook_candidates"])
assert any(abs(t - 12) <= 1 for t in report["transitions"])
assert any(r["repeat_s"] - r["start_s"] == 24 for r in report["hook_candidates"])
assert not any(12 <= r["start_s"] < 18 for r in report["hook_candidates"])
