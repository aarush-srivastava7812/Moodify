from r2_worker import Worker,pcm,Path,sys,np,json,fingerprint,save_new_report
import wave,subprocess

FILES=["stars-and-stripes-forever-2017.ogg","navy.ogg","marine1999.ogg","rossini.ogg","piano.ogg"]
EDGES=[(65.7,98.6,121.3,154.0),(68.4,101.6,124.7,154.1),(63.9,96.9,119.3,152.9)]
MARKS=(1,7,13,19)
RATE=24000


def clips(i):
    if i>=3: return {"other":(40,24)}
    a,b,c,d=EDGES[i]
    return dict(exposed=((a+b)/2-12,24),quiet=((c+d)/2-12,24),
                loud=(d+27,24),bridge=((b+c)/2-9,18))


def low(x):
    raw=subprocess.check_output(["ffmpeg","-nostdin","-v","error","-f","f32le","-ar","24000","-ac","1","-i","pipe:0",
         "-af","lowpass=f=1200:p=2,lowpass=f=1200:p=2","-f","f32le","pipe:1"],input=x.tobytes())
    return np.frombuffer(raw,"<f4").copy()


def cache(root):
    root.mkdir()
    worker=Worker()
    meta={}
    def put(name,x):
        spec=abs(np.fft.rfft(x.reshape(-1,2400)*np.hanning(2400)))**2
        meta[name]=dict(db=float(10*np.log10(np.mean(x*x))),ratio=float(10*np.log10(spec[:,120:600].sum()/spec[:,10:120].sum())))
        for prefix,y in (("raw",x),("low",low(x))):
            path=root/(prefix+name)
            with wave.open(str(path)+".wav","wb") as f:
                f.setparams((1,2,RATE,0,"NONE","NONE"))
                f.writeframes((np.clip(y,-1,1)*32767).astype("<i2").tobytes())
            data=worker.encode(pcm(str(path)+".wav"))
            np.save(str(path)+".npy",data,allow_pickle=False)
    for i,file in enumerate(FILES):
        x=pcm(file)
        for role,(a,n) in clips(i).items():
            y=x[round(a*RATE):round((a+n)*RATE)]
            assert len(y)==n*RATE
            put(str(i)+role,y)
            if role=="exposed":
                for mark in MARKS: put(f"{i}q{mark}",y[mark*RATE:(mark+5)*RATE])
        print(file,flush=True)
    save_new_report(root/"manifest.json",dict(meta=meta,stats=worker.stats,
        sources={f:fingerprint(Path(f)) for f in FILES},files={p.name:fingerprint(p) for p in root.iterdir()}))


if __name__=="__main__": cache(Path(sys.argv[1]))
