"""Score source balance and approximate musical return location separately."""
from pathlib import Path
import json
import sys
import numpy as np


def best(q,y):
    result = (-1,None)
    for ratio in (.8,1,1.25,1.5,1.8):
        n = round(len(q)*ratio)
        ref = q[np.rint(np.linspace(0,len(q)-1,n)).astype(int)]
        windows = np.lib.stride_tricks.sliding_window_view(y,n,axis=0)
        for shift in range(12):
            values = np.einsum("ijk,kj->i",windows,np.roll(ref,shift,axis=1))/n
            pos = int(values.argmax())
            if values[pos]>result[0]:
                result = (float(values[pos]),(pos+n/2)/5)
    return result


def returns(features,route):
    data = {k:np.array(v[route]) for k,v in features.items()}
    wins = hits = both = 0
    for i in range(3):
        for mark in (1,7,13,19):
            q = data[f"{i}exposed"][mark*5:mark*5+25]
            other = best(q,data["3other"])[0]
            for j in range(3):
                if i==j or (i,j)==(0,1):
                    continue
                score,mid = best(q,data[f"{j}quiet"])
                won = score>max(other,best(q,data[f"{j}bridge"])[0])
                hit = abs(mid-mark-2.5)<=2
                wins += won
                hits += hit
                both += won and hit
    return wins,hits,both


def balance(rows,baseline=False):
    truth = np.array([r["truth"] for r in rows])
    pred = np.zeros_like(truth) if baseline else np.array([r["pred"] for r in rows])
    f1 = [2*((pred==i)&(truth==i)).sum()/((pred==i).sum()+(truth==i).sum()) for i in (0,1)]
    changes = [np.flatnonzero(x[1:]!=x[:-1])+1 for x in pred]
    timely = sum(bool(len(c) and abs(c[0]-12)<=1 and x[0]==r["first"])
                 for c,x,r in zip(changes,pred,rows))
    return round(float(np.mean(f1)),4),timely,int((pred==truth).sum())


def transition_counts(rows):
    """Pair changes in the same direction, one-to-one, within one 250 ms frame."""
    def events(x):
        return [(i,x[i]) for i in range(1,len(x)) if x[i]!=x[i-1]]
    actual = proposed = matched = programmed = 0
    for row in rows:
        reference = events(row["truth"])
        estimates = events(row["pred"])
        actual += len(reference)
        proposed += len(estimates)
        if reference and row["truth"][0]==row["first"] and abs(reference[0][0]-12)<=1:
            programmed += 1
        for t,direction in estimates:
            match = next((e for e in reference if e[1]==direction and abs(e[0]-t)<=1),None)
            if match:
                reference.remove(match)
                matched += 1
    return matched,proposed,actual,programmed


def report(prefix):
    meta = json.loads(Path(__file__).with_name("r2-sources.json").read_text())["sources"]
    prior = None
    for name in ("base","plus"):
        data = json.loads(Path(prefix+name+".json").read_text())
        shares = data["shares"]
        assert len(shares)==28 and len(data["switches"])==12
        for credited in (True,False):
            values = [shares[k] for k,v in meta.items() if any("Vocal" in c for c in v["contributors"])==credited]
            print(name,credited,len(values),round(float(np.median(values)),4),sum(x>.5 for x in values))
        print("instrumental above half",[k for k,v in shares.items() if k not in meta and v>.5])
        print("matched proposed actual on-program",transition_counts(data["switches"]))
        print("balance",balance(data["switches"]),"constant",balance(data["switches"],True))
        print("wins local both",returns(data["features"],"mix"),returns(data["features"],"other"))
        current = [r["truth"] for r in data["switches"]]
        if prior is not None:
            assert prior==current
        prior = current


if __name__=="__main__":
    report(sys.argv[1])
