"""Frozen threshold comparison. Scores are similarities, not probabilities."""
from r2_eval import Path, sys, json, view, rank, learned, read_track, fingerprint, save_new_report
from r2_confidence_cache import SOURCES, OTHERS


def read(path):
    return Path(path).read_text(encoding="utf-8")


def value(picks, rule):
    if rule=="absolute":
        return picks[0]["score"]
    if len(picks)<2:
        return float("-inf")
    return picks[0]["score"]-picks[1]["score"]


def predict(root):
    index = json.loads(read(root/"index.json"))
    for folder, key in ((Path("."),"sources"),(root,"files")):
        for name, digest in index[key].items():
            if fingerprint(folder/name)!=digest:
                raise ValueError(name)
    from unittest.mock import patch
    from impact_trial import DEMUXERS
    with patch.dict(DEMUXERS, {".oga":"ogg"}):
        cpu = {n:read_track(Path(n), None) for n in SOURCES+OTHERS}
    muq = {n:view(root,n) for n in cpu}
    rows = []
    for source in SOURCES:
        for start in index["starts"][source]:
            q = {k:cpu[source][k][start:start+25] for k in ("tone","active","attacks")}
            embedding = view(root,source+str(start))
            for target in (*SOURCES,None):
                if target==source:
                    continue
                names = sorted((*OTHERS,target)) if target else OTHERS
                picks = dict(CPU=rank(q,{n:cpu[n] for n in names},True),
                             L8=learned(embedding,{n:muq[n] for n in names},1)[0])
                rows.append(dict(source=source,start=start,target=target,absent=target is None,picks=picks))
    save_new_report(root/"ranks.json",rows)


def report(root):
    dev = [r for r in json.loads(read("ev2.json")) if r["set"]=="dev36" and r["absent"]]
    real = json.loads(read(root/"ranks.json"))
    prior = json.loads(read("real2.json"))
    for row in prior:
        row["target"] = row["mate"]
    controls = json.loads(read("blindr2/predictions.json"))
    labels = json.loads(read("blindr2/labels.json"))
    for row in controls["rows"]:
        ref, = [r for r in labels if r["db"]==row["db"] and r["query"]==row["query"] and not r["reverse"]]
        row.update(target=ref["target"],bounds=ref)
    for method in ("CPU","L8"):
        for rule in ("absolute","margin"):
            cut = max(value(r["picks"][method],rule) for r in dev)
            if rule=="absolute" and cut!=controls["cuts"][method]:
                raise ValueError("Changed development cutoff")
            print(method,rule,cut)
            for name,rows in (("controls",controls["rows"]),("real",real),("prior",prior)):
                good = wrong = absent = top = 0
                for row in rows:
                    picks = row["picks"][method]
                    accepted = value(picks,rule)>cut
                    if row["absent"]:
                        absent += accepted
                        continue
                    best = picks[0]
                    hit = best["id"]==row["target"]
                    if "bounds" in row:
                        hit = hit and max(abs(best[k]-row["bounds"][k]) for k in ("start","end"))<=6400
                    top += hit
                    good += accepted and hit
                    wrong += accepted and not hit
                print(name,top,good,wrong,absent)


if __name__=="__main__":
    root = Path(sys.argv[1])
    if not (root/"ranks.json").exists():
        predict(root)
    report(root)
