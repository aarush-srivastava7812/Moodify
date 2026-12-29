"""Find candidate returns of a marked passage within a local recording."""
import argparse
import json
from pathlib import Path
import shutil
import tempfile
import wave

import numpy as np

from impact_probe import QUIET_POWER
from return_audit import audit, extract
from impact_trial import decode, DEMUXERS, fingerprint


def search(features, seconds, length):
    hop, power, _, pitch = features
    if not 0 <= seconds < len(power) * hop or not 1 <= length <= 30:
        raise ValueError("Choose a time inside the recording and a length from 1 to 30 seconds.")
    start = round(seconds / hop)
    width = round(length / hop)
    end = start + width
    if end > len(power):
        raise ValueError("The query extends beyond the complete analysis frames.")

    total = pitch.sum(axis=1)
    active = (power > QUIET_POWER) & (total > 0)
    profile = np.sqrt(pitch / np.maximum(total[:, None], 1e-20))
    profile[~active] = 0
    query = profile[start:end]
    if active[start:end].mean() < 0.7:
        raise ValueError("Insufficient active audio in the marked passage.")

    offsets = np.arange(len(power) - width + 1)
    eligible = (offsets + width <= start) | (offsets >= end)
    coverage = np.zeros(len(offsets))
    for index in range(width):
        coverage += active[index:index + len(offsets)] & active[start + index]
    coverage /= width
    eligible &= coverage >= 0.7

    def rank(scores):
        selected = []
        for index in np.argsort(-scores.max(axis=0), kind="stable"):
            if not eligible[index] or any(abs(index - other) < width for other in selected):
                continue
            if scores[:, index].max() <= 0:
                break
            selected.append(int(index))
            if len(selected) == 3:
                break
        return [
            dict(seconds=round(index * hop, 6), score=round(float(scores[:, index].max()), 5),
                 shift=int(scores[:, index].argmax()), coverage=round(float(coverage[index]), 3))
            for index in selected
        ]

    scores = np.zeros((12, len(offsets)))
    for shift in range(12):
        for index, frame in enumerate(np.roll(query, shift, axis=1)):
            scores[shift] += (profile[index:index + len(offsets)] * frame).sum(axis=1) / width
    return dict(start=round(start * hop, 6), end=round(end * hop, 6), frame_seconds=hop,
                fixed=rank(scores[:1]), transposed=rank(scores))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recording", type=Path)
    parser.add_argument("--at", type=float, required=True)
    parser.add_argument("--length", type=float, default=5)
    parser.add_argument("--cache", type=Path, help="Optional local feature cache directory")
    parser.add_argument("--audit", action="store_true", help="Include multi-scale CPU comparisons")
    parser.add_argument("--minimum", type=float, help="Exploratory review cutoff for --audit")
    args = parser.parse_args()
    if args.minimum is not None and (not args.audit or not 0 <= args.minimum <= 1):
        parser.error("--minimum requires --audit and a value between zero and one")
    try:
        path = args.recording.resolve(strict=True)
        if not path.is_file() or path.drive.startswith("\\\\"):
            raise ValueError("Choose a local audio file.")
        with tempfile.TemporaryDirectory() as folder:
            wav = path
            if path.suffix.lower() != ".wav":
                decoder = shutil.which("ffmpeg")
                if not decoder or path.suffix.lower() not in DEMUXERS:
                    raise ValueError("Use a supported recording and install FFmpeg for compressed audio.")
                wav = Path(folder) / "source.wav"
                decode(path, wav, decoder)
            features, clock = extract(wav, args.cache)
            result = search(features, args.at, args.length)
            if args.audit:
                minimum = 0.6 if args.minimum is None else args.minimum
                result["audit"] = audit(features, clock, result, minimum)
        result.update(recording=path.name, source_sha256=fingerprint(path))
        print(json.dumps(result, indent=2, allow_nan=False))
    except (OSError, EOFError, wave.Error, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
