import json, numpy as np
from pathlib import Path

rows = sum(
    [
        json.loads(Path("data/deam-check" + suffix + ".json").read_text())
        for suffix in ("", "-1", "-2")
    ],
    [],
)
assert len({r["id"] for r in rows}) == 96
fits = {}
for axis in ("valence", "arousal"):
    truth = np.array([r["truth"]["static"][axis + "_mean"] for r in rows])
    pred = np.array([r["pred"][axis]["estimate"] for r in rows])
    fit = np.polyfit(pred[:32], truth[:32], 1)
    fits[axis] = fit.tolist()
    for name, x in [
        ("midpoint", np.full(len(rows), 5)),
        ("mean", pred),
        ("linear", np.clip(np.polyval(fit, pred), 1, 9)),
        (
            "emomusic",
            np.array([r["pred"][axis]["comparison"]["emomusic"] for r in rows]),
        ),
    ]:
        print(
            axis,
            name,
            round(abs(x[32:] - truth[32:]).mean(), 3),
            (
                round(np.corrcoef(x[32:], truth[32:])[0, 1], 3)
                if name != "midpoint"
                else "-"
            ),
        )

Path("data/emotion-scale.json").write_text(json.dumps(fits))
