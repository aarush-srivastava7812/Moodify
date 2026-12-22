"""Search a local snapshot of the publisher's catalog. Only fetch from its fixed origin."""

from pathlib import Path
import json
import time
import re
from urllib.parse import quote
from uuid import uuid4
import httpx
import soundfile as sf

BASE = "https://incompetech.com/music/royalty-free/"
LICENSE = "https://creativecommons.org/licenses/by/4.0/"
FEATURED = ("USUAN1400049", "USUAN1400037", "USUAN1400011")


def refresh(root):
    rows = httpx.get(BASE + "pieces.json", timeout=30).raise_for_status().json()
    items = {}
    for row in rows:
        code = row.get("isrc") or ""
        filename = row.get("filename") or ""
        if not re.fullmatch("[A-Z0-9]{12}", code) or not re.fullmatch(
            r"[^/\\?#]+\.mp3", filename, re.I
        ):
            continue
        try:
            h, m, s = map(int, row["length"].split(":"))
        except (KeyError, ValueError, TypeError):
            continue
        duration = 3600 * h + 60 * m + s
        if 1 <= duration <= 600:
            items[code] = dict(
                id=code,
                title=row["title"],
                artist="Kevin MacLeod",
                duration_s=duration,
                instruments=row.get("instruments") or "",
                feel=row.get("feel") or "",
                publisher_bpm=row.get("bpm"),
                source=BASE + "index.html?isrc=" + code,
                license=LICENSE,
                url=BASE + "mp3-royaltyfree/" + quote(filename, safe=""),
            )
    if not items:
        raise ValueError("Empty publisher catalog")
    root.mkdir(exist_ok=True, parents=True)
    tmp = root / (uuid4().hex + ".tmp")
    tmp.write_text(json.dumps(items), encoding="utf8")
    tmp.replace(root / "catalog.json")
    return items


def read(root):
    index = root / "catalog.json"
    return json.loads(index.read_text(encoding="utf8")) if index.exists() else {}


def acquire(root, item, progress=lambda *args: None):
    code = item["id"]
    if not re.fullmatch("[A-Z0-9]{12}", code) or not item["url"].startswith(
        BASE + "mp3-royaltyfree/"
    ):
        raise ValueError("Invalid catalog entry")
    target = root / (code + ".mp3")
    if target.exists():
        return target
    tmp = root / (uuid4().hex + ".part")
    deadline = time.monotonic()+75
    try:
        with (
            httpx.stream("GET", item["url"], headers={"Range":"bytes=0-"}, timeout=15) as response,
            tmp.open("xb") as output,
        ):
            response.raise_for_status()
            total = int(response.headers.get("content-length", 0))
            for chunk in response.iter_bytes(16384):
                if time.monotonic()>deadline:
                    raise httpx.ReadTimeout("Publisher took too long")
                if output.tell() + len(chunk) > 64 * 1024**2:
                    raise ValueError("Recording exceeds the catalog limit")
                output.write(chunk)
                progress("fetch", min(1, output.tell() / total) if total else 0)
        info = sf.info(tmp)
        if (
            info.format != "MP3"
            or abs(info.duration - item["duration_s"]) > 5
            or info.frames > 30000000
        ):
            raise ValueError("Publisher recording does not match listing")
        tmp.replace(target)
        return target
    finally:
        tmp.unlink(missing_ok=True)


def inventory(root, data):
    items = read(root)
    for code, name, title, artist in (
        (
            "fishin",
            "Karissa_Hobbs_-_Lets_Go_Fishin.hq.ogg",
            "Let's Go Fishin'",
            "Karissa Hobbs",
        ),
        ("vibe", "Kevin_MacLeod_-_Vibe_Ace.hq.ogg", "Vibe Ace", "Kevin MacLeod"),
    ):
        path = data / name
        if path.is_file():
            items[code] = dict(
                id=code,
                title=title,
                artist=artist,
                duration_s=round(sf.info(path).duration, 2),
                local=path,
                source="Local recording",
                license="Local use only",
            )
    return items


def location(root, item):
    return item.get("local", root / (item["id"] + ".mp3"))


