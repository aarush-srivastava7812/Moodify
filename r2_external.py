"""Compare fixed R2 search routes without using target positions for retrieval."""
from r2_eval import Path,view,read_track,rank,learned,np,sys,json,fingerprint,save_new_report,STEP
import wave
from functools import lru_cache


def spectrum(path):
    with wave.open(str(path),"rb") as f:
        assert (f.getframerate(),f.getnchannels(),f.getsampwidth())==(24000,1,2)
        x=np.frombuffer(f.readframes(f.getnframes()),"<i2").astype(float)
    # 50 ms blocks, 40-5000 Hz. Remove per-block gain before temporal centering.
    mag=np.abs(np.fft.rfft(x.reshape(-1,1200)*np.hanning(1200)))[:,2:251]
    v=np.log1p(mag/np.maximum(mag.mean(1,keepdims=True),1e-9))
    return v


def contrast(q,y):
    def unit(x):
        z=x-x.mean(axis=0,keepdims=True)
        return z/max(np.linalg.norm(z),1e-10)
    qq=[unit(x) for x in np.split(q,2)]
    def value(i):
        return min(float((a*unit(b)).sum()) for a,b in zip(qq,np.split(y[i:i+len(q)],2)))
    score,i=max((value(i),i) for i in range(0,len(y)-len(q)+1,4))
    return dict(start=i//4*STEP,end=(i+len(q))//4*STEP,score=score)


def evaluate(root):
    meta=json.loads((root/"manifest.json").read_text())
    for name,digest in meta["hashes"].items():
        if fingerprint(root/name)!=digest: raise ValueError(name)
    plan=json.loads((root/"trials.json").read_text())
    @lru_cache(None)
    def feature(k,m):
        if m=="CPU": return read_track(root/(k+".wav"),None)
        if m=="copy": return spectrum(root/(k+".wav"))
        return view(root,k,int(m[1:]))
    @lru_cache(None)
    def candidate(q,t,m):
        a,b=feature(q,m),feature(t,m)
        if m=="CPU": h=rank(a,{t:b},True)[0]
        elif m=="copy": h=contrast(a,b)
        else: h=learned(a,{t:b},1)[0][0]
        return dict(id=t,score=h["score"],start=h["start"]//STEP,end=h["end"]//STEP)
    methods=["CPU","L8","L11","copy"]
    rows=[]
    for trial in plan["trials"]:
        q=trial["query"]
        at=trial["at"]
        for absent in (False,True):
            for m in methods:
                order=sorted((candidate(q,t,m) for t in trial["pool"] if not absent or t!=trial["target"]),
                             key=lambda h:-h["score"])
                top=order[0]
                def hit(h):
                    return h["id"]==trial["target"] and (at is None or max(abs(at-h["start"]),abs(at+16-h["end"]))<=2)
                rows.append(dict(query=q,task=trial["task"],split=trial["split"],absent=absent,method=m,
                    top=top,hit=hit(top),hit3=any(hit(h) for h in order[:3]),decoy=top["id"]==trial.get("decoy")))
    cut={}
    for m in methods:
        for work in (False,True):
            subset=[r for r in rows if r["method"]==m and (r["task"]=="work")==work]
            threshold=max(r["top"]["score"] for r in subset if r["absent"] and not r["split"])
            cut[m+str(work)]=threshold
            for r in subset: r["review"]=r["top"]["score"]>threshold
    for i in range(0,len(rows),4):
        a,b=rows[i:i+2]
        agree=a["top"]["id"]==b["top"]["id"] and (a["task"]=="work" or abs(a["top"]["start"]-b["top"]["start"])<=2)
        rows.append(dict(a,method="agreement",hit=a["hit"] and agree,hit3=None,review=a["review"] and b["review"] and agree))
    return dict(cutoffs=cut,rows=rows)


def summarize(data):
    print("task method top1 top3 correct_reviews wrong_reviews false_absent decoy_wins_absent")
    for task in ("work","0","-6","-12"):
        for m in ("CPU","L8","L11","copy","agreement"):
            rr=[r for r in data["rows"] if r["task"]==task and r["method"]==m and r["split"]]
            pos=[r for r in rr if not r["absent"]]
            neg=[r for r in rr if r["absent"]]
            assert len(pos)==len(neg)==14
            print(task,m,sum(r["hit"] for r in pos),sum(r["hit3"] for r in pos) if m!="agreement" else "-",
                sum(r["review"] and r["hit"] for r in pos),sum(r["review"] and not r["hit"] for r in pos),
                sum(r["review"] for r in neg),sum(r["decoy"] for r in neg))


if __name__=="__main__":
    data=evaluate(Path(sys.argv[1]))
    summarize(data)
    save_new_report(Path(sys.argv[2]),data)
