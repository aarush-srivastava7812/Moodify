"""Cache isolated queries and continuous target embeddings for the R2 plan."""
from r2_worker import Worker,pcm,Path,sys,np,json,time,fingerprint,save_new_report
from check_diagnostic import family,RATE
from unittest.mock import patch

REAL=["usa-band.ogg","usa-solo.ogg","syne-army.ogg","syne-navy.ogg","france-navy.ogg","strings.wav","vocal.ogg","vesti-la-giubba-1907.ogg"]


def generate(root):
    fresh=root/"fresh"
    fresh.mkdir()
    original=np.random.default_rng
    with patch.object(np.random,"default_rng",lambda seed:original(seed+90000)):
        marks=[m for i in range(6) for m in family(fresh,i)]
    save_new_report(fresh/"results.json",dict(rate=RATE,marks=marks))


def extract(root):
    root.mkdir()
    generate(root)
    w=Worker()
    manifest={}
    def cache(name,x):
        chunks=[]
        for start in range(0,len(x),480000):
            left=max(0,start-96000)
            window=x[left:start+576000]
            if len(window)<24000:
                window=np.pad(window,(0,24000-len(window)))
            h=w.encode(window)
            j=(start-left)//960
            chunks.append(h[:,j:j+500])
        data=np.concatenate(chunks,axis=1)[:,:len(x)//960]
        if abs(data.shape[1]-len(x)//960)>1: raise ValueError(name)
        np.save(root/(name+".npy"),data,allow_pickle=False)
    for folder in [Path("dev36"),Path("reserved36"),root/"fresh"]:
        for m in json.loads((folder/"results.json").read_text())["marks"]:
            path=folder/m["id"]
            name=folder.name+"_"+m["id"]
            manifest[name]=fingerprint(path)
            x=pcm(path)
            if m["role"] in ("reference","empty"):
                a,b=[m[k]*24000//RATE for k in ("start","end")]
                if m["role"]=="reference": cache(name+"_cue",x)
                x=x[a:b]
            cache(name,x)
        print(folder,flush=True)
    for name in REAL:
        x=pcm(name)
        manifest[name]=fingerprint(Path(name))
        cache(name,x)
        if name in REAL[:4]+["strings.wav"]:
            for at in ([10,25,40] if name!="strings.wav" else [10,30,50,70,90,110]):
                cache(name+str(at),x[at*24000:(at+5)*24000])
        print(name,flush=True)
    outputs={p.name:fingerprint(p) for p in root.glob("*.npy")}
    save_new_report(root/"manifest.json",dict(inputs=manifest,stats=w.stats,outputs=outputs))


def validate(root):
    manifest=json.loads((root/"manifest.json").read_text())
    for name,digest in manifest["inputs"].items():
        src=Path(name)
        for prefix in ("dev36","reserved36","fresh"):
            if name.startswith(prefix+"_"):
                src=(root/prefix if prefix=="fresh" else Path(prefix))/name[len(prefix)+1:]
        if fingerprint(src)!=digest:
            raise ValueError("Changed source: "+name)
    outputs=manifest.get("outputs")
    if outputs is None:
        outputs=json.loads((root/"output-hashes.json").read_text())
    if outputs!={p.name:fingerprint(p) for p in root.glob("*.npy")}:
        raise ValueError("Missing or changed embedding file")


if __name__=="__main__":
    extract(Path(sys.argv[1]))
