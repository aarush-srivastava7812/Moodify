"""New Britain (Southern Harmony, 1835) pitch contour diagnostic only."""
from pathlib import Path
import sys
import numpy as np
from context_returns import paths, profile
from search_pool import read_track
from impact_trial import save_new_report


def template():
    # Approximate beat-level pitch classes, ignoring ornaments and accompaniment.
    line = np.array([[7,0,0,4,0,0,4,2,2,0,9,9],
                     [7,0,0,4,0,0,4,2,2,2,2,2],
                     [4,7,7,4,7,7,4,0,0,7,9,9],
                     [7,0,0,4,0,0,4,2,2,0,0,0]])
    return line


def scan(track):
    line = template()
    rng = np.random.default_rng(1803)
    orders = np.vstack([np.arange(16),*[rng.permutation(16) for _ in range(39)]])
    melodies = line.reshape(16,3)[orders].reshape(40,48)
    pooled = profile(track)
    if len(pooled)<50: raise ValueError("Need 20 seconds")
    query = np.repeat(melodies,2,axis=1)
    elastic = np.stack([paths(pooled[:,(query+k)%12].transpose(1,2,0)[:,None]) for k in range(12)])
    key = int(elastic[:,0].argmax())
    mapping = paths(pooled[:,(query[0]+key)%12].T,trace=True)
    peaks = elastic.max(axis=0)
    dynamic = dict(rank=1+int(sum(peaks[1:]>=peaks[0])),rotation=key,
                   start=mapping[0]*.4,end=(mapping[-1]+1)*.4)
    signal = track["tone"]
    signal = signal-signal.mean(axis=0)
    total = np.vstack([np.zeros(12),signal.cumsum(axis=0)])
    scores = np.full(40,-np.inf)
    best = None
    for length in range(100,361,5):
        if length>len(signal):
            break
        bounds = np.rint(np.linspace(0,length,49)).astype(int)
        # Parallel accumulation over all starts and key rotations.
        n = len(signal)-length+1
        for k in range(40):
            acc = np.zeros((n,12))
            for pitch,a,b in zip(melodies[k],bounds,bounds[1:]):
                acc += np.roll(total[b:b+n]-total[a:a+n],-int(pitch),axis=1)
            value = acc.max()/length
            if value>scores[k]:
                scores[k]=value
                if k==0:
                    start,key = np.unravel_index(acc.argmax(),acc.shape)
                    best = dict(start=int(start)*.2,length=length*.2,rotation=int(key))
    return dict(name=track["name"],dynamic=dynamic,best=best,score=float(scores[0]),
                null_max=float(max(scores[1:])),rank=1+int(sum(scores[1:]>=scores[0])))


if __name__=="__main__":
    test = np.repeat(np.eye(12)[(template().ravel()+3)%12],4,axis=0)
    control = scan(dict(name="planted",tone=test,hop=.2))
    assert control["rank"] == control["dynamic"]["rank"] == 1
    assert control["dynamic"]["rotation"] == 3
    save_new_report(Path(sys.argv[1]),[scan(read_track(Path(f),Path("features"))) for f in sys.argv[2:]])
