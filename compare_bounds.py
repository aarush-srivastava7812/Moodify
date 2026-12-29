from check_winter import annotations, track
from context_bounds import contextual
from impact_trial import save_new_report
from pathlib import Path
import json,sys

def evaluate(path):
    files = dict(annotations())
    rows = json.loads(path.read_text())
    for row in rows:
        if row.get("decision")!="review":
            continue
        def recording(name,solo):
            n,singer = name.split("-")[-1].split("_")
            return track(files,int(n),singer,solo)
        source = recording(row["source"],row["mode"]=="voice")
        target = recording(row["target"],False)
        row["contextual"] = contextual(source,target,row["at"],row,row["shift"])
    return rows

if __name__=="__main__":
    save_new_report(Path(sys.argv[2]),evaluate(Path(sys.argv[1])))
