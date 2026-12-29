"""Check the frozen regression record and diagnostic matched-risk ceiling."""
from pathlib import Path
import json,sys
import numpy as np
from check_r2 import summarize


def verify(root,diagnostic,real):
    summarize(root,diagnostic,real)
    data=json.loads(diagnostic.read_text())
    pilot=json.loads(real.read_text())
    fresh=[r for r in data if r["set"]=="fresh"]
    assert len(fresh)==18 and sum(r["absent"] for r in fresh)==12
    expected={"CPU":(18,6,0),"L8":(11,0,1),"L11":(13,3,1),"rerank":(18,6,3),
              "fusion":(18,0,0),"L8slow":(10,2,2),"L11slow":(10,2,2),"L8half":(11,0,1)}
    for k,(hits,accepted,false) in expected.items():
        picks=[h for r in fresh for h in r["picks"][k]]
        assert sum(p["hit"] for p in picks)==hits
        assert sum(p["aligned_hit"] for p in picks)==hits
        assert sum(bool(r["picks"][k][0]["review"]) for r in fresh if r["absent"])==false
        if k!="fusion":
            assert sum(bool(r["picks"][k][0]["review"]) and r["picks"][k][0]["hit"] for r in fresh)==accepted
        if k!="fusion":
            # Descriptive only. Never use the evaluation maximum for decisions.
            ceiling=max(r["picks"][k][0]["score"] for r in fresh if r["absent"])
            print(k,"post hoc zero-error count",sum(r["picks"][k][0]["hit"] and r["picks"][k][0]["score"]>ceiling for r in fresh))
    for name,matches in {"CPU":7,"L8":10,"rerank":7,"fusion":9}.items():
        assert sum(any(p["id"]==r["mate"] for p in r["picks"][name]) for r in pilot if not r["absent"])==matches
    for r in data:
        assert [(h["id"],h["start"],h["end"]) for h in r["picks"]["L8"]]==[(h["id"],h["start"],h["end"]) for h in r["picks"]["L8half"]]
    print("Frozen evidence regression passed")


if __name__=="__main__":
    if not __debug__: raise ValueError("Assertions required")
    verify(*map(Path,sys.argv[1:]))
