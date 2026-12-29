"""Post hoc three-statement structural check. No target timings used to rank."""
from r2_natural_cache import pcm,clips,EDGES,FILES,MARKS,Path,np,sys,save_new_report
from return_audit import normalize
from functools import lru_cache


@lru_cache(None)
def track(i):
    raw=pcm(FILES[i] if isinstance(i,int) else i)
    x=raw[:len(raw)//4800*4800].reshape(-1,4800)
    spec=abs(np.fft.rfft(x*np.hanning(4800)))**2
    freq=np.fft.rfftfreq(4800,1/24000)
    valid=(freq>=165)&(freq<=1800)
    bins=np.rint(12*np.log2(freq[valid]/440)).astype(int)%12
    p=normalize(np.sqrt(spec[:,valid]@np.eye(12)[bins]))
    return p,(x*x).mean(1),spec[:,240:1200].sum(1),spec[:,20:240].sum(1)


def candidates(i,mark,j,blocked=None,*,query_frame=None):
    a=query_frame if query_frame is not None else round((clips(i)["exposed"][0]+mark-2.5)*5)
    q=track(i)[0][a:a+50]
    y,power,high,mid=track(j)
    rng=np.random.default_rng(784)
    blocks=np.arange(50).reshape(10,5)
    orders=np.stack([blocks]+[rng.permutation(blocks) for _ in range(19)]).reshape(20,50)
    best=-1
    peaks=[]
    for n in (40,50,62):
        idx=np.rint(np.linspace(0,49,n)).astype(int)
        for k in range(12):
            sim=np.roll(q,k,axis=1)@y.T
            # Collapse along each reference index to avoid copying all windows.
            table=np.lib.stride_tricks.sliding_window_view(sim,n,axis=1)
            scores=np.zeros((20,table.shape[1]))
            for pos,ix in enumerate(idx):
                scores+=table[orders[:,ix],:,pos]
            scores/=n
            if blocked:
                starts=np.arange(scores.shape[1])
                scores[:,(starts/5<blocked[1])&((starts+n)/5>blocked[0])]=-np.inf
            best=max(best,float(scores[1:].max()))
            for start in np.argsort(-scores[0])[:100]:
                if not np.isfinite(scores[0,start]): break
                e=int(start)+n
                peaks.append(dict(score=float(scores[0,start]),shift=k,start=int(start)/5,end=e/5,
                    center=(int(start)+e)/10,energy=float(power[start:e].mean()),
                    brightness=float(high[start:e].sum()/max(mid[start:e].sum(),1e-10))))
    return sorted(peaks,key=lambda h:-h["score"]),best


def pick(peaks,cut):
    chosen=[]
    for h in peaks:
        if chosen and (h["shift"]!=chosen[0]["shift"] or any(abs(h["start"]-p["start"])<18 for p in chosen)): continue
        chosen.append(h)
        if len(chosen)==3: break
    if not chosen: return dict(top=None,review=None)
    top=chosen[0]
    accept=None
    if len(chosen)==3 and chosen[-1]["score"]>cut:
        a,b,c=sorted(chosen,key=lambda p:p["start"])
        if b["energy"]<c["energy"] and b["brightness"]>a["brightness"]:
            accept=b
    return dict(top=top,review=accept,three=chosen)


def run():
    rows=[]
    for i in range(3):
        for mark in MARKS:
            for j in range(5):
                if j==i: continue
                peaks,cut=candidates(i,mark,j)
                result=pick(peaks,cut)
                row=dict(source=i,mark=mark,target=j,cut=cut,**result)
                if j<3:
                    row["missing"]=pick(*candidates(i,mark,j,EDGES[j][2:]))["review"]
                    expected=clips(j)["quiet"][0]+mark+2.5
                    for key in ("top","review"):
                        row[key+"_hit"]=bool(result[key] and abs(result[key]["center"]-expected)<=2)
                rows.append(row)
    return rows


def report(rows):
    related=[r for r in rows if r["target"]<3 and (r["source"],r["target"])!=(0,1)]
    unrelated=[r for r in rows if r["target"]>=3]
    print("n top proposed correct missing_false unrelated_false unrelated_n",len(related),
        sum(r["top_hit"] for r in related),sum(bool(r["review"]) for r in related),sum(r["review_hit"] for r in related),
        sum(bool(r["missing"]) for r in related),sum(bool(r["review"]) for r in unrelated),len(unrelated))


if __name__=="__main__":
    rows=run()
    report(rows)
    save_new_report(Path(sys.argv[1]),rows)
