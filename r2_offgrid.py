"""Shift insertions by 73 ms. Inspect whether finer alignment rescues buried copies."""
from r2_external import np,Path,wave,spectrum,contrast,sys,json,save_new_report
from r2_external_audio import RATE,STEP,unit
from functools import lru_cache


def run(root,threshold):
    @lru_cache(None)
    def audio(k):
        with wave.open(str(root/(k+".wav")),"rb") as f:
            return np.frombuffer(f.readframes(f.getnframes()),"<i2").astype(float)
    taper=np.hanning(1200)
    def features(x):
        mag=abs(np.fft.rfft(x.reshape(-1,1200)*taper))[:,2:251]
        return np.log1p(mag/np.maximum(mag.mean(1,keepdims=True),1e-9))
    def norm(z):
        z=z-z.mean(axis=0,keepdims=True)
        return z/max(np.linalg.norm(z),1e-10)
    rows=[]
    for t in json.loads((root/"trials.json").read_text())["trials"]:
        if t["task"]=="work": continue
        q=features(audio(t["query"]))
        ref=[norm(x) for x in np.split(q,2)]
        pos=t["at"]*STEP+round(.073*RATE)
        n=16*STEP
        proposals=[]
        for key in t["pool"]:
            if key.startswith("m"):
                x=audio("b"+str(t["bed"])).copy()
                other=t["query"] if key==t["target"] else "q"+str(t["alternate"])
                clip=unit(audio(other))
                fade=np.linspace(0,1,480)
                clip[:480]*=fade
                clip[-480:]*=fade[::-1]
                x[pos:pos+n]+=clip*np.sqrt(np.mean(x[pos:pos+n]**2))*10**(int(t["task"])/20)
            else:
                x=audio(key)
            coarse=contrast(q,features(x))
            at=coarse["start"]//3200*STEP
            def score(i):
                return min(float((a*norm(b)).sum()) for a,b in zip(ref,np.split(features(x[i:i+n]),2)))
            value,index=max((score(i),i) for i in range(max(0,at-2400),min(len(x)-n,at+2400)+1,240))
            proposals.append((key,(coarse["score"],at),(value,index)))
        for absent in (False,True):
            for method in (1,2):
                key,(s,i)=max(((p[0],p[method]) for p in proposals if not absent or p[0]!=t["target"]),key=lambda r:r[1][0])
                rows.append(dict(query=t["query"],level=t["task"],split=t["split"],method=method,
                    absent=absent,hit=key==t["target"] and abs(i-pos)<=.4*RATE,score=s,error=abs(i-pos)/RATE))
    for method in (1,2):
        cutoff=threshold if method==1 else max(x["score"] for x in rows if not x["split"] and x["absent"] and x["method"]==2)
        for x in rows:
            if x["method"]==method: x["review"]=x["score"]>cutoff
        for level in ("0","-6","-12"):
            r=[x for x in rows if x["split"] and x["method"]==method and x["level"]==level]
            print(method,level,round(cutoff,4),sum(x["hit"] for x in r),sum(x["hit"] and x["review"] for x in r),
                sum(x["review"] and x["absent"] for x in r),sum(x["review"] and not x["hit"] and not x["absent"] for x in r))
    return rows


if __name__=="__main__":
    rows=run(Path(sys.argv[1]),json.loads(Path(sys.argv[2]).read_text())["cutoffs"]["copyFalse"])
    save_new_report(Path(sys.argv[3]),rows)
