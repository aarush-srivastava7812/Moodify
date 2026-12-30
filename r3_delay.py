"""Score detection delay at fixed human-marked instrumental handoffs."""
from pathlib import Path
import json
import math
from collections import Counter
from r3_part_rules import rules
from r3_logistic import predict
import sys
from r3_theme import BEETHOVEN, read, transitions
from r3_transfer import part


def follow(model):
    features = json.loads(Path("aggregate3/be1.json").read_text())
    path = Path("theme3")/(BEETHOVEN+"_annotations.csv")
    marks = read(path)
    ends = {float(a["qstamp"]):float(b["qstamp"]) for a,b in zip(marks,marks[1:])}
    results = [Counter(),Counter(),Counter()]
    for kind,left,right in transitions(path):
        if kind!="transfer":
            continue
        t = float(right["qstamp"])
        end = ends.get(t,t)
        for i,counts in enumerate(results):
            def melodic(name,beat):
                x = features[name].get(str(beat))
                if not x:
                    return False
                if i==2:
                    return bool(predict(model,[x])[0,0])
                return bool(rules(x)[i][0])
            first = math.ceil(t)
            if first>=end:
                counts["no_full_start"]+=1
                continue
            if melodic(part(right),first-1):
                counts["already_active"]+=1
                continue
            found = next((k for k in range(first,math.ceil(end)) if melodic(part(right),k)),None)
            if found is None:
                counts["miss"]+=1
            else:
                counts["under_one" if found-t<1 else "later"]+=1
                if melodic(part(left),first-1) and not melodic(part(left),found):
                    counts["exchange"]+=1
    for counts in results:
        print(dict(counts))


if __name__=="__main__":
    follow(json.loads(Path(sys.argv[1]).read_text()))
