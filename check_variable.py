"""Development audit. The two held-out works are excluded from cutoff selection."""
import argparse
import subprocess
import tempfile
from pathlib import Path



from impact_trial import save_new_report
from return_audit import rescale
from search_pool import read_track, shortlist
from variable_returns import retrieve

FILES = ["stars-and-stripes-forever-2017.ogg", "livery-stable-blues-1917.ogg",
         "vesti-la-giubba-1907.ogg", "navy.ogg", "marine1999.ogg", "restored.ogg",
         "piano.ogg", "strings.wav", "vocal.ogg"]


def evaluate(source, pool, at, cutoff=None):
    result = retrieve(source, pool, at, 5, cutoff)
    start = round(at / source["hop"])
    query = {key: source[key][start:start+25] for key in ("tone", "active", "attacks")}
    fixed = [(score, track["name"], pos * track["hop"]) for track in pool
             for method, score, pos, shift in shortlist(query, track) if method == "fixed"]
    result["baseline"] = max(fixed, default=None)
    result["at"] = at
    return result


def top(row):
    return row["candidates"][0]["score"] if row["candidates"] else -1


def independent_checks(folder, cache, factors):
    threshold = 0.75
    base = [read_track(folder / name, cache) for name in FILES[:3]]
    trials = []
    tempo = []
    with tempfile.TemporaryDirectory() as directory:
        for name in ("rag.ogg", "rossini.ogg"):
            path = folder / name
            source = read_track(path, cache)
            for at in range(10, 171, 20):
                trials.append(evaluate(source, base, at, threshold))
            for factor in factors:
                wav = Path(directory) / f"{name}-{factor}.wav"
                subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", str(path),
                                "-map", "0:a:0", "-af", f"atempo={factor}", "-c:a", "pcm_s16le",
                                str(wav)], check=True)
                warped = read_track(wav, None)
                for at in (10, 50, 90, 130, 170):
                    row = evaluate(source, [warped, *base], at, threshold)
                    row.update(factor=factor, expected_recording=wav.name,
                               expected_start=at/factor, expected_duration=5/factor)
                    tempo.append(row)
    return dict(fresh=trials, tempo=tempo, summary=summarize(trials, tempo))


def overlaps(row, name, start, duration):
    if name != row["expected_recording"]:
        return False
    first = row["expected_start"]
    last = first + row["expected_duration"]
    union = max(last, start + duration) - min(first, start)
    return (min(last, start + duration) - max(first, start)) / union >= 0.5


def summarize(trials, tempo):
    counts = dict(other_total=len(trials), tempo_total=len(tempo), baseline_hits=0,
                  first_hits=0, top_three_hits=0, ambiguous=0, review_hits=0,
                  review_misses=0, other_abstained=0)
    for row in trials:
        counts["other_abstained"] += row["decision"] == "abstain"
    for row in tempo:
        baseline = row["baseline"]
        if baseline:
            counts["baseline_hits"] += overlaps(row, baseline[1], baseline[2], 5)
        hits = [overlaps(row, c["recording"], c["seconds"], c["duration"])
                for c in row["candidates"]]
        correct = bool(hits and hits[0])
        counts["first_hits"] += correct
        counts["top_three_hits"] += any(hits)
        counts["ambiguous"] += row["decision"] == "ambiguous"
        if row["decision"] == "review":
            counts["review_hits" if correct else "review_misses"] += 1
    return counts


def run(folder, cache):
    tracks = [read_track(folder / name, cache) for name in FILES]
    march, jazz, opera, navy, marine, restored, piano, strings, vocal = tracks
    dev = [march, jazz, opera]
    marks = range(10, 171, 20)
    calibration = [evaluate(track, [t for t in dev if t is not track], at)
                   for track in dev for at in marks]
    cutoff = round(max(map(top, calibration)) + 0.000001, 6)
    print("development ceiling + 1e-6", cutoff, flush=True)
    tests = dict(calibration=calibration)
    for label, source, pool, times in [
        ("piano_out", piano, dev, marks), ("vocal_out", vocal, dev, marks),
        ("strings_out", strings, dev, range(10,111,20)),
        ("arrangement", strings, [vocal, *dev], range(10,111,20)),
        ("bands", march, [navy, marine, jazz, opera], marks),
        ("transfer", jazz, [restored, navy, opera], marks)]:
        rows = [evaluate(source, pool, at, cutoff) for at in times]
        tests[label] = rows
        print(label, len(rows), "old reviews", sum(bool(r["baseline"] and r["baseline"][0]>=0.6) for r in rows),
              "new reviews", sum(r["decision"] == "review" for r in rows), flush=True)

    # Warp held-out feature sequences into a separate background at known positions.
    controls = []
    for source in (piano, vocal):
        for i, width in enumerate((13, 17, 20, 25, 31, 38, 50)):
            at = 10 + 20*i
            target = dict(opera, tone=opera["tone"].copy(), active=opera["active"].copy(),
                          identity="controlled", name="controlled")
            target["tone"][300:300+width] = rescale(source["tone"][at*5:at*5+25], width)
            target["active"][300:300+width] = True
            row = retrieve(source, [target], at, 5, cutoff)
            row["expected"] = [60, width / 5]
            controls.append(row)
    tests["controlled"] = controls
    return dict(cutoff=cutoff, inventory={t["name"]: t["identity"] for t in tracks}, tests=tests)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--fresh", action="store_true")
    parser.add_argument("--between", action="store_true", help="Test 0.9 and 1.1 tempo factors with --fresh")
    args = parser.parse_args()
    if args.between and not args.fresh:
        parser.error("--between requires --fresh")
    factors = (0.9, 1.1) if args.between else (0.8, 1.25)
    save_new_report(args.out, independent_checks(args.folder, args.cache, factors) if args.fresh else run(args.folder, args.cache))
