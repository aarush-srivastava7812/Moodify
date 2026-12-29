"""Frozen embeddings versus R1 on identical pools. Run with normal Python."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
from pathlib import Path
from itertools import chain
import json,sys,time
import numpy as np
from check_diagnostic import rank,STEP,read_track
from return_audit import normalize
from impact_trial import save_new_report,fingerprint
from search_pool import align
from r2_cache import REAL


def view(root,name,layer=8,stride=1,half=False):
    x=np.load(root/(name+".npy"),mmap_mode="r",allow_pickle=False)[{8:0,11:1}[layer]]
    if half: x=x.astype(np.float16).astype(np.float32)
    if stride==2:
        x=x[:len(x)//2*2].reshape(-1,2,1024).mean(1)
    return normalize(x-x.mean(axis=0))


def take(items):
    out=[]
    for h in items:
        if not any(h["id"]==p["id"] and h["start"]<p["end"] and p["start"]<h["end"] for p in out):
            out.append(h)
        if len(out)==3: break
    return out


def learned(q,pool,stride):
    proposals=[]
    scores={}
    for name,y in pool.items():
        sim=q@y.T
        for ratio in (1,1.25,1.5,1.8):
            width=round(len(q)*stride/5*ratio)
            n=round(width*5/stride)
            pos=np.arange(int(len(y)*stride/5)-width+1)
            if not len(pos): continue
            ref=np.rint(np.linspace(0,len(q)-1,n)).astype(int)
            starts=np.minimum(len(y)-n,np.rint(pos*5/stride).astype(int))
            values=sim[ref,starts[:,None]+np.arange(n)].mean(axis=1)
            scores[name,width]=values
            for i in np.argsort(-values)[:min(len(pos),3*width*2)]:
                proposals.append(dict(id=name,start=int(i)*STEP,end=int(i+width)*STEP,score=float(values[i])))
    return take(sorted(proposals,key=lambda p:-p["score"])),scores


def rerank(cpu,scores):
    out=[]
    for h in cpu:
        value=scores[h["id"],(h["end"]-h["start"])//STEP][h["start"]//STEP]
        out.append(dict(h,score=float(value)))
    return sorted(out,key=lambda p:-p["score"])


def refine(h,q,pool,hz):
    y=pool[h["id"]]
    a,b=[round(h[k]*hz/16000) for k in ("start","end")]
    pad=round(.25*len(q))
    left=max(0,a-pad)
    path=align(np.roll(q,h.get("shift",0),axis=1) if hz==5 else q,y[left:b+pad])
    return [round((left+t)*16000/hz) for t in path["target"]] if path else None


def test(root,folder):
    truth={m["id"]:m for m in json.loads((folder/"results.json").read_text())["marks"]}
    prefix=folder.name+"_"
    signals={k:read_track(folder/k,None) for k in truth}
    methods={"L8":(8,1,False),"L11":(11,1,False),"L8slow":(8,2,False),"L11slow":(11,2,False),"L8half":(8,1,True)}
    features={label:{k:view(root,prefix+k,*args) for k in truth} for label,args in methods.items()}
    for key,m in truth.items():
        if m["role"] not in ("reference","empty"): continue
        a,b=m["start"]//STEP,m["end"]//STEP
        cpuq={k:signals[key][k][a:b] for k in ("tone","active","attacks")}
        for absent in ([False,True] if m["role"]=="reference" else [True]):
            pool={k:signals[k] for k,t in truth.items() if t["role"] not in ("reference","empty") and
                  not (absent and m["role"]=="reference" and t["parent"]==m["parent"] and t["role"]!="decoy")}
            t0=time.perf_counter()
            picks={"CPU":rank(cpuq,pool,True)}
            times={"CPU":time.perf_counter()-t0}
            for label,(_,stride,_) in methods.items():
                data=features[label]
                t0=time.perf_counter()
                picks[label],scores=learned(data[key],{k:data[k] for k in pool},stride)
                times[label]=time.perf_counter()-t0
                if label=="L8":
                    picks["rerank"]=rerank(picks["CPU"],scores)
                    picks["fusion"]=[dict(x) for x in take(chain.from_iterable(zip(picks["CPU"],picks[label])))]
            for label,items in picks.items():
                for h in items:
                    target=truth[h["id"]]
                    valid=not absent and target["parent"]==m["parent"] and target["role"]!="decoy"
                    def hit(bounds):
                        return bool(valid and bounds and max(abs(x-target[k]) for x,k in zip(bounds,("start","end")))<=2*STEP)
                    h["role"]=target["role"]
                    h["hit"]=hit([h["start"],h["end"]])
                    if label=="CPU":
                        bounds=refine(h,cpuq["tone"],{k:v["tone"] for k,v in pool.items()},5)
                    else:
                        branch=label if label in methods else "L8"
                        bounds=refine(h,features[branch][key],features[branch],25/methods[branch][1])
                    h["aligned"]=bounds
                    h["aligned_hit"]=hit(bounds)
            yield dict(set=folder.name,query=key,absent=absent,picks=picks,times=times)


def main(root):
    rows=[]
    for folder in (Path("dev36"),Path("reserved36"),root/"fresh"):
        rows.extend(test(root,folder))
        print(folder,flush=True)
    for label in rows[0]["picks"]:
        cutoff=None if label=="fusion" else max(r["picks"][label][0]["score"] for r in rows if r["set"]=="dev36" and r["absent"])
        for r in rows:
            top=r["picks"][label][0]
            top["review"]=None if cutoff is None else top["score"]>cutoff
        rr=[r for r in rows if r["set"]=="fresh"]
        print(label,cutoff,*(sum(h[k] for r in rr for h in r["picks"][label]) for k in ("hit","aligned_hit")),
              sum(r["picks"][label][0]["hit"] for r in rr),sum(bool(r["picks"][label][0]["review"]) for r in rr if r["absent"]))
    return rows


if __name__=="__main__":
    from r2_cache import validate
    validate(Path(sys.argv[1]))
    save_new_report(Path(sys.argv[2]),main(Path(sys.argv[1])))
