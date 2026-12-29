"""Optional local refinement with surrounding context on the original 200 ms grid."""
import numpy as np
from context_returns import paths
from return_audit import normalize


def contextual(source, target, at, checked, shift):
    if checked["decision"] != "review":
        return None
    h = source["hop"]
    t = target["hop"]
    a,b = checked["coarse"]
    start = max(0,round((at-6)/h))
    stop = round((at+11)/h)
    left = max(0,round((a-12)/t))
    right = round((b+12)/t)
    def center(values):
        x = values.copy()
        active = x.sum(axis=1)>0
        if active.any():
            x[active] -= x[active].mean(axis=0)
        return normalize(x)
    q = center(source["tone"][start:stop])
    y = center(target["tone"][left:right])
    if 2*len(y)<len(q):
        return checked["refined"]
    matrix = np.roll(q,shift,axis=1) @ y.T
    first,last = round(at/h)-start,round((at+5)/h)-start-1
    if first < 0 or last >= len(q):
        raise ValueError("Mark outside source")
    mapping = paths(matrix,trace=True)
    x0,x1 = (left+mapping[first])*t,(left+mapping[last]+1)*t
    if max(abs(a-x0),abs(b-x1))>.81:
        return checked["refined"]
    return [round(x0,6), round(x1,6)]
