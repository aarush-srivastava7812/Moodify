"""Describe owner pairs without predicting a listener's feelings."""
import json,sys,wave
from pathlib import Path
import numpy as np
from make_r1_listen import PAIRS,RATE
from impact_trial import save_new_report
from return_audit import normalize

REPORTS=[
 ("Similar energy and victory, imperfect fit","Parade versus song",None),
 (None,"Almost identical with small changes","Possible continuation or replacement"),
 (None,None,"Beginning versus ending"),
 (None,"Heard a difference but could not name it",None),
 (None,"Second sounded louder and different",None)]


def describe(x):
    n=RATE//5
    frames=x.reshape(-1,n)
    power=np.abs(np.fft.rfft(frames*np.hanning(n)))**2
    freq=np.fft.rfftfreq(n,1/RATE)
    keep=(freq>=165)&(freq<=1800)
    pitch=np.rint(12*np.log2(freq[keep]/440)).astype(int)%12
    tone=normalize(np.sqrt(power[:,keep]@np.eye(12)[pitch]))
    tone=normalize(tone-tone.mean(axis=0))
    tone=np.stack([np.interp(np.linspace(0,len(tone)-1,32),np.arange(len(tone)),col) for col in tone.T],axis=1)
    edges=np.geomspace(50,11000,25)
    texture=np.sqrt(np.histogram(freq,bins=edges,weights=power.mean(axis=0))[0])
    level=10*np.log10(np.maximum((frames**2).mean(axis=1),1e-12))
    k=max(1,len(level)//3)
    return normalize(tone),normalize(texture[None])[0],float(10*np.log10(max(np.mean(x*x),1e-12))),float(level[-k:].mean()-level[:k].mean())


def report():
    for i,(a,b) in enumerate(PAIRS,1):
        with wave.open(f"R1-listen/{i}.wav","rb") as f:
            assert f.getframerate()==RATE and f.getnchannels()==1
            x=np.frombuffer(f.readframes(f.getnframes()),"<i2").astype(float)/32768
        n=round((a[2]-a[1])*RATE)
        assert not x[n:n+RATE].any() and len(x)==n+RATE+round((b[2]-b[1])*RATE)
        p,t,l,g=describe(x[:n])
        q,u,m,h=describe(x[n+RATE:])
        scores=[float((np.roll(p,j,axis=1)*q).sum()/32) for j in range(12)]
        emotion,perceived,phrase=REPORTS[i-1]
        yield dict(pair=i,musical=dict(fixed=scores[0],best=max(scores)),
                   perceptual=dict(spectral_cosine=float(t@u),rms_change_db=m-l,reported=perceived),
                   emotional=dict(reported=emotion),progression=dict(level_change_db=[g,h],reported=phrase))


if __name__=="__main__":
    rows=list(report())
    save_new_report(Path(sys.argv[1]),rows)
    for r in rows: print(r["pair"],round(r["musical"]["best"],2),round(r["perceptual"]["spectral_cosine"],2),np.round(r["progression"]["level_change_db"],1))
