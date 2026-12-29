"""Additional test only. Seek a persistent query peak among two target peaks."""
import json,sys,wave
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import numpy as np
from check_diagnostic import family,rank,STEP,RATE,read_track
from impact_trial import save_new_report


def spectrum(path):
    with wave.open(str(path),"rb") as f:
        if f.getframerate()!=RATE or f.getnchannels()!=1 or f.getsampwidth()!=2:
            raise ValueError("Expected diagnostic PCM")
        x=np.frombuffer(f.readframes(f.getnframes()),"<i2").reshape(-1,STEP)
    return np.abs(np.fft.rfft(x*np.hanning(STEP)))[:,32:361]


def support(query,candidate,key):
    # Restrict this extra review route to rigid, unshifted returns.
    if len(query)!=len(candidate) or key!=0:
        return 0.
    peaks=query.argmax(axis=1)
    top=candidate.argmax(axis=1)
    remaining=candidate.copy()
    remaining[abs(np.arange(candidate.shape[1])-top[:,None])<6]=0
    second=remaining.argmax(axis=1)
    floor=candidate.max(axis=1)*.2
    follows=(abs(peaks-top)<=4)|((abs(peaks-second)<=4)&(remaining.max(axis=1)>floor))
    return float(min(x.mean() for x in np.array_split(follows,2)))


def evaluate(folder,marks):
    tracks={m["id"]:read_track(folder/m["id"],None) for m in marks}
    spectra={n:spectrum(folder/n) for n in tracks}
    pool={m["id"]:tracks[m["id"]] for m in marks if m["role"] not in ("reference","empty")}
    truth={m["id"]:m for m in marks}
    rows=[]
    for m in marks:
        if m["role"] not in ("reference","empty"): continue
        a,b=m["start"]//STEP,m["end"]//STEP
        q={k:tracks[m["id"]][k][a:b] for k in ("tone","active","attacks")}
        # Separate hard-negative run excludes every legitimate alternative.
        for absent in ([False,True] if m["role"]=="reference" else [True]):
            targets={n:t for n,t in pool.items() if not absent or m["role"]=="empty"
                     or truth[n]["parent"]!=m["parent"] or truth[n]["role"]=="decoy"}
            for h in rank(q,targets,True):
                t=truth[h["id"]]
                s=support(spectra[m["id"]][a:b],spectra[h["id"]][h["start"]//STEP:h["end"]//STEP],h["shift"])
                correct=not absent and t["parent"]==m["parent"] and t["role"]!="decoy" and max(abs(h[k]-t[k]) for k in ("start","end"))<=2*STEP
                rows.append(dict(query=m["id"],absent=absent,correct=correct,support=s,
                            old=h["score"]>=.75,new=h["score"]>=.75 or s>=.7,**h))
    return rows


def run():
    for name in ("dev36","reserved36"):
        folder=Path(name)
        yield name,evaluate(folder,json.loads((folder/"results.json").read_text())["marks"])
    original=np.random.default_rng
    for batch in range(4):
        with TemporaryDirectory() as tmp:
            folder=Path(tmp)
            with patch.object(np.random,"default_rng",lambda seed:original(seed+10000*(batch+1))):
                marks=[m for i in range(6) for m in family(folder,i)]
            yield "seed"+str(batch),evaluate(folder,marks)


if __name__=="__main__":
    data=dict(run())
    for name,rows in data.items():
        print(name,[(sum(r[k] and r["correct"] for r in rows),sum(r[k] and not r["correct"] for r in rows)) for k in ("old","new")])
    save_new_report(Path(sys.argv[1]),data)
