"""Re-run the final R1 evidence checks. Does not modify the search defaults."""
from check_continuous import run
from check_offsets import audit
from pair_dimensions import report
from pathlib import Path
from impact_trial import save_new_report
import sys


def verify():
    if not __debug__:
        raise ValueError("Run without -O")
    data=run()
    controls=audit()
    pairs=list(report())
    assert len(pairs)==5 and all(p["emotional"]["reported"] is None for p in pairs[1:])
    assert pairs[2]["progression"]["level_change_db"][0]>0>pairs[2]["progression"]["level_change_db"][1]
    assert pairs[1]["musical"]["best"]<pairs[3]["musical"]["best"]
    assert pairs[1]["perceptual"]["spectral_cosine"]>pairs[3]["perceptual"]["spectral_cosine"]
    refs=data["refs"]
    assert len(refs)==len(controls)==92
    verified={r["name"] for r in controls if r["error"]<=.4}
    assert len(verified)==67 and not any(r["unrelated"] for r in controls)
    for mode,expected in (("fixed",(30,2,4,19,1,6)),("shift",(35,4,9,18,1,1))):
        rows=[r for r in data["rows"] if not r["dev"] and r["mode"]==mode]
        assert len(rows)==42
        assert all(len({refs[r[k]]["track"] for k in ("query","target","other")})==3 for r in rows)
        counts=(sum(r["won"] for r in rows),sum(r["won"] and r["error"]<=.4 for r in rows),
                sum(r["won"] and r["overlap"]>=.5 for r in rows),sum(r["review"] for r in rows),
                sum(r["review"] and not r["won"] for r in rows),sum(r["false"] for r in rows))
        assert counts==expected,counts
    subset=[r for r in rows if {r["query"],r["target"]}<=verified]
    assert len(subset)==22 and sum(r["won"] and r["error"]<=.4 for r in subset)==1
    return dict(continuous=data,offset_audit=controls,pairs=pairs)


if __name__=="__main__":
    save_new_report(Path(sys.argv[1]),verify())
