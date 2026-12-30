"""Use fixed examples to mask spectral energy. No fitting or audio export."""
import json
import numpy as np
from r3_mix import audio, RATE
from r3_mix_score import balance, transition_counts
from pathlib import Path


def power(x):
    frames = x.reshape(24,5,RATE//20)
    return (abs(np.fft.rfft(frames*np.hanning(frames.shape[-1])))**2).mean(axis=1)


def compare():
    templates = np.stack([power(audio(n,10)).mean(axis=0) for n in ("france-navy.ogg","vocal.ogg")])
    templates /= templates.sum(axis=1,keepdims=True)
    mask = templates/np.maximum(templates.sum(axis=0),1e-15)
    rows = {"raw":[],"guided":[]}
    for start in range(5,41,7):
        pair = np.stack([audio(n,start) for n in ("usa-band.ogg","usa-solo.ogg")])
        pair /= np.sqrt((pair**2).mean(axis=1,keepdims=True))
        for first in (0,1):
            parts = pair.copy()
            parts[1-first,:3*RATE] *= 10**(-12/20)
            parts[first,3*RATE:] *= 10**(-12/20)
            truth = (parts.reshape(2,24,-1)**2).mean(axis=2).argmax(axis=0).tolist()
            spectrum = power(parts.sum(axis=0))
            raw = np.sqrt(spectrum) @ np.sqrt(templates).T
            guided = spectrum @ (mask**2).T
            for name,values in (("raw",raw),("guided",guided)):
                rows[name].append(dict(start=start,first=first,truth=truth,pred=values.argmax(axis=1).tolist()))
    for name in ("base","plus"):
        rows[name] = json.loads(Path("mix3"+name+".json").read_text())["switches"]
    for name,group in rows.items():
        if len(group)!=12 or any((a["start"],a["first"],a["truth"])!=(b["start"],b["first"],b["truth"])
                                 for a,b in zip(group,rows["raw"])):
            raise ValueError("Mismatched source controls")
        delay = [next((i for i,v in enumerate(row["pred"][12:]) if v!=row["first"]),None)
                 if row["pred"][11]==row["first"] else None for row in group]
        print(name,balance(group),transition_counts(group),delay)


if __name__=="__main__":
    compare()
