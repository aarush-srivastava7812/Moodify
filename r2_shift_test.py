"""Frozen L8 out-of-grid stress test. Thresholds from the original development split."""
from r2_external import Path,view,learned,sys,json,fingerprint,save_new_report,STEP,spectrum,contrast,lru_cache


def test(root,shifted,original):
    for folder in (root,shifted):
        for k,digest in json.loads((folder/"manifest.json").read_text())["hashes"].items():
            if fingerprint(folder/k)!=digest: raise ValueError(k)
    cut=json.loads(original.read_text())["cutoffs"]
    @lru_cache(None)
    def candidate(key,q):
        base=shifted if key[0].isdigit() else root
        h=learned(view(root,q),{key:view(base,key)},1)[0][0]
        c=contrast(spectrum(root/(q+".wav")),spectrum(base/(key+".wav")))
        return dict(id=key,start=h["start"]/16000,end=h["end"]/16000,score=h["score"],
            confirm=c["score"]>cut["copyFalse"] and abs(c["start"]-h["start"])<=2*STEP)
    rows=[]
    for t in json.loads((root/"trials.json").read_text())["trials"]:
        if not t["split"] or t["task"]=="work": continue
        for speed in (100,104):
            expected=t["at"]*.2+.073
            pool=[str(speed)+k if k.startswith("m") else k for k in t["pool"]]
            target=str(speed)+t["target"]
            for absent in (False,True):
                h=max((candidate(k,t["query"]) for k in pool if not absent or k!=target),key=lambda v:v["score"])
                hit=h["id"]==target and max(abs(h["start"]-expected),abs(h["end"]-expected-3.2*speed/100))<=.400001
                rows.append(dict(query=t["query"],level=t["task"],absent=absent,speed=speed,hit=hit,
                    review=h["score"]>cut["L8False"],**h))
    return rows


def report(rows):
    for speed in (100,104):
        for level in ("0","-6","-12"):
            group=[r for r in rows if r["speed"]==speed and r["level"]==level]
            assert len(group)==28
            for confirm in (False,True):
                reviews=[r for r in group if r["review"] and (r["confirm"] or not confirm)]
                print(speed,level,confirm,sum(r["hit"] for r in group),sum(r["hit"] for r in reviews),
                    sum(not r["hit"] and not r["absent"] for r in reviews),sum(r["absent"] for r in reviews))


if __name__=="__main__":
    data=test(*map(Path,sys.argv[1:4]))
    report(data)
    save_new_report(Path(sys.argv[4]),data)
