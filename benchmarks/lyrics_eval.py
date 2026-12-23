"""Score one minute from the first annotated line. No transcripts are persisted."""

import json, re, sys
from pathlib import Path
import soundfile as sf
from scipy.signal import resample_poly
from moodify.lyrics import transcribe

root = Path("data/b3")


def tokens(s):
    return re.findall(r"[^\W_]+", s.casefold())


def edit(a, b):
    row = list(range(len(b) + 1))
    for i, x in enumerate(a):
        nxt = [i + 1]
        for j, y in enumerate(b):
            nxt.append(min(row[j + 1] + 1, nxt[j] + 1, row[j] + (x != y)))
        row = nxt
    return row[-1]


def evaluate():
    out = []
    model = sys.argv[1] if len(sys.argv) > 1 else "tiny"
    for lang in ["en", "es", "fr", "de"]:
        rows = [
            r
            for r in map(
                json.loads, (root / "jam.jsonl").read_text(encoding="utf8").splitlines()
            )
            if r["language"] == lang
        ]
        for i, r in enumerate(rows[:5]):
            lines = r["lines"]
            a, s = sf.read(
                root / (lang + str(i) + ".mp3"), always_2d=True, dtype="float32"
            )
            start = max(0, lines[0]["start"] - 1)
            end = min(start + 60, len(a) / s)
            x = resample_poly(a[int(start * s) : int(end * s)].mean(1), 16000, s)
            result = transcribe(x, Path("data/whisper-" + model), [])
            ref = tokens(
                " ".join(l["text"] for l in lines if start <= l["start"] < end)
            )
            pred = tokens(" ".join(w["text"] for w in result.get("words", [])))
            out.append(
                dict(
                    id=r["name"],
                    lang=lang,
                    detected=result.get("language"),
                    words=len(ref),
                    errors=edit(ref, pred),
                )
            )
            (root / ("wer-" + model + ".json")).write_text(json.dumps(out))
            print(lang, i, len(ref), edit(ref, pred), flush=True)


if __name__ == "__main__":
    evaluate()
