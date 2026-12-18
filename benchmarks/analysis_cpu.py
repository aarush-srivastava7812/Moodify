"""Compare CPU analysis with and without local models on one authorized recording."""

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
from moodify import analyze, LIMIT

parser = argparse.ArgumentParser()
parser.add_argument("file", type=Path)
parser.add_argument("--models", type=Path)
args = parser.parse_args()
with args.file.open("rb") as stream:
    raw = stream.read(LIMIT + 1)
with TemporaryDirectory() as cache:
    for folder in ([None, args.models] if args.models else [None]):
        for repeat in range(2):
            start = perf_counter()
            result, directory, hit = analyze(raw, cache=cache, model_dir=folder)
            elapsed = perf_counter() - start
            print(
                dict(
                    seconds=round(elapsed, 3),
                    cached=hit,
                    duration=result["duration_s"],
                    specialist=result["specialist"] is not None,
                    unavailable=result.get("unavailable"),
                    bytes=sum(f.stat().st_size for f in directory.iterdir()),
                )
            )
