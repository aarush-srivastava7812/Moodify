"""Secondary 40 ms search ablation, frozen weights, same targets."""
from r2_external import Path,view,np,sys,json,fingerprint,save_new_report,lru_cache


def matcher(root,shifted):
    @lru_cache(None)
    def feature(k):
        return view(shifted if k[0].isdigit() else root,k)
    @lru_cache(None)
    def match(q,k):
        matrix=feature(q)@feature(k).T
        best=(-1,0,0)
        for width in (80,100,120,145):
            idx=np.rint(np.linspace(0,len(matrix)-1,width)).astype(int)
            offsets=np.arange(matrix.shape[1]-width+1)
            score=matrix[idx,offsets[:,None]+np.arange(width)].mean(axis=1)
            i=int(score.argmax())
            best=max(best,(float(score[i]),i*.04,(i+width)*.04))
        return best
    return match


def run(root,shifted):
    for folder in (root,shifted):
        for k,digest in json.loads((folder/"manifest.json").read_text())["hashes"].items():
            if fingerprint(folder/k)!=digest: raise ValueError(k)
    match=matcher(root,shifted)
    rows=[]
    for t in json.loads((root/"trials.json").read_text())["trials"]:
        if t["task"]=="work": continue
        for speed in ([0,100,104] if t["split"] else [0]):
            def name(k):
                return str(speed)+k if speed and k.startswith("m") else k
            start=t["at"]*.2+(.073 if speed else 0)
            end=start+3.2*(speed or 100)/100
            for absent in (True,False):
                pool=[name(k) for k in t["pool"] if not absent or k!=t["target"]]
                (score,a,b),winner=max((match(t["query"],k),k) for k in pool)
                hit=winner==name(t["target"]) and max(abs(start-a),abs(end-b))<=.400001
                rows.append(dict(query=t["query"],level=t["task"],speed=speed,split=t["split"],absent=absent,
                    winner=winner,score=score,hit=hit,start=a,end=b))
    cutoff=max(x["score"] for x in rows if not x["split"] and x["absent"])
    for x in rows: x["review"]=x["score"]>cutoff
    print(cutoff)
    for speed in (0,100,104):
        for level in ("0","-6","-12"):
            group=[x for x in rows if x["split"] and x["speed"]==speed and x["level"]==level]
            assert len(group)==28
            print(speed,level,sum(x["hit"] for x in group),sum(x["hit"] and x["review"] for x in group),
                  sum(x["review"] and not x["hit"] and not x["absent"] for x in group),
                  sum(x["review"] and x["absent"] for x in group))
    return rows


if __name__=="__main__":
    save_new_report(Path(sys.argv[3]),run(Path(sys.argv[1]),Path(sys.argv[2])))
