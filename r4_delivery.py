"""Original speech contrasts. Keep manipulation keys out of listening filenames."""
from r4_singing import stretch, setup, torch, resample
from r4_check import decode
from r4_exchange import load
from impact_trial import save_new_report
import numpy as np
from pathlib import Path
import wave
import sys

RATE=22050


def f0(x):
    estimates=[]
    for i in range(0,len(x)-882,220):
        frame=x[i:i+882]*np.hanning(882)
        corr=np.correlate(frame,frame,"full")[881:]
        k=55+np.argmax(corr[55:275])
        if corr[0]>1e-5 and corr[k]>.45*corr[0]:
            estimates.append(RATE/k)
    return float(np.median(estimates)) if estimates else None


def rms(x):
    return float(np.sqrt(np.mean(x*x)))


def transform(x,kind):
    if kind in ("neutral","pause"):
        return x.copy()
    factor=1.35 if kind=="duration" else 1
    pitch=2**.25 if kind=="pitch" else 1
    pad=RATE//4
    y=stretch(np.pad(x,pad),RATE,1/factor,pitch)
    n=round(len(x)*factor)
    start=round(pad*factor)
    y=y[start:start+n].astype(float)
    if len(y)!=n or not rms(y)>0:
        raise ValueError("Incomplete edit")
    return y*rms(x)/rms(y)


def render(root):
    torch.set_num_threads(4)
    model=setup()
    q,_=load(Path("exchange4"),"question")
    x,marks=load(Path("exchange4"),"answer")
    root.mkdir()
    rows=[]
    names=iter(np.random.default_rng(423).permutation(10).tolist())
    for kind in ("neutral","pitch","duration","pause"):
        for index in ([1] if kind=="neutral" else [0,1,5]):
            a,b=[round(marks[j][1]*RATE) for j in (index,index+1)]
            before=x[a:b]
            after=transform(before,kind)
            pause=round(.18*RATE) if kind=="pause" else 0
            y=np.r_[x[:a],np.zeros(pause),after,x[b:]]
            signal=np.r_[q,np.zeros(8820),y]*.4
            if np.max(abs(signal))>=1 or abs(rms(after)-rms(before))>1e-6:
                raise ValueError("Level check")
            name=f"clip-{next(names)}.wav"
            with wave.open(str(root/name),"wb") as out:
                out.setparams((1,2,RATE,0,"NONE","NONE"))
                out.writeframes(np.round(signal*32767).astype("<i2").tobytes())
            words=decode(model,resample(signal.astype(np.float32),RATE,16000))
            p,q2=f0(before),f0(after)
            shift=round(float(12*np.log2(q2/p)),2) if p and q2 else None
            row=dict(name=name,kind=kind,target=marks[index][0],pitch_semitones=shift,
                     delta_ms=round(1000*(len(after)-len(before))/RATE),pause_ms=round(1000*pause/RATE),
                     negation="NOT" in words,exact=words=="DID YOU SEND THE BLUE LETTER I DID NOT SEND THE BLUE LETTER".split())
            print(row,flush=True)
            rows.append(row)
    save_new_report(root/"key.json",rows)


if __name__=="__main__":
    render(Path(sys.argv[1]))
