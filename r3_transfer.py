"""Audit both sides of a marked theme boundary against independent S3 roles."""
from r3_theme import Path, BEETHOVEN, transitions, read, NAMES
from collections import Counter


def part(row):
    family,*number = row["part"].split()
    return NAMES[family]+"".join(number)


def audit(offset=0):
    tracks = {p.stem:read(p) for p in Path("roles3/be1").glob("*.csv")}
    def carriers(t):
        return {key for key,rows in tracks.items()
                if any(float(r["onset"])<=t<float(r["offset"]) and "mel" in r["role"].split("+")
                       for r in rows)}
    events = list(transitions(Path("theme3")/(BEETHOVEN+"_annotations.csv")))
    times = read(Path("theme3")/(BEETHOVEN+"_alignment.csv"))
    for kind in ("transfer","change"):
        results = Counter()
        examples = []
        for label,left,right in events:
            if label!=kind:
                continue
            t = float(right["qstamp"])
            before = carriers(t+offset-.001)
            after = carriers(t+offset)
            a,b = part(left),part(right)
            results["total"]+=1
            if a in before and b in after:
                results["both"]+=1
                if b not in before and a not in after:
                    results["exchange"]+=1
                    links = [r for r in times if float(r["qstamp"])==t]
                    if len(links)==1:
                        results["linked"]+=1
                        examples.append((a,b,t,links[0]))
            if before=={a} and after=={b}:
                results["unique"]+=1
        print(offset,kind,dict(results),examples[:1] if offset==0 else [])


if __name__=="__main__":
    for offset in (0,-1,1):
        audit(offset)
