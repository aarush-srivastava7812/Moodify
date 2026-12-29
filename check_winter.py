"""Annotation-only benchmark, run in pilot directory."""
from sparse_passage import consensus
import csv
import io
import sys
import zipfile
from pathlib import Path

import numpy as np
from impact_trial import save_new_report
from verify_passage import compare_context, normalize, verify


class Ranges(io.RawIOBase):
    """Virtual offsets into the pinned Zenodo archive. Fail on missing data."""
    def __init__(self):
        from impact_trial import fingerprint
        self.parts = {}
        for start,name,digest in (
            (310507741,"winter-ann.bin","5801e4a36e5c0c87293dae60fed84d93d755741c52522f46cbbe39eee1395f8c"),
            (515380038,"winter-tail.bin","e410c27208f1fa9ba2f0f6d3a4acb697c80e7106794b901425a23e2556608abf")):
            if fingerprint(Path(name))!=digest:
                raise ValueError("Wrong archive range: "+name)
            self.parts[start]=Path(name).read_bytes()
        self.pos=0

    def seekable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self,offset,whence=0):
        self.pos=(0,self.pos,517380038)[whence]+offset
        return self.pos

    def read(self,size=-1):
        for start,data in self.parts.items():
            i=self.pos-start
            if 0<=i<=len(data):
                part=data[i:] if size<0 else data[i:i+size]
                self.pos+=len(part)
                return part
        raise OSError("Outside annotation ranges")


def annotations():
    with Ranges() as data, zipfile.ZipFile(data) as z:
        for name in z.namelist():
            if name.startswith(("02_Annotations/ann_audio_measure/", "02_Annotations/ann_audio_note/")) and name.endswith(".csv"):
                yield name, z.read(name).decode("utf-8-sig")


def track(files, n, singer, solo):
    key = f"Schubert_D911-{n:02d}_{singer}"
    def rows(kind):
        text = files[f"02_Annotations/ann_audio_{kind}/{key}.csv"]
        return list(csv.DictReader(text.splitlines(), delimiter=";"))
    measures = rows("measure")
    times = np.array([float(r["start"]) for r in measures])
    notes = rows("note")
    tone = np.zeros((int(max(float(r["end"]) for r in notes)*5)+1,12))
    for r in notes:
        if solo and r["instrument"] != "voice":
            continue
        a,b = float(r["start"])*5, float(r["end"])*5
        for j in range(int(a),int(b)+1):
            tone[j,int(r["pitchclass"])] += min(b,j+1)-max(a,j)
    return dict(name=key, identity=key, hop=.2, tone=normalize(np.sqrt(tone)),
                times=times, labels=[r["measure"] for r in measures])


def run(first,second):
    files = dict(annotations())
    for n in range(1,25):
        target = track(files,n,second,False)
        other = track(files,n%24+1,second,False)
        solo = track(files,n,first,True)
        x,y = solo["times"],target["times"]
        if solo["labels"] != target["labels"] or min(np.diff(x))<=0 or min(np.diff(y))<=0:
            yield dict(work=n,skip="measure mismatch")
            continue
        choices = [a for a in range(10,int(x[-1])-10) if a>=x[0] and
                   np.count_nonzero(solo["tone"][5*a:5*a+25].sum(axis=1))>=20]
        if not choices:
            yield dict(work=n,skip="insufficient vocal coverage")
            continue
        at = min(choices,key=lambda a:abs(a-x[-1]/2))
        expected = np.interp([at,at+5],x,y).tolist()
        for mode,source in (("voice",solo),("full",track(files,n,first,False))):
            for present in (True,False):
                pool = [target,other] if present else [other]
                result = compare_context(source,pool,at)
                best = result["candidates"][0]
                chosen = next(t for t in pool if t["identity"]==best["identity"])
                checked = verify(source,chosen,at,result)
                yield dict(work=n,mode=mode,present=present,correct=present and chosen is target,
                           shift=best["shift"],expected=expected if present else None, **checked, **consensus(source,at,checked))


if __name__ == "__main__":
    save_new_report(Path(sys.argv[1]),list(run(*sys.argv[2:4])))
