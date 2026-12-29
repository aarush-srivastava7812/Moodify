"""Offline reproduction and invariants for the external R2 pilot."""
import json,sys,tempfile
from pathlib import Path
from r2_external_audio import prepare,fingerprint


def load(name):
    return json.loads(Path(name).read_text())


def check():
    if not __debug__: raise ValueError("Assertions required")
    for directory in ("external1","shifted1","cross1"):
        root=Path(directory)
        for name,digest in load(root/"manifest.json")["hashes"].items():
            assert fingerprint(root/name)==digest,name
    plan=load("external1/trials.json")
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)
        assert json.loads(json.dumps(prepare(p)))==plan
        inputs=list(p.glob("*.wav"))
        assert len(inputs)==194
        assert all(fingerprint(k)==fingerprint(Path("external1")/k.name) for k in inputs)
    print("194 identical regenerated waveforms")
    ids=[{t["query"][1:] for t in plan["trials"] if t["split"]==k} for k in (0,1)]
    assert not ids[0]&ids[1]
    assert not {plan["inventory"][k]["title"] for k in ids[0]} & {plan["inventory"][k]["title"] for k in ids[1]}
    for t in plan["trials"]:
        assert t["target"] in t["pool"] and len(set(t["pool"]))==len(t["pool"])
        if t["task"]=="work": assert "t"+t["query"][1:] not in t["pool"]
    for base in ("external","native","confirm"):
        assert load(base+"1.json")==load(base+"2.json")
    d=load("external1.json")["rows"]
    for method,expected in {"CPU":[5,12,7,1],"L8":[3,14,13,10],"L11":[4,14,11,5]}.items():
        assert [sum(r["hit"] for r in d if r["task"]==level and r["split"] and r["method"]==method)
                for level in ("work","0","-6","-12")]==expected
    shifted=load("shift1.json")
    assert sum(r["hit"] for r in shifted if r["speed"]==100 and r["level"]=="-12")==0
    native=load("confirm1.json")
    assert sum(r["hit"] for r in native if r["speed"]==100 and r["level"]=="-12")==9
    assert not any(r["confirmed"] and not r["hit"] for r in native if r["split"])
    cross=load("cross1.json")
    assert len(cross)==60 and sum(r["confirmed"] and r["hit"] for r in cross)==17
    assert not any(r["confirmed"] and r["absent"] for r in cross)
    errors=[r for r in cross if r["confirmed"] and not r["hit"]]
    assert len(errors)==1 and errors[0]["query"]=="q0_0" and abs(errors[0]["start"]-.6)<.00001
    print("External R2 checks passed")


if __name__=="__main__":
    check()
