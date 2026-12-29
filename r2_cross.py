from r2_native import matcher,Path,sys,json,fingerprint,save_new_report
from r2_confirm import confirm


def evaluate(root):
    meta=json.loads((root/"manifest.json").read_text())
    for name,digest in meta["hashes"].items():
        if fingerprint(root/name)!=digest: raise ValueError(name)
    match=matcher(root,root)
    rows=[]
    for t in json.loads((root/"trials.json").read_text()):
        for absent in (False,True):
            (s,a,b),k=max((match(t["query"],k),k) for k in t["pool"] if not absent or k!=t["target"])
            hit=k==t["target"] and max(abs(a-t["offset"]),abs(b-t["offset"]-3.2))<=.4
            rows.append(dict(query=t["query"],level=t["level"],absent=absent,score=s,start=a,end=b,winner=k,
                             hit=hit,review=s>.1836576759815216))
    confirm(root,root,rows,.037243658933186596)
    for level in (-6,-12):
        group=[r for r in rows if r["level"]==level]
        for field in ("review","confirmed"):
            print(level,field,sum(r["hit"] for r in group),sum(r["hit"] and r[field] for r in group),
                  sum(r[field] and not r["hit"] and not r["absent"] for r in group),sum(r["absent"] and r[field] for r in group))
    return rows


if __name__=="__main__":
    save_new_report(Path(sys.argv[2]),evaluate(Path(sys.argv[1])))
