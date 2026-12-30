"""Frozen English speech timing diagnostic. No training or song text export."""
import sys
import json
from pathlib import Path
import numpy as np
import torch
import torchaudio as ta
from impact_trial import fingerprint,save_new_report
from r3_mix import audio,separate,HASHES

RATE=16000
WORDS="ONE TWO THREE ONE TWO THREE".split()
DEVICE="cuda" if torch.cuda.is_available() else "cpu"


def resample(x,src,dst):
    return ta.functional.resample(torch.from_numpy(x),src,dst).numpy()


def setup():
    checkpoint=Path("r4-speech.pth")
    if fingerprint(checkpoint)!="488fd4f16de84438ffc945334278c1b9fb9b7159a806c1080b16111a958c945d":
        raise ValueError("Speech checkpoint changed")
    network=ta.models.wav2vec2_base(aux_num_out=29)
    state=torch.load(checkpoint,map_location="cpu",weights_only=True)
    # TorchAudio 2.6 WAV2VEC2_ASR_BASE_960H omits three fairseq dictionary entries.
    for key in ("aux.weight","aux.bias"):
        state[key]=torch.cat((state[key][:1],state[key][4:]))
    network.load_state_dict(state)
    return network.requires_grad_(False).eval().to(DEVICE)


@torch.inference_mode()
def align(model,x,words):
    vocabulary=ta.pipelines.WAV2VEC2_ASR_BASE_960H.get_labels()
    text="|".join(words)
    tokens=torch.tensor([[vocabulary.index(c) for c in text]],dtype=torch.int32)
    emissions=model(torch.from_numpy(x).float()[None].to(DEVICE))[0].log_softmax(-1).cpu()
    path,scores=ta.functional.forced_align(emissions,tokens,blank=0)
    spans=ta.functional.merge_tokens(path[0],scores[0].exp())
    if [s.token for s in spans]!=tokens[0].tolist():
        raise ValueError("Incomplete token path")
    out=[]
    i=0
    for word in words:
        group=spans[i:i+len(word)]
        out.append([group[0].start*.02,group[-1].end*.02])
        i+=len(word)+1
    return out


def utterance(speaker):
    chunks=[]
    marks=[]
    for i in range(6):
        x=resample(audio(f"digits4/{1+i%3}_{speaker}_{i//3}.wav"),44100,RATE)
        chunks.append(np.zeros(2400,dtype=np.float32))
        start=sum(map(len,chunks))
        marks.append([start/RATE,(start+len(x))/RATE])
        chunks.append(x)
    return np.concatenate(chunks),marks


def match_level(x,y):
    return y*np.sqrt(np.mean(x*x)/np.mean(y*y))


def run():
    torch.set_num_threads(4)
    model=setup()
    checkpoint=Path("r3-base.pt")
    if fingerprint(checkpoint)!=HASHES["base"]:
        raise ValueError("Separation checkpoint changed")
    separator=ta.models.hdemucs_high(sources=["drums","bass","other","vocals"])
    separator.load_state_dict(torch.load(checkpoint,map_location="cpu",weights_only=True))
    separator.eval().requires_grad_(False).to(DEVICE)
    speakers=sorted(p.stem.split("_")[1] for p in Path("digits4").glob("1_*_0.wav"))
    if len(speakers)!=6:
        raise ValueError("Expected six speakers")
    rows=[]
    for i,speaker in enumerate(speakers):
        x,marks=utterance(speaker)
        y,other=utterance(speakers[(i+1)%6])
        backing=resample(audio("france-navy.ogg",10),44100,RATE)[:len(x)]
        mix=x+match_level(x,backing)
        vocal=resample(separate(separator,resample(mix,RATE,44100))[3],44100,RATE)
        overlap=x+match_level(x,np.pad(y,(4800,len(x)))[:len(x)])
        missing=x.copy()
        a,b=marks[4]
        missing[round(a*RATE):round(b*RATE)]=0
        estimates={name:align(model,signal,WORDS) for name,signal in
                   dict(clean=x,mix=mix,vocal=vocal,overlap=overlap,missing=missing).items()}
        estimates["uniform"]=[[j*len(x)/RATE/6,(j+1)*len(x)/RATE/6] for j in range(6)]
        rows.append(dict(speaker=speaker,marks=marks,estimates=estimates,
                         competitor=speakers[(i+1)%6],second=[[a+.3,min(b+.3,len(x)/RATE)] for a,b in other if a+.3<len(x)/RATE]))
        print(speaker,flush=True)
    return rows


if __name__=="__main__":
    save_new_report(Path(sys.argv[1]),run())
