"""ChoraleBricks 1.0.0 timing-only sensitivity. Read CSV ranges, never extract audio."""
import csv,io,zipfile,zlib,struct,itertools,sys
from pathlib import Path
from collections import defaultdict
import numpy as np
from impact_trial import save_new_report


def tables():
    directory=zipfile.ZipFile(io.BytesIO(Path("cbfull.bin").read_bytes()))
    index={v.header_offset+1157682305:v for v in directory.infolist()}
    for file in sorted(Path(".").glob("cb-*-*.bin")):
        _,lo,hi=file.stem.split("-")
        data=file.read_bytes()
        if len(data)!=int(hi)-int(lo)+1: raise ValueError(file)
        pos=0
        while pos<len(data):
            info=index[int(lo)+pos]
            if data[pos:pos+4]!=b"PK\x03\x04" or "/alignments/" not in info.filename: raise ValueError(file)
            n,m=struct.unpack_from("<HH",data,pos+26)
            pos+=30+n+m
            block=data[pos:pos+info.compress_size]
            pos+=len(block)
            if info.is_dir(): continue
            if info.file_size>200000 or not info.filename.endswith(".csv"): raise ValueError(info.filename)
            raw=zlib.decompress(block,-15) if info.compress_type==8 else block
            if len(raw)!=info.file_size or zlib.crc32(raw)!=info.CRC: raise ValueError(info.filename)
            name=Path(info.filename)
            blocks=defaultdict(list)
            for r in csv.DictReader(io.StringIO(raw.decode("utf-8-sig")),delimiter=";"):
                a=float(r["t_start"])
                key=int((float(r["start_meas"])-1)//2)
                if key>=0: blocks[key].append((a,a+float(r["t_dur"])))
            yield name.parts[1],name.stem[:2],name.stem,{k:sorted(v) for k,v in blocks.items() if len(v)>=4}


def pattern(v):
    a=np.array([r[0] for r in v])
    return (a-a[0])/(v[-1][1]-a[0])


def rank(q,targets):
    options=sorted((float(np.mean(abs(pattern(q)-pattern(v)))),k)
                   for k,v in targets.items() if len(v)==len(q))
    if not options or (len(options)>1 and abs(options[0][0]-options[1][0])<1e-10): return None
    return options[0][1]


def run():
    groups=defaultdict(dict)
    for work,part,name,blocks in tables(): groups[work,part][name]=blocks
    rows=[]
    for (work,part),g in groups.items():
        if len(g)<2: continue
        a,b=min(g),max(g)
        for k,q in g[a].items():
            v=g[b].get(k)
            rows.append(dict(work=work,part=part,source=a,target=b,block=k,
                error=max(abs(q[0][0]-v[0][0]),abs(q[-1][1]-v[-1][1])) if v else None,
                best=rank(q,g[b]),absent=rank(q,{j:w for j,w in g[b].items() if j!=k})))
    return dict(tables=sum(map(len,groups.values())),works=len({w for w,p in groups}),rows=rows)


if __name__=="__main__":
    result=run()
    rows=result["rows"]
    print(result["works"],result["tables"],len(rows),sum(r["error"] is not None for r in rows),
          sum(r["error"] is not None and r["error"]<=.4 for r in rows),
          sum(r["best"]==r["block"] for r in rows),sum(r["best"] is None for r in rows),
          sum(r["absent"] is not None for r in rows))
    save_new_report(Path(sys.argv[1]),result)
