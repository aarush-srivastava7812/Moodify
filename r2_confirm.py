"""Local spectral confirmation of native MuQ winners. No model fitting."""
from r2_external import np,Path,sys,json,wave,lru_cache,save_new_report,spectrum


def confirm(root,shifted,rows,threshold=None):
    def norm(z):
        z=z-z.mean(axis=0)
        return z/max(np.linalg.norm(z),1e-10)
    @lru_cache(None)
    def check(q,k,start):
        a=[norm(x) for x in np.split(spectrum(root/(q+".wav")),2)]
        with wave.open(str((shifted if k[0].isdigit() else root)/(k+".wav")),"rb") as f:
            y=np.frombuffer(f.readframes(f.getnframes()),"<i2").astype(float)
        left=max(0,round(start*24000)-2400)
        right=min(len(y)-76800,round(start*24000)+2400)
        if right<left: return -1.
        samples=np.stack([y[i:i+76800] for i in range(left,right+1,240)])
        mag=np.abs(np.fft.rfft(samples.reshape(-1,64,1200)*np.hanning(1200)))[:,:,2:251]
        v=np.log1p(mag/np.maximum(mag.mean(axis=2,keepdims=True),1e-9))
        return max(min(float((p*norm(b)).sum()) for p,b in zip(a,np.split(w,2))) for w in v)
    for r in rows:
        r["confirmation"]=check(r["query"],r["winner"],r["start"])
    if threshold is not None:
        for r in rows: r["confirmed"]=r["review"] and r["confirmation"]>threshold
        return rows
    threshold=max(r["confirmation"] for r in rows if not r["split"] and r["absent"])
    print(threshold)
    for r in rows: r["confirmed"]=r["review"] and r["confirmation"]>threshold
    for s in (0,100,104):
        for l in ("0","-6","-12"):
            group=[x for x in rows if x["split"] and x["speed"]==s and x["level"]==l and x["confirmed"]]
            print(s,l,sum(x["hit"] for x in group),sum(not x["hit"] and not x["absent"] for x in group),sum(x["absent"] for x in group))
    return rows


if __name__=="__main__":
    save_new_report(Path(sys.argv[4]),confirm(Path(sys.argv[1]),Path(sys.argv[2]),json.loads(Path(sys.argv[3]).read_text())))
