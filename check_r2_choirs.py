"""Verify artifact lineage, failure counts and post hoc abstentions offline."""
from r2_voice_check import Path,counts,sys,json
from impact_trial import fingerprint
from r2_choir_context import extend


def test():
    if not __debug__: raise ValueError("Assertions required")
    expected=json.loads(Path(__file__).with_name("choir-hashes.json").read_text())
    for name,digest in expected.items():
        if fingerprint(Path(name))!=digest: raise ValueError(name)
    load=lambda name:json.loads(Path(name+".json").read_text())
    initial=load("choir1")
    d=load("choir2")
    assert d==load("choir3")
    assert len(d["rows"])==248 and len(d["skipped"])==4
    for row in initial["rows"]:
        if row["method"]!="register": continue
        match,=[r for r in d["rows"] if not r["extra"] and r["method"]=="baseline" and
                all(row[k]==r[k] for k in ("piece","take","part","index"))]
        assert row["positive"]==match["full"] and row["absent"]==match["minus"]
    rows=load("voices1")
    assert len(rows)==36 and len({(r["band"],r["take"],r["part"],r["at"]) for r in rows})==36
    assert counts(rows,"review")==[24,6,8,3]
    assert counts(rows,"confirmed")==[16,6,0,3]
    assert extend(rows)==load("context-voices1")
    assert counts(rows,"stable")==[16,1,0,1]
    print("Choir diagnostic regression passed")


if __name__=="__main__":
    test()
