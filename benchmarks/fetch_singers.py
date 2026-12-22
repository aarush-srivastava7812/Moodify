import httpx, concurrent.futures, pathlib

base = "https://huggingface.co/datasets/ltuncay/chime-vocalset/resolve/main/"


def fetch(name):
    p = pathlib.Path("data") / ("vs" + name[-10:])
    if p.exists():
        return
    tmp = p.with_suffix(".partial")
    for attempt in range(5):
        try:
            n = tmp.stat().st_size if tmp.exists() else 0
            with httpx.stream(
                "GET",
                base + name,
                follow_redirects=True,
                timeout=90,
                headers={"Range": f"bytes={n}-"},
            ) as r:
                r.raise_for_status()
                with tmp.open("ab" if r.status_code == 206 else "wb") as f:
                    for b in r.iter_bytes(262144):
                        f.write(b)
                assert tmp.stat().st_size == int(
                    r.headers.get("content-range", "/" + str(tmp.stat().st_size)).split(
                        "/"
                    )[-1]
                )
                tmp.replace(p)
                print(name, flush=True)
                return
        except Exception as e:
            print(type(e).__name__, flush=True)


names = [
    x["rfilename"]
    for x in httpx.get(
        "https://huggingface.co/api/datasets/ltuncay/chime-vocalset"
    ).json()["siblings"]
    if x["rfilename"].endswith(".tar")
]
with concurrent.futures.ThreadPoolExecutor(3) as pool:
    list(pool.map(fetch, names))
