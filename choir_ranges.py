from pathlib import Path
import zipfile,io,urllib.request,concurrent.futures,re,json
from impact_trial import fingerprint
out=Path("choir-data")

def fetch(args):
 name,url,a,b,info=args
 path=out/name
 if path.exists():return
 try:
  req=urllib.request.Request(url,headers={"Range":f"bytes={a}-{b-1}"})
  with urllib.request.urlopen(req,timeout=160) as r:
   if r.status!=206 or not r.headers["Content-Range"].startswith(f"bytes {a}-{b-1}/"):raise ValueError("range")
   chunk=r.read(b-a)
  if info is not None:
   with zipfile.ZipFile("esm-tail.bin") as z:
    z.fp.close();z.fp=io.BytesIO(chunk)
    info.header_offset=0;info._end_offset=len(chunk)
    chunk=z.read(info)
  path.write_bytes(chunk)
 except Exception as e: raise RuntimeError(name) from e
def main():
 out.mkdir(exist_ok=True)
 expected=json.loads(Path(__file__).with_name("choir-hashes.json").read_text())
 for name in ("dag-tail.bin","esm-tail.bin"):
  if fingerprint(Path(name))!=expected[name]: raise ValueError(name)
 base="https://zenodo.org/records/"
 url=base+"5848990/files/EsmucChoirDataset_v1.0.0.zip"
 jobs=[]
 for i in zipfile.ZipFile("esm-tail.bin").infolist():
  if re.fullmatch(r'DG_(FT_take[12]|IS_[a-z]+[12])_[SATB]1[.]lab',i.filename) or re.fullmatch(r"DG_(FT_take[34]|IS_[a-z]+[12])_[SATB]2[.]lab",i.filename):
   jobs.append((i.filename,url,i.header_offset+2336232986,i._end_offset+2336232986,i))
 url=base+"4607867/files/DagstuhlChoirset_V1.2.1.zip"
 jobs.append(("beats.bin",url,172192680,172218112,None))
 z=zipfile.ZipFile("dag-tail.bin")
 for piece in ("LI","TP"):
  for band in ("FullChoir","QuartetA"):
   sel=[i for i in z.infolist() if "PYIN" in i.filename and f"DCS_{piece}_{band}_Take0" in i.filename and re.search(r"Take0[12]_",i.filename)]
   jobs.append((piece+band+".bin",url,sel[0].header_offset+5103944950,sel[-1]._end_offset+5103944950,None))
 for piece,band in (("TP","FullChoir"),("LI","QuartetB")):
  sel=[i for i in z.infolist() if "PYIN" in i.filename and f"DCS_{piece}_{band}_Take0" in i.filename and re.search(r"Take0[34]_",i.filename)]
  jobs.append((piece+band+"extra.bin",url,sel[0].header_offset+5103944950,sel[-1]._end_offset+5103944950,None))
 for band,takes in (("FullChoir","3"),("QuartetA","56"),("QuartetB","5")):
  sel=[i for i in z.infolist() if f"PYIN/DCS_LI_{band}_Take0" in i.filename and re.search(f"Take0[{takes}]_",i.filename)]
  jobs.append(("LI"+band+"check.bin",url,sel[0].header_offset+5103944950,sel[-1]._end_offset+5103944950,None))
 print(len(jobs),sum(b-a for _,_,a,b,_ in jobs))
 list(concurrent.futures.ThreadPoolExecutor(3).map(fetch,jobs[::-1]))

 for name,digest in expected.items():
  if fingerprint(Path(name))!=digest: raise ValueError(name)


if __name__=="__main__":
 main()
