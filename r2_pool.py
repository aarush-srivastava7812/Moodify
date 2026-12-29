"""Compare fixed dev36 margins across nested real-recording search pools."""
from unittest.mock import patch
from impact_trial import DEMUXERS
from r2_eval import Path, sys, json, view, rank, learned, read_track, fingerprint, save_new_report, REAL, take
from r2_confidence import value, SOURCES, OTHERS


def load(path):
    return json.loads(Path(path).read_text())


def evaluate():
    old = Path("r2cache")
    new = Path("confidence1")
    index = load(new/"index.json")
    hashes = load(old/"output-hashes.json")
    files = sorted(set(REAL) | set(SOURCES) | set(OTHERS))
    def embedding(key, folder):
        filename = key+".npy"
        expected = hashes if folder==old else index["files"]
        if fingerprint(folder/filename)!=expected[filename]:
            raise ValueError(filename)
        return view(folder,key)
    inputs = load(old/"manifest.json")["inputs"]
    for name in files:
        if fingerprint(Path(name))!=(inputs[name] if name in REAL else index["sources"][name]):
            raise ValueError(name)
    with patch.dict(DEMUXERS, {".oga":"ogg"}):
        tracks = {n:read_track(Path(n), None) for n in files}
    features = {n:embedding(n,old if n in REAL else new) for n in files}
    queries = [(r["name"],r["at"]*5,str(r["at"]),[r["mate"]],old)
               for r in load("real2.json") if not r["absent"]]
    queries.extend((n,t,str(t),sorted(set(SOURCES)-{n}),new)
                   for n in SOURCES for t in index["starts"][n])
    rows = []
    for source,start,suffix,mates,folder in queries:
        cpu = {k:tracks[source][k][start:start+25] for k in ("tone","active","attacks")}
        muq = embedding(source+suffix,folder)
        scores = {}
        for name in files:
            if name==source:
                continue
            scores[name] = dict(CPU=rank(cpu,{name:tracks[name]},True),
                                L8=learned(muq,{name:features[name]},1)[0])
        original = OTHERS if folder==new else sorted(set(REAL)-{source}-set(mates))
        negatives = sorted(set(scores)-set(mates))
        pools = [("single",[n]) for n in negatives]
        pools.extend([("original absent",list(original)),("expanded absent",negatives),
                      ("original present",list(original)+mates),("expanded present",negatives+mates)])
        for label,names in pools:
            picks = {}
            for method in ("CPU","L8"):
                candidates = [h for n in names for h in scores[n][method]]
                picks[method] = take(sorted(candidates,key=lambda h:-h["score"]))
            rows.append(dict(source=source,start=start,mates=mates,label=label,names=names,picks=picks))
    return rows


def report(rows):
    dev = [r for r in load("ev2.json") if r["set"]=="dev36" and r["absent"]]
    for method in ("CPU","L8"):
        cut = max(value(r["picks"][method],"margin") for r in dev)
        for label in sorted({r["label"] for r in rows}):
            group = [r for r in rows if r["label"]==label]
            good = wrong = 0
            for row in group:
                picks = row["picks"][method]
                if row["source"] in row["names"] or any(p["id"] not in row["names"] for p in picks):
                    raise ValueError("Invalid pool")
                if value(picks,"margin")>cut:
                    if picks[0]["id"] in row["mates"]:
                        good += 1
                    else:
                        wrong += 1
            print(method,label,len(group),good,wrong)


if __name__=="__main__":
    output = Path(sys.argv[1])
    if not output.exists():
        save_new_report(output,evaluate())
    report(load(output))
