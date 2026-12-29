"""36 filtered-noise passage controls with isolated parts and exact insert times."""
import sys
import wave
from pathlib import Path
import numpy as np
from impact_trial import save_new_report
from search_pool import read_track,shortlist
from return_audit import rescale

RATE=16000
STEP=RATE//5


def write(path,x):
    assert abs(x).max()<1
    with wave.open(str(path),"wb") as f:
        f.setparams((1,2,RATE,0,"NONE","NONE"))
        f.writeframes((x*32767).astype("<i2").tobytes())


def family(folder,i):
    rng=np.random.default_rng(71209+i)
    n=[15,30,20,12,25,40][i]
    ratio=[1.25,1.5,1.8][i%3]
    pattern=rng.uniform(330,1200,n)
    backing=rng.uniform(180,300,n)
    def noise(seq,rate=1,bright=False):
        edges=np.rint(np.arange(len(seq)+1)*STEP*rate).astype(int)
        chunks=[]
        for freq,size in zip(seq,np.diff(edges)):
            f=freq+rng.normal(0,4,(5,1))
            a=2*np.pi*f*np.arange(size)/RATE+rng.uniform(0,6,(5,1))
            y=np.sin(a)
            if bright:
                y=.64*y+.36*np.sin(2*a)
            chunks.append(.38*np.hanning(size)*y.mean(axis=0))
        return np.concatenate(chunks)
    bed=noise(backing)
    lower=noise(pattern)
    lead=noise(rng.uniform(700,1500,n))
    for part,x in (("core",lower),("lead",lead),("bed",bed)):
        write(folder/f"{i}-{part}.wav",x)
    events={"reference":noise(pattern)+.4*bed,"transfer":noise(pattern*2**.25,bright=True),
            "duration":noise(pattern,ratio),"buried":.70*lower+lead,
            "decoy":noise(pattern[::-1])+.4*bed,"empty":noise(rng.uniform(330,1200,n))}
    for role,event in events.items():
        x=noise(rng.uniform(250,1300,120))
        start=int(rng.integers(12,36))*STEP
        x[start:start+len(event)]=event
        path=folder/f"{i}-{role}.wav"
        write(path,x)
        yield dict(id=path.name,role=role,parent=i,start=start,end=start+len(event))


def rank(q,pool,scaled):
    proposals=[]
    for name,target in pool.items():
        for ratio in ([1,1.25,1.5,1.8] if scaled else [1]):
            n=round(len(q["tone"])*ratio)
            ref=dict(tone=rescale(q["tone"],n),attacks=rescale(q["attacks"],n),active=np.ones(n))
            if ratio==1:
                ref=q
            for method,value,pos,key in shortlist(ref,target):
                if method=="tonal":
                    proposals.append((value,name,pos,n,key))
    out=[]
    for value,name,pos,n,key in sorted(proposals,reverse=True):
        if any(x["id"]==name and pos*STEP<x["end"] and (pos+n)*STEP>x["start"] for x in out):
            continue
        out.append(dict(id=name,start=pos*STEP,end=(pos+n)*STEP,score=value,shift=key))
        if len(out)==3:
            break
    return out


def run(folder,split):
    folder.mkdir()
    marks=[m for i in range(split*3,split*3+3) for m in family(folder,i)]
    tracks={m["id"]:read_track(folder/m["id"],None) for m in marks}
    truth={m["id"]:m for m in marks}
    pool={m["id"]:tracks[m["id"]] for m in marks if m["role"] not in ("empty","reference")}
    rows=[]
    for m in marks:
        if m["role"] not in ("reference","empty"):
            continue
        a,b=round(m["start"]/STEP),round(m["end"]/STEP)
        q={k:tracks[m["id"]][k][a:b] for k in ("tone","active","attacks")}
        for scaled in (False,True):
            picks=rank(q,pool,scaled)
            for hit in picks:
                t=truth[hit["id"]]
                hit["review"]=hit["score"]>=.75
                hit["correct"]=bool(m["role"]=="reference" and m["parent"]==t["parent"]
                    and t["role"]!="decoy" and max(abs(hit[k]-t[k]) for k in ("start","end"))<=2*STEP)
            print(m["id"],scaled,[(x["id"],round(x["score"],3),x["correct"]) for x in picks])
            rows.append(dict(query=m["id"],scaled=scaled,picks=picks))
    return dict(rate=RATE,marks=marks,rows=rows)


if __name__=="__main__":
    folder=Path(sys.argv[1])
    split=int(sys.argv[2])
    assert split in (0,1)
    save_new_report(folder/"results.json",run(folder,split))
