"""Original exchange and fixed contrast variants. Local PCM and review metadata."""
from pathlib import Path
import json
import wave
import numpy as np


def load(root,name):
    with wave.open(str(root/(name+".wav"))) as src:
        if src.getparams()[:3]!=(1,2,22050):
            raise ValueError(src.getparams())
        x=np.frombuffer(src.readframes(src.getnframes()),"<i2").astype(float)/32768
    marks=[line.split("\t") for line in (root/(name+".tsv")).read_text().splitlines()]
    return x,[(w,float(t)) for w,t in marks]


def pitch(x):
    values=[]
    for i in range(0,len(x)-882,220):
        frame=x[i:i+882]*np.hanning(882)
        c=np.correlate(frame,frame,"full")[881:]
        lag=55+np.argmax(c[55:275])
        if c[0]>1e-5 and c[lag]>.45*c[0]:
            values.append(22050/lag)
    return float(np.median(values[-3:])-np.median(values[:3])) if len(values)>=5 else None


def render(root):
    question,q=load(root,"question")
    answer,a=load(root,"answer")
    if [w for w,t in a]!="I did not send the blue letter".split():
        raise ValueError(a)
    prefix=np.r_[question,np.zeros(8820)]
    table=[]
    for name,target in (("A",5),("B",0),("neutral",None)):
        y=answer.copy()
        if target is not None:
            left,right=[round(a[i][1]*22050) for i in (target,target+1)]
            gain=np.ones(right-left)
            gain[:220]=np.linspace(0,1,220)
            gain[-220:]=gain[:220][::-1]
            y[left:right]*=1+gain
        x=np.r_[prefix,y]*.4
        if max(abs(x))>=1:
            raise ValueError("Clipping")
        with wave.open(str(root/(name+".wav")),"wb") as out:
            out.setparams((1,2,22050,0,"NONE","NONE"))
            out.writeframes(np.round(x*32767).astype("<i2").tobytes())
        for who,marks,offset in (("A",q,0),("B",a,len(prefix))):
            for i,(word,t) in enumerate(marks):
                start=t+offset/22050
                next_start=marks[i+1][1]+offset/22050 if i+1<len(marks) else None
                row=dict(variant=name,speaker=who,repeat=1,word=word,start=start,
                         end=None,next_start=next_start,provenance="Zira word event")
                if next_start:
                    segment=x[round(start*22050):round(next_start*22050)]
                    row.update(db=float(10*np.log10(np.mean(segment**2)+1e-12)),
                               pitch_change_hz=pitch(segment),interval=next_start-start,
                               attack_db=float(10*np.log10(np.mean(segment[:1102]**2)+1e-12)))
                table.append(row)
    (root/"review.json").write_text(json.dumps(table,indent=2))


if __name__=="__main__":
    render(Path("exchange4"))
