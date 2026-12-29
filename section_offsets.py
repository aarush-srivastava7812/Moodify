"""Independent of pitch retrieval, locate the provided excerpts by timbre offsets."""
from collections import defaultdict
from pathlib import Path
import io,json,re,zipfile
import numpy as np
from impact_trial import fingerprint


def records(file,offset,prefix):
    data=Path(file).read_bytes()
    with zipfile.ZipFile("csv-tail.bin") as z:
        entries=[i for i in z.infolist() if i.filename.startswith(prefix+"/") and i.filename.endswith(".json") and i.file_size]
        z.fp.close()
        z.fp=io.BytesIO(data)
        for i in entries:
            i.header_offset+=20789533-offset
            i._end_offset+=20789533-offset
            d=json.loads(z.read(i))
            yield Path(i.filename).name.split(".")[0],d["segments"],float(d["track"]["duration"])


def group(name):
    return name.removeprefix("AM-").split("-")[0]


def locate(clip,track):
    seg,duration=clip
    full,length=track
    q=[s for s in seg if .2<s["start"]<duration-.2]
    if len(q)<6 or not full: return None
    def features(rows):
        return np.asarray([r["timbre"][1:] for r in rows])
    a,b=features(q),features(full)
    distance=(b*b).sum(axis=1)-2*a@b.T
    times=np.array([r["start"] for r in q])
    delta=np.array([r["start"] for r in full])[distance.argmin(axis=1)]-times
    votes=(abs(delta[:,None]-delta)<=.10).sum(axis=1)
    peak=delta[votes.argmax()]
    chosen=abs(delta-peak)<=.10
    if chosen.sum()<max(6,.30*len(q)) or not (times[chosen].min()<duration/3 and times[chosen].max()>duration*2/3):
        return None
    if np.any((abs(delta-peak)>.4)&(votes>=chosen.sum()/2)): return None
    offset=float(np.median(delta[chosen]))
    if offset<-.1 or offset+duration>length+.1: return None
    return dict(start=max(0.,offset),end=min(length,offset+duration),votes=int(chosen.sum()),total=len(q))


def references():
    hashes={"csv-features.bin":"621fcc7584811465ac37ecaa0e2e0e3427d6992859279a09672dd3235c397307",
            "csv-tail.bin":"a1f901ce88e76130bd1b0079d5641b8c5afcbd574eb6aa2da62c8a4b6e6ac47a",
            "csv-songfeatures.bin":"ac4472a58173d8bb27da424345ebdf45a62fb60f084123fca28bb8df1739de2b"}
    for name,digest in hashes.items():
        if fingerprint(Path(name))!=digest:
            raise ValueError("Archive range mismatch: "+name)
    with zipfile.ZipFile("csv-tail.bin") as z:
        ids=defaultdict(set)
        for row in z.read("name-EchonestID-Spot.txt").decode().splitlines():
            label,_,tid,_=row.split(",")
            ids[label.strip("-")].add(tid)
    clips={k:(s,d) for k,s,d in records("csv-features.bin",158562,"Section-Analysis")}
    tracks={k:(s,d) for k,s,d in records("csv-songfeatures.bin",3399174,"Song-Analysis")}
    refs={}
    for k,clip in clips.items():
        hits=[]
        for tid in sorted(ids[group(k)] & tracks.keys()):
            match=locate(clip,tracks[tid])
            if match: hits.append(dict(track=tid,**match))
        if len(hits)==1: refs[k]=hits[0]
    return clips,tracks,refs


if __name__=="__main__":
    clips,tracks,refs=references()
    print(len(clips),len(tracks),len(refs))
