"""Frequency-disjoint timing sensitivity diagnostic, never a ground-truth label."""
from r2_three import pcm,np,FILES,clips,save_new_report,Path,sys,lru_cache
from r2_army import ARMY,BOUNDS
import json


@lru_cache(None)
def bass(i):
    x=pcm(FILES[i] if isinstance(i,int) else i)
    frames=x[:len(x)//1200*1200].reshape(-1,1200)
    return np.log(1e-8+abs(np.fft.rfft(frames*np.hanning(1200))[:,1:9])**2)


def standard(x):
    y=x-x.mean(axis=-2,keepdims=True)
    return y/np.maximum(1e-10,np.sqrt((y*y).sum(axis=-2,keepdims=True)))


def clock(q,y,anchor):
    scores=[]
    centers=round(anchor*20)+np.arange(-160,161)
    for speed in range(90,111):
        n=round(len(q)*speed/100)
        ref=standard(q[np.rint(np.linspace(0,len(q)-1,n)).astype(int)])
        frame=centers-n//2
        if frame.min()<0 or frame.max()+n>len(y): raise ValueError("incomplete search")
        windows=np.lib.stride_tricks.sliding_window_view(y,n,axis=0)[frame].transpose(0,2,1)
        sims=(standard(windows)*ref).sum(axis=1).mean(axis=1)
        scores.extend((float(s),float((f+n/2)/20),n/len(q)) for s,f in zip(sims,frame))
    best=max(scores)
    second=max(s for s in scores if abs(s[1]-best[1])>=1)
    return dict(center=best[1],scale=best[2],score=best[0],runner=second[1],gap=best[0]-second[0])


def run():
    rows=[]
    for name in ("three2","army1"):
        for r in json.loads(Path(name+".json").read_text()):
            i,j=r["source"],r["target"]
            if j not in (0,1,2,ARMY) or (i,j)==(0,1): continue
            a=round(clips(i)["exposed"][0]*20)
            anchor=sum(BOUNDS)/2 if j==ARMY else clips(j)["quiet"][0]+12
            key=(i,j)
            if key not in clocks:
                clocks[key]=clock(bass(i)[a:a+480],bass(j),anchor)
                print(key,round(anchor,2),{k:round(v,3) for k,v in clocks[key].items()})
            c=clocks[key]
            t=c["center"]+(r["mark"]-9.5)*c["scale"]
            h=r["review"]
            rows.append(dict(source=i,target=j,mark=r["mark"],anchor=anchor,clock=c,
                old=r["review_hit"],delta=h["center"]-t if h else None,
                edge=max(abs(h["start"]-t+5*c["scale"]),abs(h["end"]-t-5*c["scale"])) if h else None))
    return rows


clocks={}
if __name__=="__main__":
    rows=run()
    save_new_report(Path(sys.argv[1]),rows)
