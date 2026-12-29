"""Build a local comparison pack from cleared pilot files and diagnostic controls."""
import json,subprocess,wave
from pathlib import Path
import numpy as np

RATE=24000
PAIRS=[
    (("usa-band.ogg",10,15),("usa-solo.ogg",9.8,15.6)),
    (("reserved36/3-reference.wav",6,8.4),("reserved36/3-decoy.wav",5.4,7.8)),
    (("vocal.ogg",150,155),("strings.wav",28.8,31.6)),
    (("reserved36/3-reference.wav",6,8.4),("reserved36/3-buried.wav",5.6,8)),
    (("syne-army.ogg",40,45),("vesti-la-giubba-1907.ogg",117.6,120.8))
]


def audio(file,a,b):
    raw=subprocess.check_output(["ffmpeg","-v","error","-nostdin","-i",str(Path(file).resolve()),
           "-ss",str(a),"-t",str(round(b-a,6)),"-ac","1","-ar",str(RATE),"-f","s16le","-"])
    x=np.frombuffer(raw,dtype="<i2").astype(float)
    assert abs(len(x)-round((b-a)*RATE))<=1 and x.any()
    fade=np.linspace(0,1,240)
    x[:240]*=fade
    x[-240:]*=fade[::-1]
    return x*min(3200/np.sqrt(np.mean(x*x)),26000/abs(x).max())


def write(path,x):
    with wave.open(str(path),"wb") as w:
        w.setparams((1,2,RATE,0,"NONE","NONE"))
        w.writeframes(np.rint(x).astype("<i2").tobytes())
    with wave.open(str(path),"rb") as w:
        assert w.getnframes()==len(x)
        assert np.max(np.abs(np.frombuffer(w.readframes(len(x)),"<i2")) )<=26000


if __name__=="__main__":
    folder=Path("R1-listen")
    folder.mkdir()
    track=[]
    instructions=["Each number plays a reference, one second of silence, then a candidate.",
                  "Listen once before replaying. Same core, backing/rhythm only, different or unsure?",
                  "For a partial match say which piece survived. Mention any cut-off beginnings or ends.",
                  "Start and candidate times in seconds on the combined file:"]
    pos=0
    for i,(a,b) in enumerate(PAIRS,1):
        first,second=audio(*a),audio(*b)
        clip=np.concatenate([first,np.zeros(RATE),second])
        write(folder/f"{i}.wav",clip)
        instructions.append(f"{i}. {pos/RATE:.1f} -> {(pos+len(first)+RATE)/RATE:.1f}")
        track.extend([clip,np.zeros(2*RATE)])
        pos+=len(clip)+2*RATE
    write(folder/"five-pairs.wav",np.concatenate(track[:-1]))
    (folder/"Listen.txt").write_text("\n".join(instructions))
    print(instructions,pos/RATE-2)
