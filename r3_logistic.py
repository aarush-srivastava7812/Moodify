"""Owner-approved Mozart-only role classifiers. Keep fitted weights local."""
from pathlib import Path
import sys
import json
import numpy as np
from r3_part_rules import samples, score, ROLES
from impact_trial import save_new_report


def logistic(x):
    return 1/(1+np.exp(-np.clip(x,-50,50)))


def fit():
    rows = [(x,y) for y,_,_,x in samples("mo") if x is not None]
    x,y = map(lambda v:np.array(v,dtype=float),zip(*rows))
    center = x.mean(axis=0)
    scale = x.std(axis=0)
    if np.any(scale==0):
        raise ValueError("Constant feature")
    design = np.column_stack([np.ones(len(x)),(x-center)/scale])
    penalty = np.diag([0]+[.01]*x.shape[1])
    weights = []
    for target in y.T:
        w = np.zeros(design.shape[1])
        for _ in range(30):
            prob = logistic(design@w)
            grad = design.T@(prob-target)/len(x)+penalty@w
            hessian = (design.T*(prob*(1-prob)))@design/len(x)+penalty
            w -= np.linalg.solve(hessian,grad)
        if not np.isfinite(w).all() or np.max(abs(grad))>1e-7:
            raise ValueError("Fit failed to converge")
        weights.append(w.tolist())
    return dict(work="mo",roles=list(ROLES),count=len(rows),center=center.tolist(),
                scale=scale.tolist(),weights=weights)


def predict(model,features):
    x = np.array([row if row is not None else model["center"] for row in features])
    z = (x-model["center"])/model["scale"]
    decision = logistic(np.column_stack([np.ones(len(x)),z])@np.array(model["weights"]).T)>=.5
    decision[[row is None for row in features]] = False
    return decision


if __name__=="__main__":
    path = Path(sys.argv[2])
    if sys.argv[1]=="fit":
        if path.exists():
            raise FileExistsError(path)
        save_new_report(path,fit())
    elif sys.argv[1]=="evaluate":
        model = json.loads(path.read_text())
        if model["work"]!="mo" or model["roles"]!=list(ROLES):
            raise ValueError("Wrong model")
        print("Training rows",model["count"])
        for work in ("be","dv","tc"):
            y,_,changes,x = zip(*samples(work))
            print(work,score(np.array(y),predict(model,x),np.array(changes)))
    else:
        raise ValueError("Select fit or evaluate")
