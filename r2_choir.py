"""Frozen CPU diagnostics on analysis features. No audio reconstruction."""
import io,sys
from functools import lru_cache
from pathlib import Path
import numpy as np
from choir_data import dag,DATA
from context_returns import paths
from return_audit import normalize
from impact_trial import save_new_report,fingerprint

PARTS="SATB"
HZ=10
N=60


def grid(events,length):
    x=np.zeros((length,128))
    for t,f,d in events:
        if not 50<f<1500: continue
        pitch=round(69+12*np.log2(f/440))
        for j in range(int(t*HZ),min(length,int((t+d)*HZ)+1)):
            x[j,pitch]+=max(0,min(j+1,(t+d)*HZ)-max(j,t*HZ))
    x[x.sum(1)<.25]=0
    return normalize(x)


@lru_cache(None)
def ensemble(piece,band,take):
    parts={}
    if piece=="DG":
        data={p:np.loadtxt(DATA/f"DG_FT_take{take}_{p}{2 if take>2 else 1}.lab") for p in PARTS}
        length=int(np.ceil(HZ*max((e[:,0]+e[:,2]).max() for e in data.values())))
        return {p:grid(e,length) for p,e in data.items()},None
    files=dag(piece,band,take)
    data={k:np.loadtxt(io.StringIO(v),delimiter=",") for k,v in files.items()}
    beats,=[v for k,v in data.items() if "STM" in k]
    length=int(np.ceil(beats[-1,0]*HZ))
    for k,events in data.items():
        if "DYN" in k:
            part=k.split("_")[-2][0]
            parts[part]=grid(((t,f,.010022676) for t,f,_ in events if f>0),length)
    assert set(parts)==set(PARTS) and np.all(np.diff(beats[:,0])>0)
    return parts,beats


def mark(x,fraction):
    count=np.r_[0,np.cumsum(x.sum(1)>0)]
    choices=np.flatnonzero(count[N:]-count[:-N]>=.7*N)
    return next((int(i) for i in sorted(choices,key=lambda i:abs(i+N/2-len(x)*fraction))
                 if np.count_nonzero(x[i:i+N].sum(0))>=3),None)


def search(q,y,method):
    def represent(v):
        if method=="class":
            v=np.pad(v,((0,0),(0,4))).reshape(len(v),11,12).sum(1)
        return normalize(v)
    matrix=represent(q)@represent(y).T
    mapping=paths(matrix,trace=True)
    return dict(start=mapping[0]/HZ,end=(mapping[-1]+1)/HZ,score=float(paths(matrix[None])))


def evaluate():
    out=[]
    skipped=[]
    for piece in ("LI","TP","DG"):
        for take in (1,2):
            target,beats=ensemble(piece,"FullChoir",take)
            other,_=ensemble("TP" if piece=="LI" else "LI","FullChoir",1)
            if piece!="DG":
                source,clock=ensemble(piece,"QuartetA",3-take)
                assert np.allclose(clock[:,1],beats[:,1])
            for part in PARTS:
                for index in ([1,2] if piece=="DG" else [.25,.50,.75]):
                    if piece=="DG":
                        e=np.loadtxt(next(DATA.glob(f"DG_IS_*{index}_{part}1.lab")))
                        x=grid(e,int(np.ceil(HZ*(e[:,0]+e[:,2]).max())))
                    else:
                        x=source[part]
                    start=mark(x,.5 if piece=="DG" else index)
                    item=dict(piece=piece,take=take,part=part,index=index)
                    if start is None:
                        skipped.append(item)
                        continue
                    q=x[start:start+N]
                    ref=None
                    if piece!="DG":
                        ref=np.interp([start/HZ,(start+N)/HZ],clock[:,0],beats[:,0]).tolist()
                    for method in ("class","register"):
                        positive=search(q,sum(target.values()),method)
                        absent=search(q,sum(v for k,v in target.items() if k!=part),method)
                        unrelated=search(q,sum(other.values()),method)
                        row=dict(**item,method=method,at=start/HZ,reference=ref,positive=positive,absent=absent,other=unrelated)
                        if ref:
                            a,b=ref
                            u,v=positive["start"],positive["end"]
                            row.update(exact=max(abs(a-u),abs(b-v))<=.400001,
                                       iou=max(0,min(b,v)-max(a,u))/(max(b,v)-min(a,u)))
                        out.append(row)
    thresholds={}
    for m in ("class","register"):
        cutoff=max(r["absent"]["score"] for r in out if r["method"]==m and r["piece"]=="LI")
        thresholds[m]=cutoff
        for r in out:
            if r["method"]==m:
                for k in ("positive","absent","other"):
                    r[k]["review"]=r[k]["score"]>cutoff
    return dict(rows=out,skipped=skipped,thresholds=thresholds,
        inputs={p.name:fingerprint(p) for p in sorted(DATA.glob("*")) if p.is_file()})


def report(d):
    print(d["thresholds"],"skips",d["skipped"])
    print("work method n rank_win exact iou positive omission_false unrelated_false exact_review")
    for piece in ("LI","TP","DG"):
        for method in ("class","register"):
            rr=[r for r in d["rows"] if r["piece"]==piece and r["method"]==method]
            print(piece,method,len(rr),sum(r["positive"]["score"]>r["other"]["score"] for r in rr),
                  sum(r["exact"] for r in rr) if piece!="DG" else "-",
                  sum(r["iou"]>=.5 for r in rr) if piece!="DG" else "-",
                  *[sum(r[k]["review"] for r in rr) for k in ("positive","absent","other")],
                  sum(r["exact"] and r["positive"]["review"] for r in rr) if piece!="DG" else "-")


if __name__=="__main__":
    data=evaluate()
    report(data)
    save_new_report(Path(sys.argv[1]),data)
