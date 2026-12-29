"""Relative-time humming diagnostic. Never unpickle external files."""
import pickletools
from pathlib import Path
import sys

import numpy as np
from context_returns import paths
from impact_trial import save_new_report
from return_audit import normalize


def features(path):
    if path.stat().st_size > 300000:
        raise ValueError(path)
    ops = [(op.name,arg) for op,arg,_ in pickletools.genops(path.read_bytes())]
    payload, = [v for k,v in ops if k=="BINBYTES"]
    if (ops[25] != ("BININT1",12) or ops[26] != ("BININT2",len(payload)//96)
            or ("SHORT_BINUNICODE","f8") not in ops or ("SHORT_BINUNICODE","<") not in ops):
        raise ValueError(path)
    tone = np.frombuffer(payload,dtype="<f8").reshape(12,-1).T
    if not np.isfinite(tone).all():
        raise ValueError(path)
    pooled = np.array([a.mean(axis=0) for a in np.array_split(tone,100)])
    return normalize(pooled-pooled.mean(axis=0))


def evaluate():
    targets = {p.name:features(p) for p in sorted(Path(".").glob("*.wav.pkl.data"))}
    if len(targets)!=12:
        raise ValueError("Need all twelve references")
    for query,work in zip(("JeenaJeena","JeenaJeena2","TumSeHi","KaiseBatayein"),
                          ("Jeena_Jeena","Jeena_Jeena","Tum_Se_Hi",None)):
        q = features(Path(query+".pkl.data"))
        scores = {}
        for name,t in targets.items():
            matrix = np.stack([np.roll(q,k,axis=1) for k in range(12)]) @ t.T
            scores[name] = float(paths(matrix))
        yield dict(query=query,expected=work,ranking=sorted(scores,key=scores.get,reverse=True),scores=scores)


if __name__ == "__main__":
    save_new_report(Path(sys.argv[1]),list(evaluate()))
