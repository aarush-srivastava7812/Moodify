"""Replay checks on retained diagnostic reports in the private pilot directory."""
import json
from pathlib import Path
from r2_three import pick,EDGES,candidates
from r2_army import ARMY,OTHERS,BOUNDS


def read(name):
    return json.loads(Path(name+".json").read_text())


def verify():
    for route,expected in zip(("rawCPU","rawL8","lowCPU","lowL8"),[(13,12,18),(8,7,13),(14,8,12),(8,7,12)]):
        rows=[r for r in read("natural1")["rows"] if not r["dev"] and r["route"]==route]
        assert len(rows)==20
        assert (sum(r["review"] and r["error"]<=2 for r in rows),
                sum(r["false"] for r in rows),sum(r["wrong_reprise"] for r in rows))==expected
    q=[r for r in read("quiet1") if r["delta"]<=-3]
    assert len(q)==16 and [sum(r[k] for r in q) for k in ("work","hit","wrong_review","false_absent")]==[14,3,4,0]
    for filename,targets,negative,expected in [
            ("three2",range(3),(3,4),(20,1,19,15)),("army1",[ARMY],OTHERS,(12,0,10,0))]:
        rows=read(filename)
        assert len({(r["source"],r["target"],r["mark"]) for r in rows})==len(rows)
        for j in negative:
            neg=[r for r in rows if r["target"]==j]
            assert len(neg)==12 and not any(r["review"] for r in neg)
        pos=[r for r in rows if r["target"] in targets and (r["source"],r["target"])!=(0,1)]
        assert not any(r["missing"] for r in pos)
        assert (len(pos),sum(r["top_hit"] for r in pos),sum(bool(r["review"]) for r in pos),
                sum(r["review_hit"] for r in pos))==expected
        for r in pos:
            a,b=BOUNDS if filename=="army1" else EDGES[r["target"]][2:]
            if r["review"]:
                center=r["review"]["center"]
                assert a<=center<=b
                delta=center-((a+b)/2-12+r["mark"]+2.5)
                assert r["review_hit"]==(abs(delta)<=2)
                if filename=="army1": assert 2.59<=delta<=2.81
    peaks,cut=candidates(0,7,ARMY,BOUNDS)
    assert peaks and all(h["end"]<=BOUNDS[0] or h["start"]>=BOUNDS[1] for h in peaks)
    assert pick(peaks,cut)["review"] is None
    assert pick([],0)["review"] is None
    assert pick(peaks,1.1)["review"] is None
    print("Natural diagnostic checks passed")


if __name__=="__main__":
    if not __debug__: raise ValueError("Assertions required")
    verify()
