from r3_labels import REV, Path, json, hashlib, ThreadPoolExecutor, urlopen
import csv
import io


def fetch(entry):
    key = entry["path"]
    with urlopen(f"https://raw.githubusercontent.com/iis-mctl/mctl-symphony-dataset/{REV}/{key}",timeout=40) as response:
        raw = response.read(500000)
    if hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()!=entry["sha"]:
        raise ValueError(key)
    rows = csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
    return Path(key).stem, list(rows)


def features():
    tree = json.loads(Path("s3tree.json").read_text())
    if tree["sha"]!=REV or tree["truncated"]:
        raise ValueError("Incorrect index")
    entries = [e for e in tree["tree"] if e["path"].startswith("symbolic_symphony_set/be1/annotations/note/") and e["path"].endswith(".csv")]
    with ThreadPoolExecutor(5) as pool:
        return dict(pool.map(fetch,entries))
