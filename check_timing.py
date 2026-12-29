"""Apply Ballroom timing curves to public-domain pitch features with known endpoints."""
import argparse
import json
from pathlib import Path
import zipfile

import numpy as np

from verify_passage import compare_context, read_track, verify, normalize
from impact_trial import save_new_report, fingerprint


def curves(archive):
    if archive.suffix == ".json":
        seen = set()
        for name, entry in sorted(json.loads(archive.read_text(encoding="utf8")).items()):
            times = np.asarray(entry["performance_beats"] or [], dtype=float)[:52]
            work = name.rsplit("/", 1)[0]
            if (work not in seen and len(times) == 52 and np.all(np.diff(times)>0)
                    and 21 <= times[-1]-times[0] <= 38):
                seen.add(work)
                yield name, times - times[0]
        return
    with zipfile.ZipFile(archive) as data:
        for name in sorted(data.namelist()):
            if name.endswith(".beats"):
                with data.open(name) as handle:
                    times = np.loadtxt(handle)[:, 0]
                if len(times) >= 32 and (np.diff(times) > 0).all():
                    yield name, times - times[0]


def warp(source, times, offset):
    # Map a uniform half-second reference pulse to observed dance beat times.
    ref = np.arange(len(times)) / 2
    grid = np.arange(0, times[-1], source["hop"])
    positions = (np.interp(grid, times, ref) + offset) / source["hop"]
    values = source["tone"]
    if positions[-1] >= len(values):
        raise ValueError("Source too short for timing curve")
    tone = normalize(np.column_stack([np.interp(positions, np.arange(len(col)), col)
                                      for col in values.T]))
    return dict(tone=tone, identity="timing-control", name="timing-control", hop=source["hop"])


def test(folder, cache, asap=False):
    archive = folder/("asap.json" if asap else "beats.zip")
    items = sorted(curves(archive), key=lambda item: np.median(np.diff(item[1])))
    names = ["piano.ogg", "rag.ogg", "rossini.ogg", "vocal.ogg"]
    if asap:
        names = ["usa-band.ogg", "syne-navy.ogg", "france-navy.ogg", "strings.wav"]
    if len(items) < 32:
        raise ValueError("Insufficient timing curves")
    sources = [read_track(folder/name, cache) for name in names]
    rows = []
    for i, index in enumerate(np.linspace(0, len(items)-1, 32, dtype=int)):
        name, times = items[index]
        source = sources[i % len(sources)]
        offset = 20 + (i // len(sources)) * 15
        if asap:
            offset = 3 + (i // len(sources)) * 3
        at = offset + 10
        target = warp(source, times, offset)
        other = sources[(i+1) % len(sources)]
        # Use a fixed 30-second negative region in a different work.
        negative = dict(other, tone=other["tone"][20:170] if asap else other["tone"][100:250])
        expected = [float(times[20]), float(times[30])]
        for pool in ([target, negative], [negative]):
            result = compare_context(source, pool, at)
            best = result["candidates"][0]
            chosen = next(t for t in pool if t["identity"] == best["identity"])
            checked = verify(source, chosen, at, result)
            rows.append(dict(annotation=name, expected=expected if len(pool)==2 else None, **checked))
    return dict(archive=fingerprint(archive), available=len(items), rows=rows)



def summarize(rows):
    from statistics import median
    present = [r for r in rows if r["expected"]]
    reviews = [r for r in present if r["decision"] == "review"]
    correct = [r for r in reviews if r["target"] == "timing-control"]
    print("Present / reviewed / correct target:", len(present), len(reviews), len(correct))
    print("Absent / false reviews:", len(rows)-len(present),
          sum(not r["expected"] and r["decision"] == "review" for r in rows))
    for field in ("coarse", "refined"):
        errors = []
        overlap = 0
        for row in correct:
            a, b = row["expected"]
            x, y = row[field]
            errors.append(max(abs(a-x), abs(b-y)))
            overlap += (min(b,y)-max(a,x))/(max(b,y)-min(a,x)) >= .5
        print(field, "both within 400 ms / IoU >= .5 / median worst endpoint (s):",
              sum(e <= .400000001 for e in errors), overlap, median(errors) if errors else None)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--asap", action="store_true")
    args = parser.parse_args()
    report = test(args.folder, args.cache, args.asap)
    save_new_report(args.out, report)
    summarize(report["rows"])
