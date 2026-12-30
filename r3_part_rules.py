"""Fixed multi-label part rules evaluated against the S3 role intervals."""
from r3_roles import timeline, Path, ROLES
import json
import numpy as np


def rules(features):
    attacks,beat,duration,rank,sync,recent,motion = features
    return [(rank==1, bool(beat), duration>=1),
            (rank>=.75 and motion>=2,
             bool(attacks and recent>=3 and (sync>=.4 or attacks>=2)),
             duration>=2 or (duration>=1 and sync>=.5 and recent<=4))]


def samples(work):
    movement = None
    for path in sorted(Path("roles3").glob(work+"*/*.csv")):
        if movement!=path.parent.name:
            movement = path.parent.name
            table = json.loads((Path("aggregate3")/(movement+".json")).read_text())
        beats = table[path.stem]
        previous = None
        truth = timeline(path)
        for t in sorted(truth):
            label = [role in truth[t] for role in ROLES]
            changed = t-1 in truth and label!=previous
            x = beats.get(str(t))
            predictions = rules(x) if x else [[False]*3]*2
            yield label,predictions,changed,x
            previous = label


def score(y,p,changed):
    tp = (y&p).sum(axis=0)
    precision = tp/np.maximum(p.sum(axis=0),1)
    recall = tp/np.maximum(y.sum(axis=0),1)
    f1 = 2*tp/np.maximum(y.sum(axis=0)+p.sum(axis=0),1)
    exact = (y==p).all(axis=1)
    multi = y.sum(axis=1)>1
    return dict(prf=np.column_stack((precision,recall,f1)).round(4).tolist(),
                macro=round(float(f1.mean()),4),multi=[int(exact[multi].sum()),int(multi.sum())],
                changes=[int(exact[changed].sum()),int(changed.sum())])


if __name__=="__main__":
    for work in ("mo","be","dv","tc"):
        truth,preds,changes,features = zip(*samples(work))
        print(work,len(truth),features.count(None))
        for p in np.array(preds).transpose(1,0,2):
            print(score(np.array(truth),p,np.array(changes)))
