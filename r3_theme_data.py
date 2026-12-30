import json,hashlib,re
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from urllib.request import urlopen
from urllib.parse import quote

REV="9309b15c44b8e1e8c5ebce5b88173a16f72dd243"

def fetch(entry):
    key=entry["path"]
    target=Path("theme3")/Path(key).name
    if target.exists():
        data=target.read_bytes()
    else:
        url=f"https://raw.githubusercontent.com/MarkGotham/Hauptstimme/{REV}/{quote(key)}"
        with urlopen(url,timeout=35) as response:
            data=response.read(6000000)
    if hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()!=entry["sha"]:
        raise ValueError(key)
    if not target.exists():
        target.write_bytes(data)


if __name__=="__main__":
    tree=json.loads(Path("main3tree.json").read_text())
    if tree["sha"]!=REV or tree["truncated"]:
        raise ValueError("Wrong index")
    Path("theme3").mkdir(exist_ok=True)
    entries=[e for e in tree["tree"] if e["path"].startswith("data/") and e["path"].endswith(("_annotations.csv","_alignment.csv"))]
    if len({Path(e["path"]).name for e in entries})!=len(entries):
        raise ValueError("Duplicate filenames")
    with ThreadPoolExecutor(6) as pool:
        jobs=[pool.submit(fetch,e) for e in entries]
        errors=[str(j.exception()) for j in jobs if j.exception()]
    print(len(entries),errors[:3])
    if errors:
        raise SystemExit(1)
