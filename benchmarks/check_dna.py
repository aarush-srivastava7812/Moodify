"""Audit B2 split and compare catalog instrument ranks to publisher credits locally."""

import json, re, time, os
from pathlib import Path
from collections import defaultdict
import duckdb
import numpy as np
from moodify import dna, library


def audit():
    folds = json.loads(Path("data/dna-split.json").read_text())["folds"]
    artists = defaultdict(set)
    families = defaultdict(set)
    for key, artist, title in (
        duckdb.read_parquet("data/m4a-*.parquet")
        .select("track_id,artist_name,title")
        .fetchall()
    ):
        if key not in folds:
            continue
        artist = artist.casefold().strip()
        title = re.split(r"\s+[-(\[]", (title or "").casefold())[0]
        artists[artist].add(folds[key])
        families[(artist, title)].add(folds[key])
    assert max(map(len, artists.values())) == max(map(len, families.values())) == 1
    assert sum(map(len, artists.values())) == len(artists)
    return dict(artists=len(artists), families=len(families), rows=len(folds))


def evaluate():
    root = Path(os.getenv("MOODIFY_LIBRARY", ".cache/library"))
    folder = Path(os.getenv("MOODIFY_MODELS", "data"))
    labels = json.loads(
        (folder / "mtg_jamendo_instrument-discogs-effnet-1.json").read_text()
    )["classes"]
    rows = []
    for code, item in sorted(library.inventory(root, Path("data")).items()):
        path = library.location(root, item)
        if not item.get("instruments") or not path.is_file():
            continue
        # Only exact vocabulary matches, allowing plural names and spaces.
        credited = {
            re.sub("[^a-z]", "", i.lower()) for i in item["instruments"].split(",")
        }
        truth = {k for k in labels if k in credited or k + "s" in credited}
        start = time.perf_counter()
        report = dna.contextualize(dna.predict(path.read_bytes(), folder), item)
        elapsed = time.perf_counter() - start
        top = [v["tag"] for v in report["effnet_ranks"]["instrument"][:5]]
        rows.append(
            dict(
                code=code,
                seconds=round(elapsed, 3),
                sha256=report["sha256"],
                credited=sorted(truth),
                top=top,
                hits=len(truth.intersection(top)),
                emotion_gap={
                    k: v["disagreement"] for k, v in report["emotion"]["axes"].items()
                },
            )
        )
    if not rows:
        raise RuntimeError("No locally prepared publisher recordings")
    total = sum(len(r["credited"]) for r in rows)
    return dict(
        split=audit(),
        recordings=rows,
        matched=sum(r["hits"] for r in rows),
        eligible=total,
        median_seconds=float(np.median([r["seconds"] for r in rows])),
        mean_absolute_model_difference={
            k: float(np.mean([r["emotion_gap"][k] for r in rows]))
            for k in ("valence", "arousal")
        },
    )


if __name__ == "__main__":
    result = evaluate()
    Path("data/dna-catalog-check.json").write_text(
        json.dumps(result, indent=2, allow_nan=False)
    )
    result.pop("recordings")
    print(result)
