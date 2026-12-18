import argparse
from pathlib import Path
from . import analyze, CACHE, LIMIT

parser = argparse.ArgumentParser()
parser.add_argument("file", type=Path)
parser.add_argument("--models", type=Path)
parser.add_argument("--cache", type=Path, default=CACHE)
parser.add_argument("--demucs", type=Path)
args = parser.parse_args()
with args.file.open("rb") as stream:
    report, folder, hit = analyze(
        stream.read(LIMIT + 1), cache=args.cache, model_dir=args.models, checkpoint=args.demucs
    )
print("Cached" if hit else "Created", folder.resolve())
print(report["duration_s"], "seconds", report["analysis"]["rhythm"]["bpm"], "BPM")
