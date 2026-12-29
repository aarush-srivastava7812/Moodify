"""Search local recordings for a passage, retaining unverified candidates."""
import argparse
import json
from pathlib import Path
import shutil
import tempfile
import wave

import numpy as np

from impact_probe import QUIET_POWER
from impact_trial import DEMUXERS, decode, fingerprint
from return_audit import extract, normalize


def read_track(path, cache):
    path = path.resolve(strict=True)
    if not path.is_file() or path.drive.startswith("\\\\"):
        raise ValueError("Expected a local recording")
    with tempfile.TemporaryDirectory() as directory:
        wav = path
        if path.suffix.lower() != ".wav":
            decoder = shutil.which("ffmpeg")
            if not decoder or path.suffix.lower() not in DEMUXERS:
                raise ValueError("Unsupported input or missing FFmpeg")
            wav = Path(directory) / "decoded.wav"
            decode(path, wav, decoder)
        features, clock = extract(wav, cache)
        identity = fingerprint(wav)
    hop, power, bands, pitches = features
    active = (power > QUIET_POWER) & (pitches.sum(axis=1) > 0)
    tone = normalize(np.sqrt(pitches))
    tone[~active] = 0
    levels = np.sqrt(bands)
    attacks = np.maximum(0, np.diff(levels, axis=0, prepend=levels[:1]))
    return dict(name=path.name, identity=identity, clock=clock, hop=hop, active=active,
                tone=tone, attacks=attacks)


def align(query, target, local=False):
    """Free target endpoints, steps (1,1), (1,2), (2,1). Local paths may restart."""
    similarity = query @ target.T
    rows, cols = similarity.shape
    scores = np.full((rows + 1, cols + 1), -np.inf)
    scores[0] = 0
    previous = {}
    resets = set()
    for i in range(1, rows + 1):
        for j in range(1, cols + 1):
            reward = similarity[i-1, j-1] - 0.65
            choices = [(scores[i-1, j-1] + reward, i-1, j-1)]
            if j >= 2:
                choices.append((scores[i-1, j-2] + reward - 0.05, i-1, j-2))
            if i >= 2:
                extra = similarity[i-2, j-1] - 0.65
                choices.append((scores[i-2, j-1] + extra + reward - 0.05, i-2, j-1))
            if local:
                if reward >= max(choices)[0]:
                    resets.add((i, j))
                    previous[i, j] = i-1, j-1
                    scores[i, j] = reward
                    continue
            value, a, b = max(choices)
            scores[i, j] = value
            previous[i, j] = a, b
    if local:
        i, j = map(int, np.unravel_index(scores.argmax(), scores.shape))
    else:
        i, j = rows, int(scores[-1].argmax())
    total = float(scores[i, j])
    if not np.isfinite(total) or (local and total <= 0):
        return None
    end, stop = i, j
    while (i, j) in previous:
        a, b = previous[i, j]
        restart = (i, j) in resets
        i, j = a, b
        if restart:
            break
    return dict(query=[i, end], target=[j, stop], coverage=round((end-i)/rows, 4),
                score=round(0.65 + total/(end-i), 5))


def correlate(source, target):
    return sum(np.correlate(x, y, mode="valid") for x, y in zip(target.T, source.T))


def shortlist(query, target):
    width = len(query["tone"])
    size = len(target["tone"])
    if size < width:
        return []
    active = target["active"].astype(float)
    usable = np.correlate(active, query["active"].astype(float), "valid") >= 0.7 * width
    tones = np.array([correlate(np.roll(query["tone"], shift, axis=1), target["tone"])
                      for shift in range(12)]) / width
    energy = np.r_[0, np.cumsum((target["attacks"] ** 2).sum(axis=1))]
    scale = np.linalg.norm(query["attacks"]) * np.sqrt(np.maximum(0, energy[width:] - energy[:-width]))
    rhythm = correlate(query["attacks"], target["attacks"]) / np.maximum(scale, 1e-15)
    best = tones.max(axis=0)
    views = dict(fixed=tones[0], tonal=best, attack=rhythm, combined=(best + rhythm) / 2)
    hits = []
    for method, values in views.items():
        chosen = []
        for pos in np.argsort(-values, kind="stable"):
            if len(chosen) == 3 or values[pos] <= 0:
                break
            if not usable[pos] or any(abs(pos - old) < width for old in chosen):
                continue
            chosen.append(pos)
            shift = 0 if method == "fixed" else int(tones[:, pos].argmax())
            hits.append((method, float(values[pos]), int(pos), shift))
    return hits


def compare(source, targets, at, length):
    hop = source["hop"]
    if not 0 <= at < len(source["tone"]) * hop or not 1 <= length <= 30:
        raise ValueError("Invalid start or duration")
    start = round(at / hop)
    end = start + round(length / hop)
    if end > len(source["tone"]) or source["active"][start:end].mean() < 0.7:
        raise ValueError("Query too short or quiet")
    query = {key: source[key][start:end] for key in ("tone", "active", "attacks")}
    width = end - start
    results = {key: [] for key in ("fixed", "tonal", "attack", "combined")}
    seen = {source["identity"]}
    for target in targets:
        if target["identity"] in seen:
            raise ValueError("Duplicate recording in pool")
        seen.add(target["identity"])
        if abs(target["hop"] - hop) * width > hop / 2:
            raise ValueError("Incompatible recording clocks")
        for method, score, pos, shift in shortlist(query, target):
            results[method].append((score, target["name"], pos, shift, target["identity"]))
    pool = {track["identity"]: track for track in targets}
    for method, candidates in results.items():
        output = []
        for score, name, pos, shift, identity in sorted(candidates, reverse=True)[:3]:
            target = pool[identity]
            margin = round(width / 4)
            left = max(0, pos - margin)
            window = target["tone"][left:pos + width + margin]
            item = dict(recording=name, identity=identity, seconds=round(pos * target["hop"], 6),
                        score=round(score, 6), tonal_shift=shift)
            for label in ("subsequence", "fragment"):
                path = align(np.roll(query["tone"], shift, axis=1), window, label == "fragment")
                if path:
                    path["query"] = [(start+x)*source["clock"]["hop_frames"] for x in path["query"]]
                    path["target"] = [(left+x)*target["clock"]["hop_frames"] for x in path["target"]]
                item[label] = path
            output.append(item)
        results[method] = output
    inventory = [dict(name=t["name"], identity=t["identity"], clock=t["clock"]) for t in [source, *targets]]
    return dict(inventory=inventory, query_frames=[start*source["clock"]["hop_frames"],
                                                 end*source["clock"]["hop_frames"]], rankings=results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("targets", nargs="+", type=Path)
    parser.add_argument("--at", required=True, type=float)
    parser.add_argument("--length", type=float, default=5)
    parser.add_argument("--cache", type=Path)
    args = parser.parse_args()
    try:
        origin = read_track(args.source, args.cache)
        pool = [read_track(path, args.cache) for path in args.targets]
        print(json.dumps(compare(origin, pool, args.at, args.length), indent=2, allow_nan=False))
    except (ValueError, OSError, EOFError, wave.Error) as error:
        parser.error(str(error))
