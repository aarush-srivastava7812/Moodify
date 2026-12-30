"""Audit timestamp coverage and fixed speech controls."""
from pathlib import Path
import csv,json,sys
import numpy as np


def audit():
    files=sorted(Path("timings4").glob("*.csv"))
    if len(files)!=79:
        raise ValueError("Expected 79 timing files")
    gaps=[]
    totals=np.zeros(5,dtype=int)
    for path in files:
        with path.open(encoding="utf-8-sig") as handle:
            rows=list(csv.DictReader(handle))
        a,b=np.array([[float(r[k]) for k in ("word_start","word_end")] for r in rows]).T
        valid=np.isfinite(a)&(a>=0)
        totals += [len(a),valid.sum(),(np.isfinite(b)&valid&(b>=a)).sum(),
                   (np.isfinite(b)&(b<a)).sum(),(np.diff(a)<0).sum()]
        gaps.extend(np.diff(a)[valid[:-1]&valid[1:]&(np.diff(a)>0)])
    print("rows starts valid_ends reversed nonmonotonic",totals,"median gap",np.median(gaps))


def report(path):
    rows=json.loads(Path(path).read_text())
    if len(rows)!=6:
        raise ValueError("Incomplete run")
    for name in ("uniform","clean","mix","vocal","overlap","missing"):
        errors=[]
        repeats=0
        deleted=0
        for row in rows:
            spans=row["estimates"][name]
            if len(spans)!=6:
                raise ValueError(name)
            for i,(a,b) in enumerate(spans):
                if i==4 and name=="missing":
                    deleted+=1
                    continue
                error=abs(a-row["marks"][i][0])
                errors.append(error*1000)
                repeats+=int(abs(a-row["marks"][(i+3)%6][0])<error)
        print(name,len(errors),np.round(np.percentile(errors,[50,95]),1),
              sum(e<=100 for e in errors),sum(e<=250 for e in errors),repeats,deleted)


if __name__=="__main__":
    audit()
    report(sys.argv[1])
