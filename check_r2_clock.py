"""Local diagnostic regression, run from the R2 pilot folder."""
import json
from pathlib import Path
from r2_bricks_check import verify,unique
from r2_clock import clock,np,ARMY
from r2_marches import MARCHES


def read(name):
    return json.loads(Path(name+".json").read_text())


def check():
    q=np.random.default_rng(313).normal(size=(480,8))
    y=np.zeros((1000,8))
    y[280:760]=q
    assert clock(q,y,25)["center"]==26
    rows=read("clock1")
    assert len(rows)==32
    for j,expected in [(0,(8,8,8,8)),(1,(4,0,4,4)),(2,(8,7,3,3)),(ARMY,(12,0,10,10))]:
        s=[r for r in rows if r["target"]==j]
        assert (len(s),sum(r["old"] for r in s),
                sum(r["delta"] is not None and abs(r["delta"])<=2 for r in s),
                sum(r["edge"] is not None and r["edge"]<=.4 for r in s))==expected
    m=read("marches1")
    assert len(m)==len({(r["source"],r["target"],r["mark"]) for r in m})==76
    assert sum(r["masked"] for r in m)==12 and all(r["review"] is None for r in m)
    assert all(r["target"]!=r["source"] and (r["masked"] or r["target"] in MARCHES or r["source"] in MARCHES) for r in m)
    b=verify()
    assert b==read("bricks2") and b["works"]==10 and b["tables"]==193
    rs=b["rows"]
    assert len(rs)==249 and all(r["error"]<=.4 for r in rs)
    assert (sum(r["best"]==r["block"] for r in rs),sum(r["absent"] is not None for r in rs))==(188,195)
    assert (sum(r["strict"]==r["block"] for r in rs),sum(r["strict"] is None for r in rs),
            sum(r["missing"] is not None for r in rs))==(52,176,22)
    v=[(0,.5),(1,2)]
    assert unique(v,{1:v,2:v}) is None and unique(v,{}) is None
    print("Timing and rejection checks passed")


if __name__=="__main__":
    if not __debug__: raise ValueError("Assertions required")
    check()
