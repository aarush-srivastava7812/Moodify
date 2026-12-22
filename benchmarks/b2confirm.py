import json, os, sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from moodify import library

groups = json.loads(Path("benchmarks/b2split.json").read_text())
key = sys.argv[1]
items = library.read(Path(os.environ["MOODIFY_LIBRARY"]))
manifest = {code: items[code] for code in groups[key]}
root = Path("data") / key
root.mkdir(exist_ok=True)
(root / "catalog.json").write_text(json.dumps(manifest))


def get(k):
    try:
        library.acquire(root, items[k])
        print(k, flush=True)
    except Exception as e:
        print(type(e).__name__, flush=True)


with ThreadPoolExecutor(3) as pool:
    list(pool.map(get, manifest))
