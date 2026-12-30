"""Measure role persistence against published S3 beat annotations."""
import csv
import math
from collections import defaultdict
from pathlib import Path
from statistics import mean

ROLES = ("mel","rhythm","harm")


def timeline(path):
    beats = defaultdict(set)
    with path.open(encoding="utf-8-sig") as handle:
        for row in csv.DictReader(handle):
            a,b = float(row["onset"]),float(row["offset"])
            roles = set(row["role"].replace(" ","").split("+"))
            if roles in ({"rhythn"},{"melody"}):
                continue  # Five undocumented Dvorak entries are unknown.
            if not roles.issubset(ROLES) or b<=a:
                raise ValueError((path,row))
            for beat in range(math.ceil(a-.5),math.ceil(b-.5)):
                beats[beat].update(roles)
    return beats


def metrics(rows,index):
    scores = []
    for role in ROLES:
        tp = sum(role in r[0] and role in r[index] for r in rows)
        actual = sum(role in r[0] for r in rows)
        predicted = sum(role in r[index] for r in rows)
        scores.append((tp/max(1,predicted),tp/max(1,actual),2*tp/max(1,actual+predicted)))
    changed = [r for r in rows if r[0]!=r[1]]
    return dict(prf=scores,macro=mean(s[2] for s in scores),changes=len(changed),
                recovered=sum(r[index]==r[0] for r in changed))


def audit(root):
    paths = sorted(root.glob("*/*.csv"))
    if len(paths)!=364:
        raise ValueError("Expected 364 verified role tables")
    for work in ("mo","be","dv","tc"):
        rows = []
        total = multiple = 0
        for path in paths:
            if not path.parent.name.startswith(work):
                continue
            beats = timeline(path)
            total += len(beats)
            multiple += sum(len(v)>1 for v in beats.values())
            for t,truth in beats.items():
                history = [beats.get(t-i) for i in (1,2,3)]
                if all(history):
                    majority = {role for role in ROLES if sum(role in h for h in history)>=2}
                    rows.append((truth,history[0],majority))
        yield work,total,multiple,rows


if __name__=="__main__":
    import json
    for work,total,multiple,rows in audit(Path("roles3")):
        print(work,total,multiple,len(rows),json.dumps([metrics(rows,i) for i in (1,2)]))
