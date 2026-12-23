from fetch_b3 import *
import json

repo = "neerajaabhyankar/hindustani-raag-small"
rows = [
    r["rfilename"]
    for r in httpx.get("https://huggingface.co/api/datasets/" + repo).json()["siblings"]
    if r["rfilename"].endswith("_chunk0.mp3")
]
jobs = []
for label in ["Shankara", "AheerBhairav", "Bihag", "Dhani", "Malkauns", "Durga"]:
    for i, path in enumerate([r for r in rows if r.startswith(label + "/")]):
        jobs.append((label + str(i) + ".mp3", repo, path))
(root / "ragas.json").write_text(json.dumps(jobs))
with concurrent.futures.ThreadPoolExecutor(3) as pool:
    list(pool.map(fetch, jobs))
