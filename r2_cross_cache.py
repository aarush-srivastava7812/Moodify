"""Cross-source check with locked thresholds. Uses original R1 pilot recordings."""
from r2_external_audio import Worker,pcm,fingerprint,save_new_report,unit,put,Path,sys,json,np,RATE

FILES=["piano.ogg","rag.ogg","rossini.ogg","livery-stable-blues-1917.ogg","stars-and-stripes-forever-2017.ogg"]


def prepare(root):
    root.mkdir()
    sources=[pcm(k) for k in FILES]
    trials=[]
    for j,(sec,offset) in enumerate(zip((12,40,75),(1.113,2.477,3.859))):
        a=sec*RATE
        pos=round(offset*RATE)
        for i,x in enumerate(sources):
            q=f"q{j}_{i}"
            put(root,q,x[a:a+76800])
            put(root,f"b{j}_{i}",x[a:a+8*RATE])
            for level in (-6,-12):
                tags=[]
                for z in (i,(i+2)%5):
                    bed=sources[(i+1)%5][a:a+8*RATE].copy()
                    y=unit(sources[z][a:a+76800])
                    fade=np.linspace(0,1,480)
                    y[:480]*=fade
                    y[-480:]*=fade[::-1]
                    bed[pos:pos+76800]+=np.sqrt(np.mean(bed[pos:pos+76800]**2))*10**(level/20)*y
                    key=f"p{j}_{i}_{z}_{level}"
                    put(root,key,bed)
                    tags.append(key)
                trials.append(dict(query=q,level=level,offset=offset,target=tags[0],pool=tags+[f"b{j}_{z}" for z in range(5) if z!=i]))
    save_new_report(root/"trials.json",trials)
    w=Worker()
    for path in sorted(root.glob("*.wav")):
        np.save(path.with_suffix(".npy"),w.encode(pcm(path)),allow_pickle=False)
    save_new_report(root/"manifest.json",dict(stats=w.stats,sources={k:fingerprint(Path(k)) for k in FILES},
        hashes={p.name:fingerprint(p) for p in root.iterdir()}))


if __name__=="__main__":
    prepare(Path(sys.argv[1]))
