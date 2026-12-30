"""Evaluate catalog annotations without exporting musical material."""
from collections import Counter, defaultdict
from pathlib import Path
import csv
import re
import sys
from r3_register import features
from impact_trial import save_new_report

BEETHOVEN = "Beethoven_Op.125_1"
NAMES = dict(Bsn="bassoon",Cl="clarinet",Fl="flute",Hn="horn",Ob="oboe",
             Tpt="trumpet",Vla="viola",Vln="violin")


def read(path):
    with path.open(encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def transitions(path):
    rows = read(path)
    counts = Counter(float(r["qstamp"]) for r in rows)
    for left,right in zip(rows,rows[1:]):
        times = [float(r["qstamp"]) for r in (left,right)]
        if times[1]<=times[0] or any(counts[t]!=1 for t in times):
            continue
        if any(not r["instrument"] or not re.fullmatch("[a-wyz]",r["label"]) for r in (left,right)):
            continue
        if left["instrument"]==right["instrument"]:
            if left["part"]!=right["part"]:
                continue
            kind = "stay"
        else:
            kind = "transfer" if left["label"]==right["label"] else "change"
        yield kind,left,right


def corpus():
    counts = Counter()
    movements = Counter()
    for path in sorted(Path("theme3").glob("*_annotations.csv")):
        name = path.name.removesuffix("_annotations.csv")
        aligned = path.with_name(name+"_alignment.csv")
        stamps = defaultdict(list)
        if aligned.exists():
            for row in read(aligned):
                stamps[float(row["qstamp"])].append(row)
        for kind,left,right in transitions(path):
            counts[kind]+=1
            if kind!="transfer":
                continue
            movements[name]+=1
            links = stamps[float(right["qstamp"])]
            if len(links)==1:
                times = [float(v) for k,v in links[0].items() if k.endswith("_tstamp") and v]
                if any(t>=0 for t in times):
                    counts["timed"]+=1
    return dict(counts=counts,movements=movements)


def choose(stats):
    if not stats:
        return set(),set()
    def winners(values):
        return {k for k,v in values.items() if v==max(values.values())}
    high = {k:v[0] for k,v in stats.items()}
    motion = {k:p+min(12,delta)+min(4,activity) for k,(p,delta,activity) in stats.items()}
    return winners(high),winners(motion)


def compare():
    roles = {p.stem:read(p) for p in Path("roles3/be1").glob("*.csv")}
    notes = features()
    if set(roles)!=set(notes) or len(notes)!=20:
        raise ValueError("Different parts")
    result = []
    for kind,left,right in transitions(Path("theme3")/(BEETHOVEN+"_annotations.csv")):
        t = float(right["qstamp"])
        part = right["part"].split()
        answer = NAMES[part[0]]+"".join(part[1:])
        if answer not in notes:
            raise ValueError(answer)
        active,mel,new = set(),set(),set()
        stats = {}
        for instrument,rows in roles.items():
            current = [r for r in rows if float(r["onset"])<=t<float(r["offset"])]
            if current:
                active.add(instrument)
            if any("mel" in r["role"].split("+") for r in current):
                mel.add(instrument)
                if not any(float(r["onset"])<=t-1<float(r["offset"]) and "mel" in r["role"].split("+") for r in rows):
                    new.add(instrument)
            recent = [r for r in notes[instrument] if t-1<=float(r["onset"])<=t]
            sounding = [float(r["midi_number"]) for r in notes[instrument] if float(r["onset"])<=t<float(r["offset"])]
            if sounding:
                peak = max(sounding)
                before = [r for r in recent if float(r["onset"])<t]
                delta = abs(peak-float(before[-1]["midi_number"])) if before else 0
                stats[instrument] = (peak,delta,len(recent))
        high,motion = choose(stats)
        candidates = dict(active=active,melody=mel,new=new,highest=high,motion=motion)
        result.append(dict(kind=kind,time=t,source=left["part"],target=answer,
                           candidates={k:sorted(v) for k,v in candidates.items()}))
    return result


def report(data):
    print(data["counts"],len(data["movements"]))
    for kind in ("transfer","change","stay"):
        rows = [r for r in data["rows"] if r["kind"]==kind]
        print(kind,len(rows))
        for key in ("active","melody","new","highest","motion"):
            sets = [r["candidates"][key] for r in rows]
            print(key,sum(r["target"] in s for r,s in zip(rows,sets)),
                  sum([r["target"]]==s for r,s in zip(rows,sets)),sum(map(len,sets)))


if __name__=="__main__":
    import json
    path = Path(sys.argv[1])
    if not path.exists():
        data = corpus()
        data["rows"] = compare()
        save_new_report(path,data)
    report(json.loads(path.read_text()))
