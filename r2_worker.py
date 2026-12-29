"""Run only inside the isolated local worker. No network or gradient updates."""
from pathlib import Path
import json,os,sys,subprocess,time,zipfile
os.environ.update(HF_HUB_OFFLINE="1",TRANSFORMERS_OFFLINE="1",HF_HOME=str(Path("r2hf").resolve()))
import numpy as np
from impact_trial import fingerprint,save_new_report

FILES={"muq-source.zip":"9d8a9da8c030ae3d8be4b40853ab317fb8071dccd3cc6c183dc1bd8fdf6d0300",
       "muq-config.json":"237335ee27d8fb951ce778701a12a79e06c51ae636dd786f97e45f51ce532543",
       "muq-weights.safetensors":"273febab2be02872c37d2c37e48a9d6c52c1c9392f3eeeabd498efa281ccb7a6"}


def pcm(path):
    raw=subprocess.check_output(["ffmpeg","-nostdin","-v","error","-xerror","-i",str(Path(path).resolve()),
            "-ac","1","-ar","24000","-f","f32le","-"])
    return np.frombuffer(raw,"<f4").copy()


class Worker:
    def __init__(self):
        start=time.perf_counter()
        for name,sha in FILES.items():
            if fingerprint(Path(name))!=sha: raise ValueError(name)
        import torch
        from safetensors.torch import load_file
        with zipfile.ZipFile("muq-source.zip") as z:
            root=next(n for n in z.namelist() if n.endswith("/src/muq/muq/__init__.py"))
            sys.path.insert(0,str(Path("muq-source.zip").resolve()/root.rsplit("/",2)[0]))
        from muq import MuQ
        self.t=torch
        self.device="cuda" if torch.cuda.is_available() else "cpu"
        torch.set_num_threads(4)
        model=MuQ(json.loads(Path("muq-config.json").read_text()))
        state=load_file("muq-weights.safetensors",device="cpu")
        model.load_state_dict(state,strict=True)
        self.model=model.eval().requires_grad_(False).to(self.device)
        if len(model.model.conformer.layers)!=12: raise ValueError("Layer mismatch")
        self.stats=dict(device=self.device,torch=str(torch.__version__),load=time.perf_counter()-start,
            hardware=torch.cuda.get_device_name() if self.device=="cuda" else "CPU",calls=[])

    def encode(self,x):
        t=self.t
        start=time.perf_counter()
        with t.inference_mode():
            h=self.model(t.from_numpy(x).to(self.device)[None],output_hidden_states=True).hidden_states
            if len(h)!=13: raise ValueError(len(h))
            a=np.stack([h[k][0].cpu().numpy() for k in (8,11)])
        if a.shape[2]!=1024 or abs(a.shape[1]-len(x)/960)>2 or not np.isfinite(a).all():
            raise ValueError(a.shape)
        import psutil
        self.stats["calls"].append(dict(duration=len(x)/24000,shape=list(a.shape),
            seconds=time.perf_counter()-start,gpu=t.cuda.max_memory_allocated() if self.device=="cuda" else 0,
            host=psutil.Process().memory_info().peak_wset))
        return a


def smoke():
    w=Worker()
    x=pcm("dev36/1-reference.wav")
    y=pcm("dev36/2-transfer.wav")
    cue=np.concatenate([x,y])
    def part(a,b): return w.encode(cue[a*24000:b*24000])
    ref=part(5,15)
    again=part(5,15)
    def sim(a,b):
        return ((a*b).sum(-1)/(np.linalg.norm(a,axis=-1)*np.linalg.norm(b,axis=-1))).mean(-1).tolist()
    out=dict(repeat=float(np.max(abs(ref-again))))
    for a,b in [(0,20),(0,30),(7,17)]:
        other=part(a,b)
        out[str((a,b))]=sim(ref[:,50:150],other[:,(7-a)*25:(11-a)*25])
    out["stats"]=w.stats
    return out


if __name__=="__main__":
    result=smoke()
    print(result)
    save_new_report(Path(sys.argv[1]),result)
