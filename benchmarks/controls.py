import os, time, json, sys
from pathlib import Path
from moodify import analyze
from tempfile import TemporaryDirectory
from contextlib import nullcontext
from hashlib import sha256
from moodify.splits import partition
import numpy as np
import soundfile as sf
import io

def fixture(i):
    bpm = 72+i%95
    t = np.arange(16000*8)/16000
    x = np.zeros_like(t)
    for j,pos in enumerate(np.arange(.1,7.97,60/bpm)):
        offset = round(pos*16000)
        x[offset:offset+320] = np.hanning(320)*(.9 if j%4==0 else .55)
    out = io.BytesIO()
    sf.write(out,x,16000,format="WAV")
    return out.getvalue(),bpm

def freeze():
    rows = []
    for i in range(95):
        raw,bpm = fixture(i)
        rows.append(dict(id=sha256(raw).hexdigest(), family=str(bpm),artists=["generator-"+str(i)],bpm=bpm))
    split = partition(rows)
    for row in rows:
        row["split"]=split[row["id"]]
    return rows

if __name__=="__main__":
    manifest=Path(__file__).with_name("controls.json")
    rows=freeze()
    if not manifest.exists():
        manifest.write_text(json.dumps(rows,indent=2))
    assert rows==json.loads(manifest.read_text())
    with TemporaryDirectory() as tmp:
        for split in ("train","validation","test"):
            errors=[]
            for i,r in enumerate(rows):
                if r["split"]==split:
                    report,_,_=analyze(fixture(i)[0],cache=tmp)
                    errors.append(abs((report["analysis"]["rhythm"]["bpm"] or 0)-r["bpm"]))
            print(split,len(errors),max(errors),sum(e<=2 for e in errors))
            assert max(errors)<=2
