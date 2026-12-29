"""Prepare secondary frozen inference using the same real source clips."""
from r2_external_audio import *


def run(base,out):
    out.mkdir()
    plan=json.loads((base/"trials.json").read_text())
    for k,digest in json.loads((base/"manifest.json").read_text())["hashes"].items():
        if fingerprint(base/k)!=digest: raise ValueError(k)
    def audio(key):
        with wave.open(str(base/(key+".wav")),"rb") as f:
            return np.frombuffer(f.readframes(f.getnframes()),"<i2").astype(float)
    worker=Worker()
    for t in plan["trials"]:
        if not t["split"] or t["task"]=="work": continue
        for speed in (100,104):
            n=round(16*STEP*speed/100)
            i=t["at"]*STEP+round(.073*RATE)
            for tag in ("target","decoy"):
                x=audio("b"+str(t["bed"]))
                source=audio(t["query"] if tag=="target" else "q"+str(t["alternate"]))
                clip=unit(np.interp(np.linspace(0,len(source)-1,n),np.arange(len(source)),source))
                fade=np.linspace(0,1,480)
                clip[:480]*=fade
                clip[-480:]*=fade[::-1]
                x[i:i+n]+=clip*np.sqrt(np.mean(x[i:i+n]**2))*10**(int(t["task"])/20)
                key=str(speed)+t[tag]
                put(out,key,x)
                np.save(out/(key+".npy"),worker.encode(pcm(out/(key+".wav"))),allow_pickle=False)
    save_new_report(out/"manifest.json",dict(stats=worker.stats,hashes={p.name:fingerprint(p) for p in out.iterdir()}))


if __name__=="__main__":
    run(Path(sys.argv[1]),Path(sys.argv[2]))
