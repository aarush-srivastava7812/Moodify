"""Probe quiet-line specificity without rendering or learning the input."""
from r2_choir import DATA,PARTS,HZ,N,ensemble,mark,grid,search,paths,normalize,save_new_report,np,Path,sys
import json


def supported(x,start,y):
    left=max(0,start-20)
    right=min(len(x),start+N+20)
    q=x[left:right]
    # Per-query weights sum to one. A simultaneous second pitch cannot erase a match.
    matrix=(q/np.maximum(q.sum(axis=1,keepdims=True),1e-8))@np.minimum(y,1).T
    trace=paths(matrix,trace=True)
    blocks=np.array_split(np.arange(len(q)),10)
    rng=np.random.default_rng(3712)
    orders=np.stack([np.arange(len(q))]+[np.concatenate([blocks[j] for j in rng.permutation(10)]) for _ in range(15)])
    scores=paths(matrix[orders][:,None])
    a=start-left
    return dict(start=trace[a]/HZ,end=(trace[a+N-1]+1)/HZ,
        score=float(scores[0]-max(scores[1:])),raw=float(scores[0]))


def cases(piece,extra):
    for ix in (1,2):
        take=ix+2 if extra and piece!="LI" else ix
        target,beats=ensemble(piece,"FullChoir",take)
        other,_=ensemble("TP" if piece=="LI" else "LI","FullChoir",1)
        if piece!="DG":
            alt=extra and piece=="LI"
            source,clock=ensemble(piece,"QuartetB" if alt else "QuartetA",3-ix+2*alt)
            assert np.allclose(clock[:,1],beats[:,1])
        for part in PARTS:
            for idx in ([1,2] if piece=="DG" else [.25,.50,.75]):
                info=dict(piece=piece,extra=extra,take=take,part=part,index=idx)
                if piece=="DG":
                    file=next(DATA.glob(f"DG_IS_*{idx}_{part}{1+extra}.lab"),None)
                    if not file:
                        yield info,None
                        continue
                    e=np.atleast_2d(np.loadtxt(file))
                    x=grid(e,int(np.ceil(HZ*(e[:,0]+e[:,2]).max())))
                else:
                    x=source[part]
                a=mark(x,.5 if piece=="DG" else idx)
                if a is None:
                    yield info,None
                    continue
                ref=None
                if piece!="DG":
                    ref=np.interp([a/HZ,(a+N)/HZ],clock[:,0],beats[:,0]).tolist()
                yield info,(x,a,ref,dict(full=sum(target.values()),minus=sum(v for k,v in target.items() if k!=part),
                    other=sum(other.values())))


def run():
    rows=[]
    skipped=[]
    for extra in (False,True):
        for piece in ("LI","TP","DG"):
            for info,case in cases(piece,extra):
                if case is None:
                    skipped.append(info)
                    continue
                x,a,ref,targets=case
                for method in ("baseline","support"):
                    results={k:search(x[a:a+N],y,"register") if method=="baseline" else supported(x,a,y)
                             for k,y in targets.items()}
                    positive=results["full"]
                    exact=None if ref is None else max(abs(ref[0]-positive["start"]),abs(ref[1]-positive["end"]))<=.400001
                    rows.append(dict(**info,method=method,at=a/HZ,reference=ref,exact=exact,**results))
            print(piece,extra,flush=True)
    cuts={}
    for m in ("baseline","support"):
        cuts[m]=max(0,max(r["minus"]["score"] for r in rows if r["piece"]=="LI" and not r["extra"] and r["method"]==m))
        for r in rows:
            if r["method"]==m:
                for k in ("full","minus","other"): r[k]["review"]=r[k]["score"]>cuts[m]
    return dict(rows=rows,skipped=skipped,thresholds=cuts)


def report(data):
    print(data["thresholds"],len(data["skipped"]))
    print("extra piece route n wins exact full_review right_review omission_false unrelated_false")
    for extra in (False,True):
        for piece in ("LI","TP","DG"):
            for m in ("baseline","support"):
                rows=[r for r in data["rows"] if r["extra"]==extra and r["piece"]==piece and r["method"]==m]
                print(extra,piece,m,len(rows),sum(r["full"]["score"]>r["other"]["score"] for r in rows),
                    sum(bool(r["exact"]) for r in rows) if piece!="DG" else "-",
                    sum(r["full"]["review"] for r in rows),
                    sum(bool(r["exact"]) and r["full"]["review"] for r in rows) if piece!="DG" else "-",
                    sum(r["minus"]["review"] for r in rows),sum(r["other"]["review"] for r in rows))


if __name__=="__main__":
    data=run()
    report(data)
    save_new_report(Path(sys.argv[1]),data)
