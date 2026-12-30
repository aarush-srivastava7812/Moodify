"""Frozen HDemucs inference. Store only measurements and tonal features."""
import json
import subprocess
import sys
from pathlib import Path
import numpy as np
import torch
import torchaudio
from impact_trial import fingerprint, save_new_report
from r2_natural_cache import FILES, clips

RATE = 44100
HASHES = {"base":"85ce4420e0852344b816487b4c4bb821bd406376b93bf684b2b76aa56404c46a",
          "plus":"a004b2790d73ffeaa535db458a1a79b539dfdbafbccc31f275d07e632ebd7816"}
CONTROL = ["usa-band.ogg","france-navy.ogg","syne-army.ogg","sabre.ogg","post.ogg","piano.ogg"]


def audio(name,start=0,duration=6):
    data = subprocess.check_output(["ffmpeg","-nostdin","-v","error","-i",name,"-ss",str(start),
        "-t",str(duration),"-ar",str(RATE),"-ac","1","-f","f32le","pipe:1"])
    x = np.frombuffer(data,"<f4").copy()
    if not len(x):
        raise ValueError(name)
    size = round(duration*RATE)
    if abs(len(x)-size)<=RATE//100:
        return np.pad(x[:size],(0,max(0,size-len(x))))
    return x


def tonal(x):
    frames = x.reshape(-1,RATE//5)
    spectrum = abs(np.fft.rfft(frames*np.hanning(RATE//5)))[:,33:361]
    pitch = np.rint(12*np.log2(np.arange(33,361)*5/440)).astype(int)%12
    values = np.sqrt(spectrum**2 @ np.eye(12)[pitch])
    return (values/np.maximum(np.linalg.norm(values,axis=1,keepdims=True),1e-10)).tolist()


@torch.inference_mode()
def separate(model,x):
    signal = torch.from_numpy(x).to(next(model.parameters()).device)
    scale = signal.std()
    window = (signal-signal.mean())/scale.clamp_min(1e-8)
    padded = torch.nn.functional.pad(window,(2*RATE,8*RATE-len(x)))
    out = model(padded[None,None].repeat(1,2,1))[0].mean(1)[:,2*RATE:2*RATE+len(x)]
    if not torch.isfinite(out).all():
        raise ValueError("Invalid estimates")
    return (out*scale).cpu().numpy()


def switches(model):
    rows = []
    for start in range(5,41,7):
        pair = np.stack([audio(n,start) for n in ("usa-band.ogg","usa-solo.ogg")])
        pair /= np.sqrt((pair**2).mean(axis=1,keepdims=True))
        for first in (0,1):
            parts = pair.copy()
            parts[1-first,:3*RATE] *= 10**(-12/20)
            parts[first,3*RATE:] *= 10**(-12/20)
            stems = separate(model,parts.sum(axis=0))
            estimate = np.stack([stems[:3].sum(axis=0),stems[3]])
            def louder(x):
                return (x.reshape(2,24,-1)**2).mean(axis=2).argmax(axis=0).tolist()
            rows.append(dict(start=start,first=first,truth=louder(parts),pred=louder(estimate)))
    return rows


def run(name):
    checkpoint = Path(f"r3-{name}.pt")
    if fingerprint(checkpoint)!=HASHES[name]:
        raise ValueError(checkpoint)
    model = torchaudio.models.hdemucs_high(sources=["drums","bass","other","vocals"])
    model.load_state_dict(torch.load(checkpoint,map_location="cpu",weights_only=True))
    model.eval().requires_grad_(False).to("cuda" if torch.cuda.is_available() else "cpu")
    metadata = json.loads(Path(__file__).with_name("r2-sources.json").read_text())
    shares = {}
    for key in list(metadata["sources"])+CONTROL:
        x = audio(key,10) if key in CONTROL else audio(f"dj-pd/{key}-0.wav")
        power = (separate(model,x)**2).mean(axis=1)
        shares[key] = float(power[3]/max(power.sum(),1e-15))
    print(name,"archive done",flush=True)
    rows = switches(model)
    features = {}
    for i in range(4):
        for role,(start,length) in clips(i).items():
            if role=="loud":
                continue
            x = audio(FILES[i],start,length)
            other = np.concatenate([separate(model,x[a:a+6*RATE])[2] for a in range(0,len(x),6*RATE)])
            features[str(i)+role] = dict(mix=tonal(x),other=tonal(other))
    return dict(shares=shares,switches=rows,features=features)


if __name__=="__main__":
    torch.set_num_threads(4)
    for name in HASHES:
        path = Path(sys.argv[1]+name+".json")
        if not path.exists():
            save_new_report(path,run(name))
