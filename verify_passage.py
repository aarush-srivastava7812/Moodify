"""Verify a context proposal using shifted windows and a finer frame clock."""
import argparse
import json
from pathlib import Path
import wave

import numpy as np

from context_returns import compare_context, paths, profile
from return_audit import normalize
from search_pool import read_track


def neighbors(source, target, at):
    hop = 2 * source["hop"]
    target_hop = 2 * target["hop"]
    x, y = profile(source), profile(target)
    first = round(at / hop)
    last = round((at + 5) / hop)
    starts = sorted({min(max(first - offset, 0), len(x)-50) for offset in (9, 19, 29)})
    estimates = []
    for start in starts:
        block = x[start:start+50]
        matrix = np.stack([np.roll(block, k, axis=1) for k in range(12)]) @ y.T
        shift = int(paths(matrix[:, None]).argmax())
        mapping = paths(matrix[shift], trace=True)
        estimates.append((shift, mapping[first-start]*target_hop,
                          (mapping[last-start-1]+1)*target_hop))
    return estimates


def refine(source, target, at, candidate):
    hop = source["hop"]
    thop = target["hop"]
    first, last = round(at/hop), round((at+5)/hop)
    left = max(0, round((candidate["seconds"] - 1.2)/thop))
    right = min(len(target["tone"]), round((candidate["end"] + 1.2)/thop))
    q = source["tone"][first:last]
    t = target["tone"][left:right]
    if len(t)*2 < len(q):
        return None
    reference = normalize(q - q.mean(axis=0))
    test = normalize(t - t.mean(axis=0))
    matrix = np.roll(reference, candidate["shift"], axis=1) @ test.T
    mapping = paths(matrix, trace=True)
    return [round((left + mapping[0])*thop, 6), round((left+mapping[-1]+1)*thop, 6)]


def verify(source, target, at, result):
    best = result["candidates"][0]
    if target["identity"] != best["identity"] or source["identity"] != result["source"] or at != result["at"]:
        raise ValueError("Source, target or mark differs from original search")
    estimates = neighbors(source, target, at)
    support = sum(k == best["shift"] and max(abs(a-best["seconds"]), abs(b-best["end"])) <= 0.81
                  for k, a, b in estimates)
    bounds = refine(source, target, at, best)
    middle = (best["seconds"] + best["end"]) / 2
    reverse_at = min(max(middle - 2.5, 0), len(profile(target))*2*target["hop"] - 5)
    reverse = []
    if len(profile(target)) >= 50:
        reverse = neighbors(target, source, reverse_at)
    back = sum((shift + best["shift"]) % 12 == 0 and abs((a+b)/2 - at - 2.5) <= 1.2
               for shift, a, b in reverse)
    decision = result["decision"]
    if decision == "review":
        if support < 2 or bounds is None or back < 2 or support + back < 5:
            decision = "abstain"
        elif max(abs(bounds[0]-best["seconds"]), abs(bounds[1]-best["end"])) > 0.81:
            decision = "ambiguous"
    return dict(source=source["name"], target=target["name"], at=at, original=result["decision"],
                decision=decision, coarse=[best["seconds"], best["end"]], refined=bounds,
                estimates=estimates, support=support, reverse_support=back)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("targets", nargs="+", type=Path)
    parser.add_argument("--at", type=float, required=True)
    parser.add_argument("--cache", type=Path)
    args = parser.parse_args()
    try:
        source = read_track(args.source, args.cache)
        targets = [read_track(path, args.cache) for path in args.targets]
        result = compare_context(source, targets, args.at)
        target = next(t for t in targets if t["identity"] == result["candidates"][0]["identity"])
        result["verification"] = verify(source, target, args.at, result)
        print(json.dumps(result, indent=2, allow_nan=False))
    except (ValueError, OSError, EOFError, wave.Error) as error:
        parser.error(str(error))
