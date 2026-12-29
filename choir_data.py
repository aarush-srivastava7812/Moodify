from pathlib import Path
import io,zipfile,re
DATA=Path("choir-data")
def dag(piece,band,take):
    final=piece=="LI" and ((band=="FullChoir" and take==3) or take>=5)
    first=(3 if band=="FullChoir" else 5) if final else (3 if take>2 else 1)
    def read(path,prefix,pattern,base):
        with zipfile.ZipFile("dag-tail.bin") as z:
            z.fp.close()
            z.fp=io.BytesIO((DATA/path).read_bytes())
            entries=[i for i in z.infolist() if prefix in i.filename and f"DCS_{piece}_{band}_Take0" in i.filename]
            offset=base or next(i.header_offset for i in entries if f"Take0{first}_" in i.filename)+5103944950
            for i in entries:
                if f"Take0{take}_" in i.filename and re.search(pattern,i.filename):
                    i.header_offset+=5103944950-offset
                    i._end_offset+=5103944950-offset
                    yield i.filename.split("/")[-1],z.read(i).decode("utf-8-sig")
    return dict([*read("beats.bin","csv_beat","csv$",172192680),
                 *read(piece+band+("check.bin" if final else "extra.bin" if take>2 else ".bin"),"PYIN","DYN.csv$",None)])
