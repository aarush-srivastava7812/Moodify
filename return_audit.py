"""CPU diagnostics for the return finder. Scores are exploratory."""
from pathlib import Path
import os
import tempfile
import wave
import zipfile

import numpy as np

from impact_probe import recording_features, QUIET_POWER, FRAME_SECONDS
from impact_trial import fingerprint


def extract(path, cache):
    with wave.open(str(path), "rb") as source:
        rate = source.getframerate()
        frames = source.getnframes()
        channels = source.getnchannels()
    step = round(rate * FRAME_SECONDS)
    clock = dict(rate=rate, frames=frames, channels=channels, hop_frames=step,
                 unused_tail_frames=frames % step)
    if cache is None:
        return recording_features(path), clock
    cache.mkdir(parents=True, exist_ok=True)
    revision = fingerprint(Path(__file__).with_name("impact_probe.py"))
    identity = fingerprint(path)
    target = cache / f"{identity}-{revision}-{step}.npz"
    try:
        with np.load(target, allow_pickle=False) as data:
            arrays = tuple(data[key] for key in ("power", "bands", "pitch"))
            shapes = [(frames // step,), (frames // step, 3), (frames // step, 12)]
            if all(a.shape == s and np.isfinite(a).all() for a, s in zip(arrays, shapes)):
                return (step / rate, *arrays), clock
    except (OSError, ValueError, EOFError, KeyError, zipfile.BadZipFile):
        pass
    features = recording_features(path)
    if fingerprint(path) != identity:
        raise ValueError("Source changed during feature extraction.")
    with tempfile.TemporaryDirectory(dir=cache) as folder:
        temp = Path(folder) / "features.npz"
        np.savez_compressed(temp, power=features[1], bands=features[2], pitch=features[3])
        os.replace(temp, target)
    return features, clock


def normalize(rows):
    return rows / np.maximum(np.linalg.norm(rows, axis=1, keepdims=True), 1e-15)


def rescale(rows, count):
    positions = np.linspace(0, len(rows) - 1, count)
    return normalize(np.column_stack([np.interp(positions, np.arange(len(rows)), col)
                                      for col in rows.T]))


def alignment(query, candidate):
    # Endpoint-constrained paths. Each step consumes at most two frames per side.
    costs = 1 - query @ candidate.T
    height, width = costs.shape
    best = np.full((height + 1, width + 1), np.inf)
    best[0, 0] = 0
    for i in range(1, height + 1):
        for j in range(1, width + 1):
            value = best[i-1, j-1]
            if i >= 2:
                value = min(value, best[i-2, j-1] + costs[i-2, j-1] + 0.05)
            if j >= 2:
                value = min(value, best[i-1, j-2] + 0.05)
            best[i, j] = value + costs[i-1, j-1]
    return round(float(1 - best[-1, -1] / height), 5)


def attack_search(attacks, active, start, end, hop):
    """Compare band attack timing independently at the exact query length."""
    width = end - start
    query = attacks[start:end]
    norm = np.linalg.norm(query)
    if norm == 0:
        return []
    energy = np.r_[0, np.cumsum((attacks ** 2).sum(axis=1))]
    denominator = norm * np.sqrt(np.maximum(0, energy[width:] - energy[:-width]))
    scores = sum(np.correlate(track, ref, mode="valid")
                 for track, ref in zip(attacks.T, query.T))
    scores /= np.maximum(denominator, 1e-15)
    counts = np.r_[0, np.cumsum(active)]
    scores[counts[width:] - counts[:-width] < 0.7 * width] = 0
    selected = []
    for index in np.argsort(-scores, kind="stable"):
        if scores[index] <= 0 or len(selected) == 3:
            break
        if index < end and index + width > start:
            continue
        if all(abs(index - previous) >= width for previous in selected):
            selected.append(int(index))
    return [dict(seconds=round(i * hop, 6), score=round(float(scores[i]), 5)) for i in selected]


def audit(features, clock, baseline, minimum):
    hop, power, bands, pitches = features
    step = clock["hop_frames"]
    start = round(baseline["start"] / hop)
    end = round(baseline["end"] / hop)
    active = (power > QUIET_POWER) & (pitches.sum(axis=1) > 0)
    tone = normalize(np.sqrt(pitches))
    tone[~active] = 0
    smooth = normalize(2 * tone + np.vstack((tone[:1], tone[:-1])) +
                       np.vstack((tone[1:], tone[-1:])))
    smooth[~active] = 0
    attacks = np.maximum(0, np.diff(np.sqrt(bands), axis=0, prepend=np.sqrt(bands[:1])))
    proposals = []
    # Track the strongest contiguous half-query separately from a full match.
    fragment_width = (end - start + 1) // 2
    for width in sorted({end-start, *(round(s / hop) for s in (2, 4, 5, 8, 16))}):
        if width > len(power) or not 0.5 <= width / (end-start) <= 2:
            continue
        offsets = np.arange(len(power) - width + 1)
        valid = (offsets + width <= start) | (offsets >= end)
        counts = np.r_[0, np.cumsum(active)]
        valid &= counts[offsets + width] - counts[offsets] >= 0.7 * width
        if not valid.any():
            continue
        scores = np.zeros((12, len(offsets)))
        query = rescale(tone[start:end], width)
        for shift in range(12):
            for i, row in enumerate(np.roll(query, shift, axis=1)):
                scores[shift] += (tone[i:i + len(offsets)] * row).sum(axis=1) / width
        order = np.argsort(-scores.max(axis=0), kind="stable")
        for index in order[valid[order]]:
            shift = int(scores[:, index].argmax())
            proposals.append((float(scores[shift, index]), int(index), width, shift))
    candidates = []
    for score, index, width, shift in sorted(proposals, reverse=True):
        first = index * step
        last = (index + width) * step
        if any(first < c["end_frame"] and last > c["start_frame"] for c in candidates):
            continue
        target = slice(index, index + width)
        reference = np.roll(tone[start:end], shift, axis=1)
        smoothed = np.roll(smooth[start:end], shift, axis=1)
        rhythm = rescale(attacks[start:end], width)
        attack_score = float((rhythm * normalize(attacks[target])).sum() / width)
        mapped = rescale(tone[target], end-start)
        agreement = (reference * mapped).sum(axis=1)
        fragments = np.convolve(agreement, np.ones(fragment_width) / fragment_width, mode="valid")
        peak = int(fragments.argmax())
        fragment = dict(query_offset_frames=peak * step, length_frames=fragment_width * step,
                        score=round(float(fragments[peak]), 5))
        candidates.append(dict(start_frame=first, end_frame=last, seconds=round(index * hop, 6),
                               shift=shift, score=round(score, 5),
                               smoothed=round(float((rescale(smoothed, width) * smooth[target]).sum()/width), 5),
                               attack_agreement=round(attack_score, 5),
                               best_half=fragment, aligned=alignment(reference, mapped)))
        if len(candidates) == 3:
            break
    return dict(clock=clock, attack_only=attack_search(attacks, active, start, end, hop),
                query_frames=[start * step, end * step], candidates=candidates,
                minimum=minimum, review_ranks=[i for i, c in enumerate(candidates, 1)
                                               if c["score"] >= minimum])
