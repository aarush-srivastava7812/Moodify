"""Standalone longer context ablation for the development pair."""
from pathlib import Path
import sys

import context_returns as engine
from impact_trial import save_new_report
from search_pool import read_track


def evaluate():
    names = ["strings.wav", "vocal.ogg", "stars-and-stripes-forever-2017.ogg",
             "livery-stable-blues-1917.ogg", "vesti-la-giubba-1907.ogg"]
    tracks = [read_track(Path(n), Path("features")) for n in names]
    for i in (0, 1):
        source, match = tracks[i], tracks[1-i]
        for at in range(10, int(len(source["tone"])*source["hop"])-5, 20):
            for present in (False, True):
                pool = ([match] if present else []) + tracks[2:]
                result = engine.compare_context(source, pool, at)
                yield dict(source=source["name"], expected=match["name"] if present else None,
                           context=result)


if __name__ == "__main__":
    engine.CONTEXT = 100
    save_new_report(Path(sys.argv[1]), list(evaluate()))
