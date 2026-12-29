"""Privileged diagnostic using individual pitch streams, never performer labels."""
from r2_choir_support import supported
from r2_choir import ensemble,mark,paths,HZ,N,PARTS,np,Path,sys,save_new_report
import json


def consistent(x,start,parts,cut):
    y=sum(parts)
    h=supported(x,start,y)
    left=max(0,start-20)
    q=x[left:start+N+20]
    q=q/np.maximum(q.sum(axis=1,keepdims=True),1e-8)
    trace=paths(q@np.minimum(y,1).T,trace=True)
    lo=start-left
    trace=trace[lo:lo+N]
    core=q[lo:lo+N]
    strength=[]
    for part in parts:
        agreement=(part[trace]*core).sum(axis=1)
        strength.append(min(float(agreement[s].sum()/max(1,core[s].sum()))
                            for s in (slice(0,N//2),slice(N//2,N))))
    return dict(**h,coverage=max(strength),review=h["score"]>cut,
                confirmed=h["score"]>cut and max(strength)>=.70)


def run(cut):
    rows=[]
    target,beats=ensemble("LI","FullChoir",3)
    other,_=ensemble("TP","FullChoir",1)
    for band,take in (("QuartetA",5),("QuartetA",6),("QuartetB",5)):
        source,clock=ensemble("LI",band,take)
        assert np.allclose(clock[:,1],beats[:,1])
        for p in PARTS:
            x=source[p]
            for index in (.25,.5,.75):
                a=mark(x,index)
                if a is None:
                    raise ValueError("Missing mark")
                ref=np.interp([a/HZ,(a+N)/HZ],clock[:,0],beats[:,0]).tolist()
                results={name:consistent(x,a,parts,cut) for name,parts in (
                    ("full",list(target.values())),("minus",[v for k,v in target.items() if k!=p]),
                    ("other",list(other.values())))}
                best=results["full"]
                exact=max(abs(ref[0]-best["start"]),abs(ref[1]-best["end"]))<=.400001
                rows.append(dict(band=band,take=take,part=p,index=index,at=a/HZ,ref=ref,exact=exact,**results))
    return rows


def counts(rows,field):
    return [sum(r["full"][field] and r["exact"] for r in rows),
            sum(r["full"][field] and not r["exact"] for r in rows),
            sum(r["minus"][field] for r in rows),sum(r["other"][field] for r in rows)]


if __name__=="__main__":
    cut=json.loads(Path(sys.argv[1]).read_text())["thresholds"]["support"]
    rows=run(cut)
    print(len(rows),sum(r["exact"] for r in rows),counts(rows,"review"),counts(rows,"confirmed"))
    save_new_report(Path(sys.argv[2]),rows)
