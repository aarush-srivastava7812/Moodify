"""Work identity only. Real passages have no independent endpoint labels."""
from r2_eval import REAL,view,learned,rank,rerank,take,read_track,STEP,chain,Path,sys,save_new_report,fingerprint,json


def run(root):
    files=REAL
    tracks={k:read_track(Path(k),Path("features")) for k in files}
    embeddings={k:view(root,k) for k in files}
    for i in (0,1,2,3,5):
        name=files[i]
        mate=files[i^1] if i<4 else files[6]
        others=[k for k in files if k not in (name,mate)]
        for at in ([10,25,40] if i<4 else [10,30,50,70,90,110]):
            cpu={k:tracks[name][k][at*5:at*5+25] for k in ("tone","active","attacks")}
            q=view(root,name+str(at))
            for absent in (False,True):
                names=others if absent else others+[mate]
                a=rank(cpu,{k:tracks[k] for k in names},True)
                b,s=learned(q,{k:embeddings[k] for k in names},1)
                c=rerank(a,s)
                d=take(chain.from_iterable(zip(a,b)))
                yield dict(name=name,mate=mate,at=at,absent=absent,picks=dict(CPU=a,L8=b,rerank=c,fusion=d))


if __name__=="__main__":
    from r2_cache import validate
    validate(Path(sys.argv[1]))
    root=Path(sys.argv[1])
    rows=list(run(root))
    for grace in (False,True):
        rr=[r for r in rows if (r["name"]=="strings.wav")==grace and not r["absent"]]
        for m in rr[0]["picks"]:
            print(grace,m,sum(r["picks"][m][0]["id"]==r["mate"] for r in rr),
                  sum(any(x["id"]==r["mate"] for x in r["picks"][m]) for r in rr))
    save_new_report(Path(sys.argv[2]),rows)
