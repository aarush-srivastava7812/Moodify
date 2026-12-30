"""Reduce pinned S3 event annotations to aggregate part features in memory."""
from r3_register import fetch, REV, Path, json, ThreadPoolExecutor
from collections import defaultdict
import math
import statistics
from impact_trial import save_new_report


def reduce_part(entry):
    instrument, rows = fetch(entry)
    bins = defaultdict(list)
    for row in rows:
        a,b = float(row["onset"]),float(row["offset"])
        for i in range(math.floor(a),math.ceil(b)):
            bins[i].append((a,b,float(row["midi_number"])))
    data = {}
    for i,events in bins.items():
        attacks = {round(a,3) for a,b,p in events if i<=a<i+1}
        data[i] = [max(p for a,b,p in events),len(attacks),int(i in attacks),
                   statistics.median(b-a for a,b,p in events)]
    return instrument,data


def movement(entries):
    with ThreadPoolExecutor(5) as pool:
        parts = dict(pool.map(reduce_part,entries))
    for name,beats in parts.items():
        for t,row in beats.items():
            active = [track[t] for track in parts.values() if t in track]
            history = [beats[k] for k in range(t-4,t+1) if k in beats]
            rank = sum(other[0]<=row[0] for other in active)/len(active)
            row.extend([rank,sum(other[2] for other in active)/len(active),
                        sum(h[1] for h in history),len({h[0] for h in history})])
    for beats in parts.values():
        for row in beats.values():
            del row[0]
    return parts


if __name__=="__main__":
    index = json.loads(Path("s3tree.json").read_text())
    if index["sha"]!=REV or index["truncated"]:
        raise ValueError("Unexpected S3 index")
    for work in ("mo","be","dv","tc"):
        for i in range(1,5):
            code = work+str(i)
            path = Path("aggregate3")/(code+".json")
            path.parent.mkdir(exist_ok=True)
            if path.exists():
                continue
            entries = [e for e in index["tree"] if e["path"].startswith(
                f"symbolic_symphony_set/{code}/annotations/note/") and e["path"].endswith(".csv")]
            parts = movement(entries)
            save_new_report(path,parts)
            print(code,len(parts),flush=True)
