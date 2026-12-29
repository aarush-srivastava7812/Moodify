from check_offsets import level
from section_offsets import references,group
from impact_trial import save_new_report
from pathlib import Path
import numpy as np
import sys,json


def stratify():
    prior=json.loads(Path("continuous1.json").read_text())
    ok={r["name"] for r in json.loads(Path("offsets1.json").read_text()) if r["error"]<=.4}
    _,tracks,refs=references()
    assert refs==prior["refs"]
    rows=[]
    for r in prior["rows"]:
        if r["dev"] or r["mode"]!="shift": continue
        ref=refs[r["target"]]
        y=level(tracks[ref["track"]])
        start,end=[round(ref[k]*20) for k in ("start","end")]
        n=end-start
        typical=np.median([np.median(y[i:i+n]) for i in range(0,len(y)-n+1,20)])
        delta=float(np.median(y[start:end])-typical)
        rows.append(dict(query=r["query"],target=r["target"],delta=delta,checked=r["query"] in ok and r["target"] in ok,
            work=r["won"],hit=r["won"] and r["error"]<=.4,wrong_review=r["review"] and not (r["won"] and r["error"]<=.4),
            false_absent=r["false"]))
    return rows


if __name__=="__main__":
    rows=stratify()
    for checked in (False,True):
        for name,pred in (("lower",lambda x:x<0),("upper",lambda x:x>=0),("low3",lambda x:x<=-3)):
            subset=[r for r in rows if (not checked or r["checked"]) and pred(r["delta"])]
            print(checked,name,len(subset),len({group(r["target"])[:-1] for r in subset}),
                  *[sum(r[k] for r in subset) for k in ("work","hit","wrong_review","false_absent")])
    save_new_report(Path(sys.argv[1]),rows)
