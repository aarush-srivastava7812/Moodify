"""Catalog-assisted work selection. The query label is withheld from decide()."""
from collections import defaultdict
from r2_pool import load, Path, sys, view, rank, learned, read_track, fingerprint, save_new_report, value
from r2_confidence_cache import OTHERS, SOURCES

GROUPS = [SOURCES, ("usa-band.ogg","usa-solo.ogg"), ("syne-army.ogg","syne-navy.ogg"),
          ("strings.wav","vocal.ogg"), tuple(f"anchor{i}.ogg" for i in range(4))]
CATALOG = {track:group[0] for group in GROUPS for track in group}


def decide(picks, background, cutoff):
    winner = picks[0]
    work = CATALOG.get(winner["id"], winner["id"])
    rivals = [h["score"] for h in picks[1:]+background if CATALOG.get(h["id"],h["id"])!=work]
    return bool(rivals and winner["score"]-max(rivals)>cutoff)


def fresh(root):
    index = load(root/"index.json")
    sources = sorted(index["starts"])
    old = Path("confidence1")
    tracks = {}
    vectors = {}
    for folder,meta,names in [(root,index,sources),(old,load(old/"index.json"),OTHERS)]:
        for name in names:
            if fingerprint(Path(name))!=meta["sources"][name]:
                raise ValueError(name)
            tracks[name] = read_track(Path(name),None)
            vectors[name] = view(folder,name)
        for filename,digest in meta["files"].items():
            if fingerprint(folder/filename)!=digest:
                raise ValueError(filename)
    rows = []
    for source in sources:
        for start in index["starts"][source]:
            q = {k:tracks[source][k][start:start+25] for k in ("tone","active","attacks")}
            emb = view(root,source+str(start))
            mates = sorted(set(sources)-{source})
            for names in [[n] for n in OTHERS]+[mates+list(OTHERS)]:
                picks = dict(CPU=rank(q,{n:tracks[n] for n in names},True),
                             L8=learned(emb,{n:vectors[n] for n in names},1)[0])
                rows.append(dict(source=source,start=start,mates=mates,names=names,
                                 label="single" if len(names)==1 else "expanded present",picks=picks))
    return rows


def report(rows):
    dev = [r for r in load("ev2.json") if r["set"]=="dev36" and r["absent"]]
    groups = defaultdict(list)
    for row in rows:
        if row["label"] in ("single","expanded present"):
            groups[row["source"],row["start"]].append(row)
    for method in ("CPU","L8"):
        cutoff = max(value(r["picks"][method],"margin") for r in dev)
        counts = defaultdict(lambda:[0,0,0,0,0])
        for group in groups.values():
            singles = [r["picks"][method][0] for r in group if r["label"]=="single"]
            for row in group:
                picks = row["picks"][method]
                background = [h for h in singles if h["id"] in OTHERS or row["label"]=="expanded present"]
                old = value(picks,"margin")>cutoff
                new = decide(picks,background,cutoff)
                correct = picks[0]["id"] in row["mates"]
                result = counts[row["label"]]
                result[0] += 1
                result[1 if correct else 2] += old
                result[3 if correct else 4] += new
        print(method,dict(counts))


if __name__=="__main__":
    root = Path(sys.argv[1])
    output = root/"ranks.json"
    if not output.exists():
        save_new_report(output,fresh(root))
    report(load("poolr2.json"))
    report(load(output))
