import json
from pathlib import Path

from verify_passage import read_track, verify


def replay(folder, cache):
    tracks = {}
    for name in ("independent", "distractors", "context-dev2", "grace40"):
        for row in json.loads((folder / (name + ".json")).read_text()):
            result = row["context"]
            pair = [row["source"], result["candidates"][0]["recording"]]
            for filename in pair:
                if filename not in tracks:
                    tracks[filename] = read_track(folder / filename, cache)
            verified = verify(tracks[pair[0]], tracks[pair[1]], result["at"], result)
            yield dict(group=name, expected=row["expected"], **verified)


if __name__ == "__main__":
    import sys
    from impact_trial import save_new_report
    save_new_report(Path(sys.argv[1]), list(replay(Path("."), Path("features"))))
