"""Deterministic synthetic reliability audit. No model fitting or downloads."""
import json
import numpy as np
from moodify import dsp


def evaluate(seed):
    rng = np.random.default_rng(seed)
    counts = {}
    def record(task, score, correct, threshold):
        band = "missing" if score is None else "high" if score >= threshold else "low"
        row = counts.setdefault(task + "_" + band, [0, 0])
        row[0] += int(correct)
        row[1] += 1

    for i in range(96):
        root = i % 12
        minor = (i // 12) % 2
        label = dsp.NOTES[root] + (" minor" if minor else " major")
        t = np.arange(16000)/16000
        chord = np.zeros_like(t)
        for step in [0, 4-minor, 7, int(rng.integers(12))]:
            freq = 220*2**((root+step-9+rng.normal(0,.12))/12)
            chord += rng.uniform(.1,1)*np.sin(2*np.pi*freq*t)
        result = dsp.describe(chord.astype("float32"),lambda *_: None)
        for task, guess in [("key",result["key"]),("chord",result["segments"][0]["chord"])]:
            record(task, guess and guess["margin"], guess is not None and guess["label"]==label,.08)
        bpm = 70+i
        env = rng.uniform(0,.2,1200)
        for j,start in enumerate(np.arange(5,1195,6000/bpm)):
            env[round(start)+int(rng.integers(-1,2))] += 1 if j%2==0 else rng.uniform(.1,1)
        rhythm = dsp.rhythm(env,12)
        record("tempo",rhythm["periodicity"],abs((rhythm["bpm"] or 0)-bpm)<=2,.45)
    return counts


def calibration(reference, holdout):
    """Compare Laplace-smoothed bin rates with independent synthetic outcomes."""
    for task in ("tempo", "key", "chord"):
        error = total = 0
        for band in ("low", "high"):
            key = task + "_" + band
            hits, n = reference.get(key, (0, 0))
            correct, count = holdout.get(key, (0, 0))
            if not n or not count:
                continue
            predicted = (hits + 1) / (n + 2)
            error += abs(predicted * count - correct)
            total += count
            yield key, dict(reference_rate=predicted, observed=correct/count, n=count)
        yield task, dict(expected_calibration_error=error/total if total else None, answered=total)


if __name__ == "__main__":
    reference, holdout = evaluate(101), evaluate(404)
    print(json.dumps(dict(reference=reference, holdout=holdout,
                          synthetic_calibration=dict(calibration(reference, holdout))), indent=2))

