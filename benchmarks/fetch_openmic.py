from concurrent.futures import ThreadPoolExecutor
import httpx
from pathlib import Path


def get(split):
    path = Path("data") / ("openmic-" + split + ".parquet")
    url = (
        "https://huggingface.co/datasets/CPJKU/openmic/resolve/main/data/shard_"
        + split
        + "_0.parquet"
    )
    total = {"train": 1785331179, "test": 609383326}[split]
    for attempt in range(5):
        n = path.stat().st_size if path.exists() else 0
        if n == total:
            return
        try:
            with httpx.stream(
                "GET",
                url,
                headers={"Range": f"bytes={n}-"},
                follow_redirects=True,
                timeout=100,
            ) as r:
                r.raise_for_status()
                assert r.status_code == 206
                with path.open("ab") as f:
                    for chunk in r.iter_bytes(262144):
                        f.write(chunk)
        except httpx.HTTPError as e:
            print(type(e).__name__, flush=True)
    assert path.stat().st_size == total


with ThreadPoolExecutor(2) as pool:
    list(pool.map(get, ["train", "test"]))
