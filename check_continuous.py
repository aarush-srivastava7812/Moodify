"""Full-track search. The matcher sees no target excerpt or reference times."""
from pathlib import Path
import sys
import numpy as np
from section_offsets import group,references
from context_returns import paths
from return_audit import normalize
from impact_trial import save_new_report


def profile(item):
    seg,duration=item
    clock=np.arange(.01,duration,.02)
    idx=np.searchsorted([s["start"] for s in seg],clock,side="right")-1
    x=np.asarray([s["pitches"] for s in seg])[idx.clip(min=0)]
    n=len(x)//20
    x=x[:n*20].reshape(n,20,12).mean(axis=1)
    return normalize(x-x.mean(axis=0))


def search(q,y):
    if 2*len(y)<len(q): raise ValueError("infeasible slope")
    matrices=np.stack([np.roll(q,k,axis=1) for k in range(12)])@y.T
    values=paths(matrices[:,None])
    def estimate(k):
        trace=paths(matrices[k],trace=True)
        return dict(score=float(values[k]),start=.4*trace[0],end=.4*(trace[-1]+1),shift=int(k))
    return [estimate(0),estimate(values.argmax())]


def run():
    clips,tracks,refs=references()
    results=[]
    def dev(name):
        return int(group(name)[:-1])%3==0
    targets={r["track"]:profile(tracks[r["track"]]) for r in refs.values()}
    keys=sorted(refs)
    assert not ({refs[k]["track"] for k in keys if dev(k)} & {refs[k]["track"] for k in keys if not dev(k)})
    for i,k in enumerate(keys):
        seq=keys[i+1:]+keys[:i]
        mate=next((m for m in seq if group(m)==group(k) and refs[m]["track"]!=refs[k]["track"]),None)
        if mate is None: continue
        other=next(m for m in seq if dev(m)==dev(k) and group(m)[:-1]!=group(k)[:-1])
        q=profile(clips[k])
        yes,no=[search(q,targets[refs[m]["track"]]) for m in (mate,other)]
        for mode,y,n in zip(("fixed","shift"),yes,no):
            a,b=refs[mate]["start"],refs[mate]["end"]
            u,v=y["start"],y["end"]
            results.append(dict(query=k,target=mate,other=other,dev=dev(k),mode=mode,proposal=y,
                   negative=n,won=y["score"]>n["score"],error=max(abs(a-u),abs(b-v)),
                   overlap=max(0,min(b,v)-max(a,u))/(max(b,v)-min(a,u))))
    print("clips/tracks/links",len(clips),len(tracks),len(refs))
    for mode in ("fixed","shift"):
        rows=[r for r in results if r["mode"]==mode]
        threshold=max(r["negative"]["score"] for r in rows if r["dev"])
        for d in (True,False):
            rr=[r for r in rows if r["dev"]==d]
            for r in rr:
                r["review"]=max(r["proposal"]["score"],r["negative"]["score"])>threshold
                r["false"]=r["negative"]["score"]>threshold
            print(mode,d,threshold,len(rr),len(set(group(r["query"])[:-1] for r in rr)),
                  sum(r["won"] for r in rr),sum(r["won"] and r["error"]<=.4 for r in rr),
                  sum(r["won"] and r["overlap"]>=.5 for r in rr),sum(r["review"] for r in rr),
                  sum(r["review"] and not r["won"] for r in rr),sum(r["false"] for r in rr),
                  sum(r["review"] and r["won"] and r["error"]<=.4 for r in rr))
    return dict(refs=refs,rows=results)


if __name__=="__main__":
    save_new_report(Path(sys.argv[1]),run())
