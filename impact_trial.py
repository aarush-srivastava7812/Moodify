"""Freeze blind transition scans and score them against later listener marks."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import wave


PROBE = Path(__file__).with_name("impact_probe.py")
REPORT_VERSION = 1
DEMUXERS = {
    ".mp3": "mp3",
    ".flac": "flac",
    ".m4a": "mov",
    ".ogg": "ogg",
    ".opus": "ogg",
}


def fingerprint(path):
    with path.open("rb") as recording:
        return hashlib.file_digest(recording, "sha256").hexdigest()


def run(command):
    return subprocess.run(command, capture_output=True, encoding="utf-8", errors="replace")


def decode(source, target, ffmpeg):
    demuxer = DEMUXERS[source.suffix.lower()]
    options = ["-enable_drefs", "0"] if demuxer == "mov" else []
    result = run([
        ffmpeg, "-nostdin", "-v", "error", "-xerror",
        "-protocol_whitelist", "file", "-f", demuxer, *options, "-i", str(source),
        "-map", "0:a:0", "-c:a", "pcm_s16le", str(target),
    ])
    if result.returncode:
        raise ValueError(result.stderr.strip() or "FFmpeg could not decode the recording.")


def scan_wave(path, interior):
    command = [sys.executable, str(PROBE), str(path)]
    if interior:
        command.append("--interior")
    result = run(command)
    if result.returncode:
        raise ValueError(result.stderr.strip().splitlines()[-1] if result.stderr else "Scan failed.")
    with wave.open(str(path), "rb") as recording:
        duration = recording.getnframes() / recording.getframerate()
    return json.loads(result.stdout), duration


def scan_case(case, path, ffmpeg, scratch, interior):
    result = {"case": case, "recording": path.name, "status": "unavailable"}
    try:
        suffix = path.suffix.lower()
        if suffix != ".wav" and suffix not in DEMUXERS:
            raise ValueError("Use a local WAV, MP3, FLAC, M4A, Ogg or Opus file.")
        if path.drive.startswith("\\\\"):
            raise ValueError("Use a local recording path.")
        if not path.is_file():
            raise ValueError("The local recording is unavailable.")
        audio = path.resolve(strict=True)
        if audio.drive.startswith("\\\\"):
            raise ValueError("Use a local recording path.")
        original = audio.stat()
        result["source_sha256"] = fingerprint(audio)
        if suffix == ".wav":
            scan, duration = scan_wave(audio, interior)
        else:
            if not ffmpeg:
                raise ValueError("FFmpeg is required for this format.")
            pcm = scratch / f"{case}.wav"
            decode(audio, pcm, ffmpeg)
            scan, duration = scan_wave(pcm, interior)
        current = audio.stat()
        if (original.st_size, original.st_mtime_ns) != (current.st_size, current.st_mtime_ns):
            raise ValueError("The source changed during the scan.")
        result.update(
            status="scanned",
            duration_seconds=duration,
            analysis_frame_seconds=scan["analysis_frame_seconds"],
            transitions=scan["transitions"],
        )
        if interior:
            result["active_span_seconds"] = scan["active_span_seconds"]
    except (OSError, EOFError, wave.Error, ValueError) as error:
        result["error"] = str(error)
    return result


def save_new_report(path, report):
    # Publish a complete report in one step while refusing to replace an earlier scan.
    with tempfile.TemporaryDirectory(prefix=".moodify-report-", dir=path.parent) as directory:
        temporary = Path(directory) / "report.json"
        temporary.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        if os.name == "nt":
            temporary.rename(path)
        else:
            os.link(temporary, path)


def freeze(recordings, output, interior):
    if output.exists():
        raise ValueError(f"A report already exists at {output}. Choose a new output file.")
    if not output.parent.is_dir():
        raise ValueError("The report's parent directory must exist.")

    needs_decoder = any(path.suffix.lower() in DEMUXERS for path in recordings)
    ffmpeg = shutil.which("ffmpeg") if needs_decoder else None
    version = run([ffmpeg, "-version"]).stdout.splitlines() if ffmpeg else []
    with tempfile.TemporaryDirectory(prefix="moodify-impact-") as directory:
        scratch = Path(directory)
        cases = [
            scan_case(f"case-{index:02d}", path, ffmpeg, scratch, interior)
            for index, path in enumerate(recordings, start=1)
        ]

    report = {
        "report_version": REPORT_VERSION,
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "probe_sha256": fingerprint(PROBE),
        "ranking": {"context_seconds_per_side": 2, "candidate_limit": 5},
        "decoder": version[0] if version else None,
        "cases": cases,
    }
    if interior:
        report["ranking"]["interior"] = True
    save_new_report(output, report)
    successful = sum(case["status"] == "scanned" for case in cases)
    print(f"Saved {successful}/{len(cases)} scans to {output}")
    for case in cases:
        print(f"{case['case']}  {case['recording']}  {case['status']}")
    if successful < len(cases):
        print("See the report for the cases that could not be scanned.", file=sys.stderr)


def review(report, marks, tolerance):
    if not isinstance(report, dict) or report.get("report_version") != REPORT_VERSION:
        raise ValueError("This report version is unsupported.")
    case_ids = {case["case"] for case in report["cases"]}
    if not isinstance(marks, dict) or not marks.keys() <= case_ids:
        raise ValueError("Marks must be a JSON object keyed by case IDs from the report.")
    outcomes = []
    for case in report["cases"]:
        case_id = case["case"]
        row = {"case": case_id, "recording": case["recording"]}
        if case["status"] != "scanned":
            row.update(outcome="unavailable", error=case["error"])
        elif case_id not in marks:
            row.update(outcome="unreviewed")
        elif marks[case_id] is None:
            row.update(outcome="no_distinct_moment")
        else:
            seconds = marks[case_id]
            if (type(seconds) not in (int, float) or not 0 <= seconds <= case["duration_seconds"]):
                raise ValueError(f"{case_id} must give a time in seconds inside the recording, or null.")
            gaps = [round(abs(item["seconds"] - seconds), 9) for item in case["transitions"]]
            hit_rank = next((rank for rank, gap in enumerate(gaps, 1) if gap <= tolerance), None)
            row.update(
                outcome="hit" if hit_rank is not None else "miss",
                marked_seconds=seconds,
                nearest_gap_seconds=min(gaps) if gaps else None,
                first_hit_rank=hit_rank,
            )
        outcomes.append(row)
    return {
        "tolerance_seconds": tolerance,
        "total_cases": len(outcomes),
        "counts": {
            outcome: sum(row["outcome"] == outcome for row in outcomes)
            for outcome in ("hit", "miss", "unreviewed", "no_distinct_moment", "unavailable")
        },
        "cases": outcomes,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    scan_parser = commands.add_parser("freeze", help="Save full-recording predictions before seeing marks.")
    scan_parser.add_argument("recordings", type=Path, nargs="+")
    scan_parser.add_argument("--out", type=Path, required=True)
    scan_parser.add_argument("--interior", action="store_true",
                             help="Scan within each recording’s estimated active span.")
    review_parser = commands.add_parser("review", help="Score a saved report without rescanning.")
    review_parser.add_argument("report", type=Path)
    review_parser.add_argument("marks", type=Path, help="JSON object with seconds or null for each reviewed case.")
    review_parser.add_argument("--tolerance", type=float, default=3, metavar="SECONDS")
    args = parser.parse_args()
    try:
        if args.command == "freeze":
            freeze(args.recordings, args.out, args.interior)
        else:
            if not math.isfinite(args.tolerance) or args.tolerance < 0:
                raise ValueError("Tolerance must be finite and nonnegative.")
            report = json.loads(args.report.read_text(encoding="utf-8-sig"))
            marks = json.loads(args.marks.read_text(encoding="utf-8-sig"))
            print(json.dumps(review(report, marks, args.tolerance), indent=2, allow_nan=False))
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
