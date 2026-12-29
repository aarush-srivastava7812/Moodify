"""Work identity and absent-work audit. No passage labels are inferred."""
import argparse
from pathlib import Path

import numpy as np

from context_returns import compare_context
from impact_trial import save_new_report
from search_pool import read_track
from variable_returns import retrieve

PAIRS = [("usa-band.ogg", "usa-solo.ogg"), ("syne-army.ogg", "syne-navy.ogg")]


def controls():
    def track(frames, name):
        return dict(tone=np.repeat(frames, 2, axis=0), name=name, identity=name, hop=0.2)

    rng = np.random.default_rng(782)
    frames = np.eye(12)[rng.integers(12, size=100)]
    shifted = np.vstack((np.eye(12), np.roll(frames, 4, axis=1)))
    source = track(frames, "source")
    target = track(shifted, "target")
    silent = track(np.zeros_like(frames), "silent")
    result = compare_context(source, [target, silent], 10)
    assert result["decision"] == "review"
    assert result["candidates"][0]["shift"] == 4
    assert abs(result["candidates"][0]["seconds"] - 14.8) < 0.01
    assert compare_context(source, [silent], 10)["decision"] == "abstain"
    tied = compare_context(source, [target, track(shifted, "alternative")], 10)
    assert tied["decision"] == "ambiguous"
    for pool, at in [([source], 10), ([target], 38), ([], 10)]:
        try:
            compare_context(source, pool, at)
        except ValueError:
            continue
        raise AssertionError("Invalid search accepted")


def evaluate(folder, cache, development):
    if development:
        pairs = [("strings.wav", "vocal.ogg")]
        others = ["stars-and-stripes-forever-2017.ogg", "livery-stable-blues-1917.ogg",
                  "vesti-la-giubba-1907.ogg"]
    else:
        pairs = PAIRS
        others = ["france-navy.ogg"]
    files = [name for pair in pairs for name in pair] + others
    tracks = {name: read_track(folder/name, cache) for name in files}
    rows = []
    for pair in pairs:
        for source, match in [pair] if development else [pair, pair[::-1]]:
            times = range(10, 111, 20) if development else (10, 25, 40)
            for at in times:
                for present in (False, True):
                    pool = [t for name, t in tracks.items() if name not in pair or (present and name == match)]
                    baseline = retrieve(tracks[source], pool, at, 5, 0.75)
                    context = compare_context(tracks[source], pool, at)
                    rows.append(dict(source=source, expected=match if present else None,
                                     baseline=baseline, context=context))
                    print(source, at, present, context["decision"], context["candidates"][0]["recording"], flush=True)
    return rows


def distractors(folder, cache):
    # Older works test pool expansion only. They have already been used in development.
    names = ["rag.ogg", "rossini.ogg", "vocal.ogg", "piano.ogg", "livery-stable-blues-1917.ogg",
             "vesti-la-giubba-1907.ogg", "stars-and-stripes-forever-2017.ogg"]
    pool = [read_track(folder/name, cache) for name in names]
    rows = []
    for name in [n for pair in PAIRS for n in pair] + ["france-navy.ogg"]:
        source = read_track(folder/name, cache)
        for at in (10, 25, 40):
            rows.append(dict(source=name, expected=None, context=compare_context(source, pool, at)))
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--cache", type=Path)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--development", action="store_true")
    modes.add_argument("--distractors", action="store_true")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    controls()
    if args.distractors:
        rows = distractors(args.folder, args.cache)
    else:
        rows = evaluate(args.folder, args.cache, args.development)
    save_new_report(args.out, rows)
