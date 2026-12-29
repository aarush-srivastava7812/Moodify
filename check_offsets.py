"""Audit reference offsets with amplitude changes and unrelated-track controls."""
from pathlib import Path
import sys
import numpy as np
from section_offsets import references,group,locate
from impact_trial import save_new_report


def level(item):
    seg,duration=item
    times=np.arange(.025,duration,.05)
    idx=np.searchsorted([s["start"] for s in seg],times,side="right")-1
    return np.array([s["loudness_max"] for s in seg])[idx.clip(min=0)]


def audit():
    clips,tracks,refs=references()
    keys=sorted(refs)
    rows=[]
    for i,k in enumerate(keys):
        r=refs[k]
        other=next(m for m in keys[i+1:]+keys[:i] if group(m)[:-1]!=group(k)[:-1])
        unrelated=locate(clips[k],tracks[refs[other]["track"]])
        q=level(clips[k])
        t=level(tracks[r["track"]])
        q-=q.mean()
        energy=np.r_[0,np.cumsum(t*t)]
        sums=np.r_[0,np.cumsum(t)]
        n=len(q)
        scale=np.sqrt(np.maximum(1e-10,energy[n:]-energy[:-n]-(sums[n:]-sums[:-n])**2))
        scores=np.correlate(t,q,"valid")/scale/max(np.linalg.norm(q),1e-10)
        peak=int(scores.argmax())
        error=abs(.05*peak-r["start"])
        rows.append(dict(name=k,error=error,correlation=float(scores[peak]),unrelated=unrelated is not None))
    print(len(rows),sum(r["error"]<=.4 for r in rows),sum(r["unrelated"] for r in rows))
    return rows


if __name__=="__main__":
    save_new_report(Path(sys.argv[1]),audit())
