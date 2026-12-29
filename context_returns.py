"""Review a five-second query using surrounding audio and block-order controls."""
import argparse
import json
from pathlib import Path
import wave

import numpy as np

from return_audit import normalize
from search_pool import read_track

BLOCK = 5
CONTEXT = 50
CONTROLS = 39


def profile(track):
    """Pool pairs of 200 ms frames and center each pitch class across the recording."""
    count = len(track["tone"]) // 2
    values = track["tone"][:count*2].reshape(count, 2, 12).mean(axis=1)
    valid = values.sum(axis=1) > 0
    if valid.any():
        values[valid] -= values[valid].mean(axis=0)
    return normalize(values)


def paths(matrix, trace=False):
    """Free endpoints in target, with one shift per path and a bounded local slope."""
    rows, cols = matrix.shape[-2:]
    last = np.zeros((*matrix.shape[:-2], cols+1))
    older = np.full_like(last, -np.inf)
    moves = []
    for i in range(rows):
        current = np.full_like(last, -np.inf)
        diagonal = last[..., :-1] + matrix[..., i, :]
        stretch = np.full_like(diagonal, -np.inf)
        stretch[..., 1:] = last[..., :-2] + matrix[..., i, 1:] - 0.12
        squeeze = older[..., :-1] + matrix[..., i-1, :] + matrix[..., i, :] - 0.12
        current[..., 1:] = np.maximum(np.maximum(diagonal, stretch), squeeze)
        if trace:
            moves.append(np.argmax([diagonal, stretch, squeeze], axis=0))
        older, last = last, current
    if not trace:
        return last.max(axis=(-2, -1)) / rows
    j = int(last.argmax())
    mapping = []
    i = rows
    while i:
        move = moves[i-1][j-1]
        mapping.append(j-1)
        if move == 2:
            mapping.append(j-1)
        i -= 2 if move == 2 else 1
        j -= 2 if move == 1 else 1
    return mapping[::-1]


def compare_context(source, targets, at):
    if len({t["identity"] for t in [source, *targets]}) != len(targets)+1 or not targets:
        raise ValueError("Use distinct recordings")
    hop = 2 * source["hop"]
    query = profile(source)
    if len(query) < CONTEXT or not 0 <= at <= len(query)*hop - 5:
        raise ValueError("Need a full five seconds and 20 seconds of source context")
    first = round(at/hop)
    start = min(max(first-19, 0), len(query)-CONTEXT)
    marked = first - start
    stop = min(CONTEXT, round((at+5)/hop)-start)
    query = query[start:start+CONTEXT]
    if (np.linalg.norm(query[marked:stop], axis=1) > 0).mean() < 0.7:
        raise ValueError("Marked region has insufficient signal")
    blocks = np.arange(CONTEXT).reshape(-1, BLOCK)
    rng = np.random.default_rng(202612)
    permutations = np.stack([blocks, *(rng.permutation(blocks) for _ in range(CONTROLS))])
    orders = permutations.reshape(CONTROLS+1, CONTEXT)
    shifted = np.stack([np.roll(query, k, axis=1) for k in range(12)])
    null = np.full(CONTROLS, -np.inf)
    candidates = []
    for track in targets:
        target = profile(track)
        if len(target) < CONTEXT//2:
            raise ValueError("Need at least ten seconds per target")
        matrix = shifted @ target.T
        scores = []
        for offset in range(0, len(orders), 4):
            batch = matrix[:, orders[offset:offset+4], :].transpose(1, 0, 2, 3)
            scores.extend(paths(batch))
        # Remove each recording's tendency to match arbitrary block orders.
        scores = np.asarray(scores)
        spread = max(0.01, float(scores[1:].std()))
        relative = (scores - scores[1:].mean()) / spread
        null = np.maximum(null, relative[1:])
        shift = int(paths(matrix[:, None]).argmax())
        mapping = paths(matrix[shift], trace=True)
        local = matrix[shift, np.arange(marked, stop), mapping[marked:stop]]
        target_hop = 2 * track["hop"]
        candidates.append(dict(recording=track["name"], identity=track["identity"], shift=shift,
                               seconds=round(mapping[marked]*target_hop, 4),
                               end=round((mapping[stop-1]+1)*target_hop, 4),
                               context_score=round(float(scores[0]), 6), evidence=round(float(relative[0]), 6),
                               passage_score=round(float(local.mean()), 6)))
    candidates.sort(key=lambda c: -c["evidence"])
    best = candidates[0]
    ceiling = round(float(null.max()), 6)
    decision = "abstain"
    if best["evidence"] > max(ceiling, 3.0) and best["passage_score"] >= 0.35:
        decision = "review"
        if len(candidates)>1 and best["evidence"] - candidates[1]["evidence"] < 0.5:
            decision = "ambiguous"
    return dict(source=source["identity"], at=at, context=[start*hop,(start+CONTEXT)*hop],
                controls=CONTROLS, control_max=ceiling, decision=decision, candidates=candidates)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("targets", type=Path, nargs="+")
    parser.add_argument("--at", type=float, required=True)
    parser.add_argument("--cache", type=Path)
    args = parser.parse_args()
    try:
        result = compare_context(read_track(args.source, args.cache),
                                 [read_track(p, args.cache) for p in args.targets], args.at)
        print(json.dumps(result, indent=2, allow_nan=False))
    except (OSError, EOFError, ValueError, wave.Error) as error:
        parser.error(str(error))
