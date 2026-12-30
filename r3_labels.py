"""Fetch only orchestral function intervals from the pinned S3 release."""
import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import urlopen
import re

REV = "f845a46314fc603259bbe9bdf773a7bb2d235295"


def fetch(entry):
    path = entry["path"]
    target = Path("roles3",path.split("/")[1],Path(path).name)
    target.parent.mkdir(parents=True,exist_ok=True)
    if target.exists():
        data = target.read_bytes()
    else:
        url = f"https://raw.githubusercontent.com/iis-mctl/mctl-symphony-dataset/{REV}/{path}"
        with urlopen(url,timeout=25) as response:
            data = response.read(100000)
    digest = hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()
    if digest!=entry["sha"]:
        raise ValueError(path)
    if not target.exists():
        target.write_bytes(data)


if __name__=="__main__":
    index = json.loads(Path("s3tree.json").read_text())
    if index["sha"]!=REV or index["truncated"]:
        raise ValueError("Incorrect index")
    entries = [e for e in index["tree"] if re.fullmatch(
        r"symbolic_symphony_set/(mo|be|dv|tc)[1-4]/annotations/orchestral_texture/[a-zA-Z0-9_-]+\.csv",e["path"])]
    with ThreadPoolExecutor(6) as pool:
        jobs = [pool.submit(fetch,e) for e in entries]
        failed = [str(job.exception()) for job in jobs if job.exception()]
    print(len(entries),len(failed),failed[:2])
    if failed:
        raise SystemExit(1)
