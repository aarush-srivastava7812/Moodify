from r2_eval import *


def summarize(root,diagnostic,real):
    data=json.loads(diagnostic.read_text())
    pilot=json.loads(real.read_text())
    from r2_cache import validate
    validate(root)
    assert len(data)==36 and len(pilot)==36
    for method in data[0]["picks"]:
        def count(group):
            rr=[r for r in data if r["set"]==group]
            hh=[h for r in rr for h in r["picks"][method]]
            assert all(len(r["picks"][method])==3 for r in rr)
            return [sum(h["hit"] for h in hh),sum(h["aligned_hit"] for h in hh)]
        fresh=[r for r in data if r["set"]=="fresh"]
        roles=[sum(h["hit"] and h["role"]==k for r in fresh for h in r["picks"][method]) for k in ("transfer","duration","buried")]
        correct=sum(bool(r["picks"][method][0]["review"]) and r["picks"][method][0]["hit"] for r in fresh)
        print(method,count("reserved36"),count("fresh"),roles,correct)
        if method!="fusion" and method in pilot[0]["picks"]:
            limit=max(r["picks"][method][0]["score"] for r in data if r["set"]=="dev36" and r["absent"])
            print("pilot diagnostic threshold",sum(r["picks"][method][0]["score"]>limit for r in pilot if r["absent"]))
    def ids(row,m):
        return [(h["id"],h["start"],h["end"]) for h in row["picks"][m]]
    print("half identical",sum(ids(r,"L8")==ids(r,"L8half") for r in data))
    for k in ("CPU","L8"):
        print(k,"seconds",np.median([r["times"][k] for r in data if r["set"]=="fresh"]))
    for m in ("CPU","L8"):
        print(m,"unique wrong-work tops",[(r["name"],r["at"]) for r in pilot if not r["absent"] and r["picks"][m][0]["id"]!=r["mate"] and r["picks"]["CPU" if m=="L8" else "L8"][0]["id"]==r["mate"]])
    start=time.perf_counter()
    cue=[]
    for folder in [Path("dev36"),Path("reserved36"),root/"fresh"]:
        for mark in json.loads((folder/"results.json").read_text())["marks"]:
            if mark["role"]!="reference": continue
            name=folder.name+"_"+mark["id"]+".npy"
            q=np.load(root/name)
            full=np.load(root/name.replace(".npy","_cue.npy"))
            i=round(mark["start"]*25/16000)
            cue.append((normalize(q.reshape(-1,1024))*normalize(full[:,i:i+q.shape[1]].reshape(-1,1024))).sum(1).reshape(2,-1).mean(1))
    print("standalone vs cue",np.min(cue,0),np.mean(cue,0),"read and compare",time.perf_counter()-start)


if __name__=="__main__":
    summarize(*map(Path,sys.argv[1:]))
