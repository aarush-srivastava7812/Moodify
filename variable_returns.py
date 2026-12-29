"""Variable-duration passage retrieval with a separate review decision."""
import argparse
import json
from pathlib import Path
import wave

import numpy as np

from return_audit import rescale
from search_pool import align, correlate, read_track

RATIOS = (0.5, 0.67, 0.8, 1, 1.25, 1.5, 2)


def proposals(query, track, width):
    target = track["tone"]
    if width > len(target):
        return
    model = rescale(query, width)
    active = np.linalg.norm(model, axis=1) > 0
    coverage = np.correlate(track["active"].astype(float), active.astype(float), "valid") / width
    # Subtract the mean profile so a shared static chord alone gives little evidence.
    centered = model - model.mean(axis=0)
    norm = np.linalg.norm(centered)
    if norm < 1e-6:
        return
    sums = np.vstack((np.zeros(12), target.cumsum(axis=0)))
    means = (sums[width:] - sums[:-width]) / width
    energy = np.r_[0, np.cumsum((target ** 2).sum(axis=1))]
    variance = energy[width:] - energy[:-width] - width * (means ** 2).sum(axis=1)
    scale = norm * np.sqrt(np.maximum(variance, 1e-12))
    valid = (coverage >= 0.7) & (variance > 1e-8)
    if not valid.any():
        return
    scores = []
    for shift in range(12):
        motion = correlate(np.roll(centered, shift, axis=1), target) / scale
        raw = correlate(np.roll(model, shift, axis=1), target) / width
        scores.append((raw + np.clip(motion, -1, 1)) / 2)
    scores = np.array(scores)
    for index in np.flatnonzero(valid):
        shift = int(scores[:, index].argmax())
        yield (float(scores[shift, index]), track["identity"], int(index), width, shift,
               float(coverage[index]))


def classify(results, cutoff):
    if cutoff is None:
        return "unrated"
    if not results or results[0]["score"] < cutoff:
        return "abstain"
    if len(results) > 1 and round(results[0]["score"] - results[1]["score"], 6) <= 0.005:
        return "ambiguous"
    return "review"


def retrieve(source, targets, at, length, cutoff=None, ratios=RATIOS):
    hop = source["hop"]
    if not 1 <= length <= 30 or not 0 <= at < len(source["tone"]) * hop:
        raise ValueError("Invalid passage")
    if cutoff is not None and not 0 <= cutoff <= 1:
        raise ValueError("Review cutoff must be between zero and one")
    start = round(at / hop)
    stop = start + round(length / hop)
    if stop > len(source["tone"]) or source["active"][start:stop].mean() < 0.7:
        raise ValueError("Insufficient active query frames")
    query = source["tone"][start:stop]
    pool = {track["identity"]: track for track in targets}
    if not pool or len(pool) != len(targets) or source["identity"] in pool:
        raise ValueError("Provide distinct source and target recordings")
    ranked = []
    for track in targets:
        widths = {int(len(query) * hop * ratio / track["hop"] + 0.5) for ratio in ratios}
        # Include intermediate durations near the original tempo.
        nominal = len(query) * hop / track["hop"]
        widths.update(range(round(0.8 * nominal), round(1.25 * nominal) + 1,
                            max(1, round(nominal / 25))))
        for width in sorted(widths):
            ranked.extend(proposals(query, track, width))
    results = []
    for score, identity, index, width, shift, coverage in sorted(ranked, reverse=True):
        track = pool[identity]
        step = track["clock"]["hop_frames"]
        first, last = index * step, (index + width) * step
        if any(r["identity"] == identity and first < r["frames"][1] and last > r["frames"][0]
               for r in results):
            continue
        margin = round(width / 4)
        left = max(0, index - margin)
        window = track["tone"][left:index + width + margin]
        path = align(np.roll(query, shift, axis=1), window)
        aligned = [(left + x) * step for x in path["target"]] if path else None
        results.append(dict(recording=track["name"], identity=identity, shift=shift,
                            frames=[first, last], rate=track["clock"]["rate"],
                            seconds=round(index * track["hop"], 6), duration=round(width * track["hop"], 6),
                            score=round(score, 6), coverage=round(coverage, 4), aligned_frames=aligned))
        if len(results) == 3:
            break
    decision = classify(results, cutoff)
    return dict(source=source["identity"], rate=source["clock"]["rate"],
                query_frames=[start * source["clock"]["hop_frames"], stop * source["clock"]["hop_frames"]],
                cutoff=cutoff, decision=decision, candidates=results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("targets", nargs="+", type=Path)
    parser.add_argument("--at", type=float, required=True)
    parser.add_argument("--length", type=float, default=5)
    parser.add_argument("--cutoff", type=float, help="Optional review threshold. Pilot value 0.75 for five seconds.")
    parser.add_argument("--cache", type=Path)
    args = parser.parse_args()
    try:
        source = read_track(args.source, args.cache)
        targets = [read_track(path, args.cache) for path in args.targets]
        print(json.dumps(retrieve(source, targets, args.at, args.length, args.cutoff),
                         indent=2, allow_nan=False))
    except (ValueError, OSError, EOFError, wave.Error) as error:
        parser.error(str(error))
