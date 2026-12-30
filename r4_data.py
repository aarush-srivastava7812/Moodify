"""Pinned public speech clips and timing-only annotations."""
import hashlib
import json
import re
from pathlib import Path
from urllib.request import urlopen
from urllib.parse import quote
from concurrent.futures import ThreadPoolExecutor

SOURCES = [
    ("digits4","Jakobovski/free-spoken-digit-dataset","26eb9aaf76e81b692f806f9140c2d2777410d7a1",r"recordings/[123]_[a-z]+_[01]\.wav"),
    ("timings4","f90/jamendolyrics","f093b7a74e034deac21eb5ea3fc40769b29c35b0",r"annotations/words/[^/]+\.csv")]


def fetch(job):
    folder,repo,revision,entry = job
    path = entry["path"]
    dest = Path(folder)/Path(path).name
    if dest.exists():
        data = dest.read_bytes()
    else:
        with urlopen(f"https://raw.githubusercontent.com/{repo}/{revision}/{quote(path)}",timeout=40) as response:
            data = response.read(300000)
    if hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()!=entry["sha"]:
        raise ValueError(path)
    if not dest.exists():
        dest.write_bytes(data)


if __name__=="__main__":
    for folder,repo,revision,pattern in SOURCES:
        index = json.loads(Path(folder+".json").read_text(encoding="utf-8"))
        if index["sha"]!=revision or index["truncated"]:
            raise ValueError(folder)
        Path(folder).mkdir(exist_ok=True)
        jobs = [(folder,repo,revision,e) for e in index["tree"] if re.fullmatch(pattern,e["path"])]
        with ThreadPoolExecutor(5) as pool:
            futures = [pool.submit(fetch,j) for j in jobs]
            failed = [j[3]["path"] for j,f in zip(jobs,futures) if f.exception()]
            if failed:
                raise ValueError(failed)
        print(folder,len(jobs),flush=True)
