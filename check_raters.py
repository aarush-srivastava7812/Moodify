"""Secondary analysis with all pairs of raters and both structural levels."""
from itertools import combinations
import sys
import json
from pathlib import Path
from check_sections import evaluate
from impact_trial import save_new_report


def pairs(path):
    labels=json.loads(path.read_text(encoding="utf8"))["annotations"]
    def intervals(layer):
        return [(r["time"],r["time"]+r["duration"],r["value"]) for r in layer
                if r["duration"]>=5 and str(r["value"]).lower() not in ("silence","n","z","x","end","sil","start","")]
    chosen=[]
    for level in ("upper","lower"):
        layers=[intervals(a["data"]) for a in labels if a["namespace"]=="segment_salami_"+level]
        for i,j in combinations(range(len(layers)),2):
            matches=[]
            for x,y,label in layers[i]:
                for a,b,key in layers[j]:
                    if max(abs(x-a),abs(y-b))<=.4:
                        matches.append((x,y,(level,i,j,label),(level,i,j,key)))
                        break
            for x,y,u,v in matches:
                if not any(max(abs(x-a),abs(y-b))<=.4 for a,b,_,_ in chosen):
                    group=[r for r in matches if r[2:]==(u,v) and not any(max(abs(r[0]-a),abs(r[1]-b))<=.4 for a,b,_,_ in chosen)]
                    if len(group)>=2:
                        chosen.extend(group)
    return dict(agreed=chosen)


if __name__=="__main__":
    data=evaluate(pairs)
    save_new_report(Path(sys.argv[1]),data)
    for name in data["used"]:
        rows=[r for r in data["rows"] if r["file"]==name]
        print(name,len(rows),sum(r["error"] is not None and r["error"]<=.400001 for r in rows))
