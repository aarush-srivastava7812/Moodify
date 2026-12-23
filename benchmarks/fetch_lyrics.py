from fetch_b3 import *
import json

jobs = []
for lang in ["en", "es", "fr", "de"]:
    rows = [
        json.loads(l)
        for l in open(root / "jam.jsonl", encoding="utf8")
        if json.loads(l)["language"] == lang
    ]
    print(lang, len(rows), flush=True)
    for i, r in enumerate(rows[:5]):
        jobs.append((lang + str(i) + ".mp3", "jamendolyrics/jam-alt", r["file_name"]))
with concurrent.futures.ThreadPoolExecutor(3) as pool:
    list(pool.map(fetch, jobs))
