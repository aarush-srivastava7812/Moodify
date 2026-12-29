"""Natural restatement diagnostic. No soundtrack reconstruction or training."""
from r2_eval import np,sys,Path,json,fingerprint,view,save_new_report,read_track
from r2_natural_cache import MARKS,FILES,clips
from return_audit import rescale
from search_pool import shortlist
from functools import lru_cache

RATIOS=(.8,1,1.25,1.5,1.8)


def estimate(query,target,model):
    options=[]
    if model=="CPU":
        for ratio in RATIOS:
            n=round(len(query["tone"])*ratio)
            q=dict(tone=rescale(query["tone"],n),attacks=rescale(query["attacks"],n),active=np.ones(n))
            for method,value,i,key in shortlist(q,target):
                if method=="tonal": options.append((float(value),i/5,(i+n)/5,int(key)))
    else:
        matrix=query@target.T
        for ratio in RATIOS:
            width=round(len(query)*ratio)
            idx=np.rint(np.linspace(0,len(query)-1,width)).astype(int)
            offsets=np.arange(matrix.shape[1]-width+1)
            scores=matrix[idx,offsets[:,None]+np.arange(width)].mean(axis=1)
            i=int(scores.argmax())
            options.append((float(scores[i]),i/25,(i+width)/25,0))
    score,start,end,key=max(options)
    return dict(score=score,start=start,end=end,rotation=key)


def experiment(root):
    meta=json.loads((root/"manifest.json").read_text())
    for folder,kind in ((root,"files"),(Path("."),"sources")):
        for k,sha in meta[kind].items():
            if fingerprint(folder/k)!=sha: raise ValueError(k)
    @lru_cache(None)
    def feature(name,m):
        if m=="CPU": return read_track(root/(name+".wav"),None)
        return view(root,name)
    rows=[]
    cuts={}
    for prefix in ("raw","low"):
        for m in ("CPU","L8"):
            batch=[]
            for i in range(3):
                for j in range(3):
                    if i==j: continue
                    targets=dict(quiet=f"{j}quiet",loud=f"{j}loud",bridge=f"{j}bridge",rossini="3other",piano="4other")
                    for mark in MARKS:
                        q=feature(f"{prefix}{i}q{mark}",m)
                        guesses={k:estimate(q,feature(prefix+v,m),m) for k,v in targets.items()}
                        a,b=guesses["quiet"]["start"],guesses["quiet"]["end"]
                        neg=max(guesses[k]["score"] for k in ("bridge","rossini","piano"))
                        r=dict(route=prefix+m,source=i,target=j,mark=mark,dev=i==0 and j==1,
                            guesses=guesses,error=abs((a+b)/2-mark-2.5),negative=neg)
                        batch.append(r)
            cutoff=max(r["negative"] for r in batch if r["dev"])
            cuts[prefix+m]=cutoff
            for r in batch:
                g=r["guesses"]
                s=g["quiet"]["score"]
                r["wins"]=s>r["negative"]
                r["specific"]=r["wins"] and s>g["loud"]["score"]
                r["review"]=r["specific"] and s>cutoff
                r["false"]=r["negative"]>cutoff
                r["wrong_reprise"]=g["loud"]["score"]>max(cutoff,r["negative"])
                r["unrelated"]=max(g[k]["score"] for k in ("rossini","piano"))>cutoff
            rows.extend(batch)
    return dict(cuts=cuts,rows=rows)


def report(data):
    print("route n local wins specific reviewed good bad absent unrelated loud_when_quiet_absent")
    for route in data["cuts"]:
        rr=[r for r in data["rows"] if r["route"]==route and not r["dev"]]
        print(route,len(rr),sum(r["error"]<=2 for r in rr),*[sum(r[k] for r in rr) for k in ("wins","specific","review")],
            sum(r["error"]<=2 and r["review"] for r in rr),sum(r["error"]>2 and r["review"] for r in rr),
            *[sum(r[k] for r in rr) for k in ("false","unrelated","wrong_reprise")])


if __name__=="__main__":
    result=experiment(Path(sys.argv[1]))
    report(result)
    save_new_report(Path(sys.argv[2]),result)
