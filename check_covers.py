"""Closed-section retrieval on Utrecht CSV. Read only section features."""
import io,json,re,sys,zipfile
from pathlib import Path
import numpy as np
from impact_trial import fingerprint,save_new_report


def read():
    chunk,tail=map(Path,("csv-features.bin","csv-tail.bin"))
    if [fingerprint(p).lower() for p in (chunk,tail)]!=["621fcc7584811465ac37ecaa0e2e0e3427d6992859279a09672dd3235c397307","a1f901ce88e76130bd1b0079d5641b8c5afcbd574eb6aa2da62c8a4b6e6ac47a"]:
        raise ValueError("Unexpected analysis archive")
    with zipfile.ZipFile(tail) as z:
        entries=[i for i in z.infolist() if i.filename.startswith("Section-Analysis/") and not i.is_dir()]
        z.fp.close()
        z.fp=io.BytesIO(chunk.read_bytes())
        for i in entries:
            i.header_offset+=20789533-158562
            i._end_offset+=20789533-158562
            if not i.filename.endswith(".json") or not i.file_size:
                print("skip",i.filename); continue
            d=json.loads(z.read(i))
            name=i.filename.split("/")[-1][3:-9]
            m=re.fullmatch(r"(\d+)([A-Za-z]+)-+(\d+)",name)
            if not m: raise ValueError(name)
            seg=d["segments"]
            starts=np.array([s["start"] for s in seg])
            end=starts[-1]+seg[-1]["duration"]
            p=np.array([s["pitches"] for s in seg])
            assert p.shape==(len(seg),12) and np.isfinite(p).all() and np.all(np.diff(starts)>=0)
            idx=np.searchsorted(starts,(np.arange(512)+.5)*end/512,side="right")-1
            values=p[idx.clip(min=0)].reshape(32,16,12).mean(axis=1)
            yield name,int(m[1]),m[2],values


def score(x,center):
    if center:
        x=x-x.mean(axis=1,keepdims=True)
    x=x/np.maximum(np.linalg.norm(x,axis=(1,2),keepdims=True),1e-10)
    flat=x.reshape(len(x),-1)
    return np.maximum.reduce([np.roll(x,k,axis=2).reshape(len(x),-1)@flat.T for k in range(12)])


def test():
    items=list(read())
    report={}
    for center in (False,True):
        cutoff=None
        for dev in (True,False):
            names,fam,section,features=map(np.array,zip(*(r for r in items if (r[1]%3==0)==dev)))
            scores=score(features,center)
            rows=[]
            for i,row in enumerate(scores):
                pos=(fam==fam[i]) & (section==section[i])
                pos[i]=False
                if not pos.any(): continue
                neg=fam!=fam[i]
                order=[j for j in np.argsort(-row) if pos[j] or neg[j]]
                j=order[0]
                rows.append(dict(query=str(names[i]),top=str(names[j]),correct=bool(pos[j]),
                    hit3=bool(pos[order[:3]].any()),best=float(row[j]),absent=float(row[neg].max())))
            if dev: cutoff=max(r["absent"] for r in rows)
            summary=dict(center=center,dev=dev,works=len(set(fam)),n=len(rows),pool=len(names),cutoff=cutoff,
                top=sum(r["correct"] for r in rows),top3=sum(r["hit3"] for r in rows),
                good=sum(r["correct"] and r["best"]>cutoff for r in rows),
                wrong=sum(not r["correct"] and r["best"]>cutoff for r in rows),
                false=sum(r["absent"]>cutoff for r in rows))
            print(summary)
            report[str((center,dev))]=dict(summary=summary,rows=rows)
    return report


if __name__=="__main__":
    save_new_report(Path(sys.argv[1]),test())
