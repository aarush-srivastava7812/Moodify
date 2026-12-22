import csv, io, json, zipfile, collections
from pathlib import Path
import numpy as np
from sklearn.model_selection import GroupShuffleSplit

root = Path("data")
d = json.loads((root / "openmic-features.json").read_text())
model = json.loads((root / "instrument-ranker.json").read_text())
labels = model["labels"]
z = zipfile.ZipFile(root / "fma_metadata.zip")
f = csv.reader(io.TextIOWrapper(z.open("fma_metadata/tracks.csv"), encoding="utf8"))
meta = {int(r[0]): (r[21], r[40] or "unspecified") for r in f if r[0].isdigit()}
keys = [k for k in sorted(d) if int(k.split("_")[0]) in meta]
artists, genres = map(np.array, zip(*(meta[int(k.split("_")[0])] for k in keys)))
X = np.array([d[k]["scores"] for k in keys])
T = np.array([[l in d[k]["truth"] for l in labels] for k in keys])
dev, test = next(
    GroupShuffleSplit(n_splits=1, test_size=0.35, random_state=819).split(
        X, groups=artists
    )
)
assert not set(artists[dev]) & set(artists[test])
correction = np.log(X + 0.001) @ np.array(model["w"]).T + model["b"]


def hits(p):
    return np.take_along_axis(T, np.argsort(-(X + p * correction))[:, :5], axis=1).sum(
        1
    )


print(
    len(keys),
    len(set(artists)),
    collections.Counter(genres),
    int(T.sum()),
    sum(len(d[k]["truth"]) for k in keys),
)
print(
    "development",
    [(p, int(hits(p)[dev].sum())) for p in [0, 0.25, 0.5, 0.75, 1]],
    T[dev].sum(),
)
if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        p = float(sys.argv[1])
        print(
            "test",
            len(test),
            len(set(artists[test])),
            hits(0)[test].sum(),
            hits(1)[test].sum(),
            hits(p)[test].sum(),
            T[test].sum(),
        )
        for g in sorted(set(genres[test])):
            idx = test[genres[test] == g]
            print(g, len(idx), hits(0)[idx].sum(), hits(p)[idx].sum(), T[idx].sum())
