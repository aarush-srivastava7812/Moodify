"""Research-only strict consensus for sparse pitch sequences."""
import numpy as np


def consensus(source, at, checked):
    start = round(at/source["hop"])
    q = source["tone"][start:start+round(5/source["hop"])]
    counts = (q > 0).sum(axis=1)
    sparse = bool(np.median(counts[counts>0]) <= 2) if counts.any() else True
    decision = checked["decision"]
    if decision == "review" and checked["support"] + checked["reverse_support"] < 6:
        decision = "abstain"
    return dict(strict=decision, sparse=sparse,
                interval=checked["coarse" if sparse else "refined"] if decision=="review" else None)