def describe(root, item, cache=None):
    available = location(root, item).is_file()
    public = {k: v for k, v in item.items() if k not in ("url", "local")}
    code = item["id"]
    public.update(
        offline=available,
        audio=f"/v1/tracks/{code}/audio" if available else item.get("url"),
        analyze=f"/v1/tracks/{code}/jobs",
    )
    for mode in ("quick", "studio"):
        marker = root / (code + "." + mode + ".json")
        if available and marker.exists():
            try:
                saved = json.loads(marker.read_text())
            except (OSError, ValueError):
                continue
            path = location(root, item)
            if not isinstance(saved, dict) or not isinstance(saved.get("report"), str):
                continue
            match = re.fullmatch(
                r"/v1/files/([0-9a-f]{64})/analysis.json", saved["report"]
            )
            if not match:
                continue
            if cache is not None:
                from moodify import cached_report

                report = cached_report(cache / match.group(1))
                if not report or bool(report["stems"]) != (mode == "studio"):
                    continue
            if saved.get("stamp") == path.stat().st_mtime_ns:
                public[mode] = saved["report"]
                if "tempo" in saved:
                    public["tempo"] = saved["tempo"]
                if mode == "studio" and "mixes" in saved:
                    public["mixes"] = saved["mixes"]
    return public


def remember(root, item, mode, report):
    root.mkdir(exist_ok=True, parents=True)
    marker = root / (item["id"] + "." + mode + ".json")
    tmp = marker.with_suffix("." + uuid4().hex + ".tmp")
    recording = report["id"]
    mixes = {}
    if "vocals.wav" in report["stems"]:
        base = f"/v1/mix/{recording}?"
        parts = report["isolation"]["groups"][0]
        mixes["karaoke"] = base + "&".join(
            name[:-4] + "=1" for name in parts if name != "vocals.wav"
        )
        mixes["vocals"] = base + "vocals=1"
        mixes["rhythm"] = base + "bass=1&drums=1"
    tmp.write_text(
        json.dumps(
            dict(
                stamp=location(root, item).stat().st_mtime_ns,
                report=f"/v1/files/{recording}/analysis.json",
                tempo=tempo_evidence(item, report["analysis"]["rhythm"]),
                mixes=mixes,
            )
        )
    )
    tmp.replace(marker)


def search(root, items, query, offline, offset, limit, cache=None):
    terms = query.casefold().split()
    matches = []
    for item in items.values():
        text = " ".join(
            str(item.get(k) or "")
            for k in (
                "id",
                "title",
                "artist",
                "instruments",
                "feel",
                "publisher_bpm",
                "source",
                "url",
            )
        ).casefold()
        if all(term in text for term in terms):
            matches.append(item)
    if offline:
        matches = [i for i in matches if location(root, i).is_file()]
    order = ("fishin", "vibe", *FEATURED)
    matches.sort(
        key=lambda i: (
            i["title"].casefold() != query.casefold(),
            order.index(i["id"]) if i["id"] in order else len(order),
            i["title"],
        )
    )
    return dict(
        total=len(matches),
        offset=offset,
        items=[describe(root, i, cache) for i in matches[offset : offset + limit]],
    )


def tempo_evidence(item, rhythm):
    """Keep measured and publisher tempos distinct even when they agree."""
    estimate = rhythm.get("bpm")
    try:
        reference = float(item.get("publisher_bpm"))
        if not 0 < reference <= 400:
            reference = None
    except (TypeError, ValueError):
        reference = None
    match = None
    if reference and estimate:
        match = "different"
        for factor, label in [(1, "same"), (0.5, "half-time"), (2, "double-time")]:
            if abs(estimate - reference * factor) <= max(2, reference * factor * 0.03):
                match = label
                break
    result = dict(estimated_bpm=estimate, publisher_bpm=reference, relation=match)
    if match == "double-time":
        beats = rhythm["beats_s"]
        offset = (
            beats.index(rhythm["downbeats_s"][0]) % 2 if rhythm["downbeats_s"] else 0
        )
        result["alternate_beats_s"] = beats[offset::2]
    return result


if __name__ == "__main__":
    import argparse
    import os
    from moodify import analyze

    parser = argparse.ArgumentParser(description="Prepare the offline Moodify library")
    parser.add_argument("--refresh", action="store_true")
    parser.add_argument("--prepare", nargs="*", default=[])
    parser.add_argument("--search", default="")
    args = parser.parse_args()
    root = Path(os.getenv("MOODIFY_LIBRARY", ".cache/library"))
    if args.refresh:
        refresh(root)
    items = inventory(root, Path("data"))
    for code in args.prepare:
        song = items[code]
        path = location(root, song)
        if not path.exists():
            path = acquire(root, song)
        result, _, hit = analyze(
            path.read_bytes(),
            cache=os.getenv("MOODIFY_CACHE", ".cache/moodify"),
            model_dir=os.getenv("MOODIFY_MODELS"),
            checkpoint=os.getenv("MOODIFY_DEMUCS"),
        )
        remember(root, song, "studio", result)
        print(code, result["duration_s"], "cached" if hit else "prepared", flush=True)
    for row in search(root, items, args.search, False, 0, 10)["items"]:
        print(row["id"], row["title"], row["duration_s"])
