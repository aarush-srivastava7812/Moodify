"""Evaluation only. MSAF/SPAM features are restricted to noncommercial research."""
import io
import json
import sys
import tarfile
from pathlib import Path
import numpy as np
from context_returns import paths
from return_audit import normalize
from impact_trial import save_new_report


def consensus(path):
    labels=json.loads(path.read_text(encoding="utf8"))["annotations"]
    layers=[a["data"] for a in labels if a["namespace"]=="segment_salami_upper"]
    def intervals(layer):
        return [(r["time"],r["time"]+r["duration"],r["value"]) for r in layer
                if r["duration"]>=5 and str(r["value"]).lower() not in ("silence","n","z","x","end","sil","start","")]
    if len(layers)<2:
        return None
    a,b=map(intervals,layers[:2])
    agreed=[]
    for start,end,label in a:
        for i,(x,y,other) in enumerate(b):
            if max(abs(x-start),abs(y-end))<=.4:
                agreed.append((start,end,label,other))
                b.pop(i)
                break
    return dict(total=len(a),agreed=agreed)


def search(tone,start,end):
    # Within-recording sections, one key, free endpoints outside query.
    a,b=round(start/.4),round(end/.4)
    q=tone[a:b]
    best=None
    for base,t in [(0,tone[:a]),(b,tone[b:])]:
        if len(t)*2<len(q):
            continue
        sim=q@t.T
        mapping=paths(sim,trace=True)
        candidate=[float(paths(sim[None])),(base+mapping[0])*.4,(base+mapping[-1]+1)*.4]
        if best is None or candidate[0]>best[0]:
            best=candidate
    return best


def evaluate(labeler=consensus):
    labels={p.name:labeler(p) for p in sorted(Path(".").glob("*.jams")) if p.name.startswith(("SALAMI-","SPAM-"))}
    archive=io.BytesIO(Path("spam-part.tgz").read_bytes()+Path("spam-rest.tgz").read_bytes())
    rows=[]
    used=[]
    with tarfile.open(fileobj=archive,mode="r|gz") as t:
        while True:
            try:
                item=t.next()
                if not item:
                    break
                if not item.isfile() or item.size>250000000:
                    raise ValueError("Unexpected feature entry")
                raw=t.extractfile(item).read()
            except (EOFError,tarfile.ReadError):
                break
            name="SPAM-"+Path(item.name).stem+".jams"
            if not labels.get(name):
                continue
            d=json.loads(raw)
            g=d["globals"]
            hop=g["hop_length"]/g["sample_rate"]
            p=np.array(d["pcp"]["framesync"])
            assert abs(len(p)*hop-g["dur"])<.2 and p.shape[1]==12
            bins=(np.arange(len(p))*hop/.4).astype(int)
            sums=np.zeros((bins[-1]+1,12))
            np.add.at(sums,bins,p)
            tone=normalize(sums/np.bincount(bins)[:,None])
            tone=normalize(tone-tone.mean(axis=0))
            used.append(name)
            marks=labels[name]["agreed"]
            for a,b,l,k in marks:
                expected=[[x,y] for x,y,u,v in marks if (b<=x or a>=y) and l==u and k==v]
                if not expected:
                    continue
                top=search(tone,a,b)
                err=min(max(abs(top[1]-x),abs(top[2]-y)) for x,y in expected) if top else None
                rows.append(dict(file=name,mark=[a,b],expected=expected,top=top,error=err))
    return dict(labels=labels,used=used,rows=rows)


if __name__=="__main__":
    data=evaluate()
    save_new_report(Path(sys.argv[1]),data)
    for prefix in ("SALAMI","SPAM"):
        layers=[v for k,v in data["labels"].items() if k.startswith(prefix) and v]
        print(prefix,len(layers),sum(len(v["agreed"]) for v in layers),sum(v["total"] for v in layers))
    print(data["used"],len(data["rows"]),sum(r["error"] is not None and r["error"]<=.400001 for r in data["rows"]))
