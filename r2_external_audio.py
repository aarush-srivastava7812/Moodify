"""Frozen Citizen DJ external trial. Run under the R2 interpreter."""
from pathlib import Path
import json,sys,wave
import numpy as np
from r2_worker import Worker,pcm,fingerprint,save_new_report

RATE=24000
STEP=4800


def unit(x):
    level=np.sqrt(np.mean(x**2))
    if level<1e-6: raise ValueError("Silent recording")
    return x/level


def put(root,name,x):
    x=x*.86/np.max(abs(x))
    with wave.open(str(root/(name+".wav")),"wb") as f:
        f.setparams((1,2,RATE,0,"NONE","NONE"))
        f.writeframes(np.rint(x*32767).astype("<i2").tobytes())


def center(x,n):
    start=(len(x)-n)//2
    if start<0: raise ValueError("Short clip")
    return x[start:start+n].copy()


def prepare(root):
    plan=json.loads(Path(__file__).with_name("r2-sources.json").read_text())
    rng=np.random.default_rng(782351)
    inventory={}
    trials=[]
    for split,pairs in enumerate((plan["pairs"][:4],plan["pairs"][4:])):
        tracks={}
        mates={}
        for c,a,b in pairs:
            for ident,mate in ((a,b),(b,a)):
                meta=plan["sources"][str(ident)]
                assert meta["year"]<1923 and meta["collection"]==c and ident not in inventory
                assert meta["title"]==plan["sources"][str(mate)]["title"]
                paths=[Path("dj-pd")/f"{ident}-{j}.wav" for j in range(min(3,len(meta["urls"])))]
                if [fingerprint(p) for p in paths]!=meta["sha256"]: raise ValueError(ident)
                path=max(paths,key=lambda p:p.stat().st_size)
                x=pcm(path)
                tracks[ident]=center(x,min(len(x)//STEP,120)*STEP)
                inventory[ident]=dict(path=str(path),sha=fingerprint(path),title=meta["title"],collection=c,
                    url=meta["urls"][int(path.stem.split("-")[1])],seconds=len(tracks[ident])/RATE)
                put(root,"t"+str(ident),tracks[ident])
                put(root,"q"+str(ident),center(tracks[ident],16*STEP))
                if len(tracks[ident])>=40*STEP: put(root,"b"+str(ident),center(tracks[ident],40*STEP))
                mates[ident]=mate
        names=list(tracks)
        for i,key in enumerate(names):
            order=names[i+1:]+names[:i]
            trials.append(dict(split=split,task="work",query="q"+str(key),target="t"+str(mates[key]),
                pool=["t"+str(t) for t in order],at=None))
            beds=[k for k in order if k!=mates[key] and len(tracks[k])>=40*STEP]
            bed=beds[0]
            alt=next(k for k in order if k not in (mates[key],bed,mates[bed]))
            pos=int(rng.integers(3,22))
            backdrop=center(tracks[bed],40*STEP)
            local=backdrop[pos*STEP:(pos+16)*STEP]
            level=np.sqrt(np.mean(local**2))
            for db in (0,-6,-12):
                tags=[]
                for source in (key,alt):
                    tag=f"m{key}_{db}_{int(rng.integers(100000000))}"
                    z=backdrop.copy()
                    part=unit(center(tracks[source],16*STEP))
                    f=np.linspace(0,1,480)
                    part[:480]*=f
                    part[-480:]*=f[::-1]
                    z[pos*STEP:(pos+16)*STEP]+=part*level*10**(db/20)
                    put(root,tag,z)
                    tags.append(tag)
                pool=tags+["b"+str(k) for k in beds]
                rng.shuffle(pool)
                trials.append(dict(split=split,task=str(db),query="q"+str(key),target=tags[0],
                    decoy=tags[1],bed=bed,alternate=alt,pool=pool,at=pos))
    assert len({row["sha"] for row in inventory.values()})==22
    return dict(inventory=inventory,trials=trials)


def run(root):
    root.mkdir()
    plan=prepare(root)
    save_new_report(root/"trials.json",plan)
    worker=Worker()
    for i,p in enumerate(sorted(root.glob("*.wav"))):
        np.save(p.with_suffix(".npy"),worker.encode(pcm(p)),allow_pickle=False)
        if i%50==0: print(i,flush=True)
    save_new_report(root/"manifest.json",dict(stats=worker.stats,hashes={p.name:fingerprint(p) for p in root.iterdir()}))


if __name__=="__main__":
    run(Path(sys.argv[1]))
