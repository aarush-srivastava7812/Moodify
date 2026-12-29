"""R1 development checks. File order is source march, two other bands, jazz, restoration, opera."""
import argparse
import json
from pathlib import Path

import shutil
import tempfile
import wave

import numpy as np

from impact_trial import decode, save_new_report
from search_pool import compare, read_track


def waveform_offsets(original, restoration, length):
    """Check transfer timing using sample amplitudes independently of pitch profiles."""
    audio = []
    with tempfile.TemporaryDirectory() as folder:
        for index, path in enumerate((original, restoration)):
            pcm = Path(folder) / f"{index}.wav"
            decode(path.resolve(), pcm, shutil.which("ffmpeg"))
            with wave.open(str(pcm), "rb") as stream:
                rate = stream.getframerate()
                samples = np.frombuffer(stream.readframes(stream.getnframes()), "<i2")
                mono = samples.reshape(-1, stream.getnchannels()).mean(axis=1)
                if rate % 1000 == 0:
                    block = rate // 1000
                else:
                    block = rate // 100
                envelope = np.abs(mono[:len(mono)//block*block].reshape(-1, block)).mean(axis=1)
                audio.append((rate // block, envelope))
    (fps, reference), (other, target) = audio
    if fps != other:
        raise ValueError("Transfer envelope clocks differ")
    marks = {}
    for second in range(10, 171, 20):
        window = reference[second*fps:(second+length)*fps]
        pool = target[(second-1)*fps:(second+length+1)*fps]
        scores = np.correlate(pool, window - window.mean(), "valid")
        marks[second] = (int(scores.argmax()) - fps) / fps
    return marks


def evaluate(paths, cache, length):
    march, navy, marine, jazz, restored, opera = [read_track(p, cache) for p in paths]
    offsets = waveform_offsets(paths[3], paths[4], length)
    trials = [
        ("transfer", jazz, [restored, navy, opera], [restored]),
        ("bands", march, [navy, marine, jazz, opera], [navy, marine]),
        ("other_works", march, [jazz, opera], []),
    ]
    rows = []
    for group, source, pool, expected in trials:
        for at in range(10, 171, 20):
            report = compare(source, pool, at, length)
            if group == "transfer":
                report["envelope_offset_seconds"] = offsets[at]
            if group == "bands":
                for method, ranking in report["rankings"].items():
                    if not ranking:
                        continue
                    top = ranking[0]
                    reverse_source = next(t for t in pool if t["identity"] == top["identity"])
                    reverse = compare(reverse_source, [source], top["seconds"], length)
                    back = reverse["rankings"][method]
                    top["reverse_seconds"] = back[0]["seconds"] if back else None
            rows.append(dict(group=group, seconds=at, report=report))
        for method in ("fixed", "tonal", "attack", "combined"):
            hits = 0
            scores = []
            for row in rows[-9:]:
                ranked = row["report"]["rankings"][method]
                if not ranked:
                    continue
                top = ranked[0]
                scores.append(top["score"])
                if top["identity"] in {t["identity"] for t in expected}:
                    hits += group != "transfer" or abs(top["seconds"] - row["seconds"] - offsets[row["seconds"]]) <= 0.40000001
            print(group, method, hits if expected else "-", min(scores, default=None), max(scores, default=None))
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tracks", type=Path, nargs=6)
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--length", type=int, default=5, choices=(2, 4, 5, 8, 16))
    args = parser.parse_args()
    data = evaluate(args.tracks, args.cache, args.length)
    save_new_report(args.out, data)
