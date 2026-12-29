"""Run rankers with opaque file keys. Score after the prediction file closes."""
from r2_eval import Path, json, sys, rank, learned, read_track, view, fingerprint, save_new_report


def read(path):
    return json.loads(path.read_text())


def evaluate(root):
    manifest = read(root/"manifest.json")
    for name, digest in manifest["hashes"].items():
        if fingerprint(root/name) != digest:
            raise ValueError(name)
    labels = read(root/"labels.json")
    queries = sorted({r["query"] for r in labels})
    if len(queries) != 12 or len(labels) != 72:
        raise ValueError("Incomplete family set")
    files = queries + [r["target"] for r in labels]
    cpu = {name:read_track(root/name, None) for name in files}
    muq = {name:view(root, name) for name in files}
    dev = [r for r in read(Path("ev2.json")) if r["set"]=="dev36" and r["absent"]]
    cuts = {m:max(r["picks"][m][0]["score"] for r in dev) for m in ("CPU","L8")}
    predictions = []
    for db in (0,-6,-12):
        pool = sorted(r["target"] for r in labels if r["db"]==db)
        for query in queries:
            truth, = [r for r in labels if r["query"]==query and r["db"]==db and not r["reverse"]]
            for absent in (False,True):
                names = [n for n in pool if not absent or n!=truth["target"]]
                picks = {"CPU":rank(cpu[query], {n:cpu[n] for n in names}, True),
                         "L8":learned(muq[query], {n:muq[n] for n in names}, 1)[0]}
                predictions.append(dict(query=query,db=db,absent=absent,picks=picks))
    save_new_report(root/"predictions.json",dict(cuts=cuts,rows=predictions))


def score(root):
    report = read(root/"predictions.json")
    labels = read(root/"labels.json")
    if any(abs(r["db"]-r["measured"])>1e-6 for r in labels):
        raise ValueError("Incorrect level")
    for method,cut in report["cuts"].items():
        for db in (0,-6,-12):
            hits = good = wrong = false = 0
            for row in report["rows"]:
                if row["db"]!=db:
                    continue
                picks = row["picks"][method]
                accepted = picks[0]["score"]>cut
                if row["absent"]:
                    false += accepted
                    continue
                ref, = [r for r in labels if r["query"]==row["query"] and r["db"]==db and not r["reverse"]]
                exact = [p["id"]==ref["target"] and max(abs(p[k]-ref[k]) for k in ("start","end"))<=6400 for p in picks]
                hits += any(exact)
                good += accepted and exact[0]
                wrong += accepted and not exact[0]
            print(method,db,hits,good,wrong,false)


if __name__=="__main__":
    root = Path(sys.argv[1])
    if not (root/"predictions.json").exists():
        evaluate(root)
    score(root)
