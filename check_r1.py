"""Offline R1 smoke test plus controlled regression. No downloads."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import wave
from check_clock import check
from check_returns import check as old_check
from check_context import controls
from check_diagnostic import run, RATE


def suite(root):
    if not __debug__:
        raise ValueError("Assertions required")
    old_check()
    controls()
    for rate in (44100,48000):
        check(root,rate)
    for split in (0,1):
        folder=root/str(split)
        data=run(folder,split)
        marks=data["marks"]
        assert len(marks)==18
        for m in marks:
            with wave.open(str(folder/m["id"]),"rb") as f:
                assert f.getframerate()==RATE and 0<=m["start"]<m["end"]<=f.getnframes()
        for scaled in (False,True):
            hits=[p for r in data["rows"] if r["scaled"]==scaled for p in r["picks"]]
            assert sum(p["correct"] for p in hits)==(9 if scaled else 6)
            assert sum(p["review"] for p in hits)==(6 if scaled else 3)
            assert all(p["correct"] for p in hits if p["review"])
        print("Regression passed",split)


if __name__=="__main__":
    with TemporaryDirectory() as folder:
        suite(Path(folder))
