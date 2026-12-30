"""Frozen speech-model diagnostic on existing public-domain vocal and band inputs."""
import subprocess
from r4_align import torch, ta, DEVICE, setup, align, resample, audio, match_level, separate, HASHES
from impact_trial import fingerprint, save_new_report
from pathlib import Path
import numpy as np
import sys


def stretch(x,rate,tempo=1,pitch=1):
    cmd=["ffmpeg","-nostdin","-v","error","-f","f32le","-ar",str(rate),"-ac","1","-i","pipe:0",
         "-af",f"rubberband=tempo={tempo}:pitch={pitch}","-f","f32le","pipe:1"]
    return np.frombuffer(subprocess.check_output(cmd,input=x.astype("<f4").tobytes()),"<f4").copy()


def run():
    torch.set_num_threads(4)
    model=setup()
    path=Path("r3-base.pt")
    if fingerprint(path)!=HASHES["base"]:
        raise ValueError(path)
    separator=ta.models.hdemucs_high(sources=["drums","bass","other","vocals"])
    separator.load_state_dict(torch.load(path,map_location="cpu",weights_only=True))
    separator.requires_grad_(False).eval().to(DEVICE)
    solo=audio("usa-solo.ogg",0,6.12)
    bed=audio("france-navy.ogg",10,6.12)
    mix=solo+match_level(solo,bed)
    ref=np.array([1.50,2.24,3.13,3.80,4.40])
    rows={}
    def measure(key,starts):
        error=abs(starts-ref)*1000
        rows[key]=dict(starts=starts.tolist(),median=float(np.median(error)),
                       p95=float(np.percentile(error,95)),within100=int(sum(error<=100.001)),
                       within250=int(sum(error<=250.001)))
        print(key,round(rows[key]["median"]),round(rows[key]["p95"]),rows[key]["within100"],rows[key]["within250"])
    measure("uniform",np.arange(5)*6.12/5)
    for name,wave in (("solo",solo),("mix",mix),("vocal",separate(separator,mix)[3])):
        x=resample(wave,44100,16000)
        for tempo in (1,1.25):
            y=x if tempo==1 else stretch(x,16000,tempo)
            times=align(model,y,["OH","SAY","CAN","YOU","SEE"])
            measure(name+str(tempo),np.array(times)[:,0]*tempo)
    return rows


if __name__=="__main__":
    save_new_report(Path(sys.argv[1]),run())
