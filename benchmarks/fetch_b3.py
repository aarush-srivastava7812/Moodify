import httpx, pathlib, concurrent.futures

root = pathlib.Path("data/b3")
root.mkdir(exist_ok=True)


def fetch(row):
    name, repo, path = row
    dest = root / name
    if dest.exists():
        return
    with httpx.stream(
        "GET",
        (
            "https://huggingface.co/datasets/" + repo + "/resolve/main/" + path
            if repo
            else path
        ),
        timeout=90,
        follow_redirects=True,
    ) as r:
        r.raise_for_status()
        with dest.with_suffix(".part").open("wb") as out:
            for chunk in r.iter_bytes(262144):
                out.write(chunk)
        dest.with_suffix(".part").replace(dest)
        print(name, flush=True)


if __name__ == "__main__":
    jobs = [
        (
            "salami.zip",
            None,
            "https://codeload.github.com/DDMAL/salami-data-public/zip/refs/heads/master",
        ),
        ("jam.jsonl", "jamendolyrics/jam-alt", "metadata.jsonl"),
        ("saraga.parquet", "DevPanda004/saraga", "data/train-00000-of-00001.parquet"),
        ("clean.parquet", "DevPanda004/saraga", "data/clean-00000-of-00001.parquet"),
        (
            "salami.parquet",
            "taufiqsyed/salami_data_cleaned_full",
            "data/test-00000-of-00007.parquet",
        ),
    ]
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        list(pool.map(fetch, jobs))
