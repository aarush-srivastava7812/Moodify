"""Run from the checkout with PYTHONPATH=src. Bind only to loopback."""

import logging
import os
from pathlib import Path
from threading import BoundedSemaphore, Lock, Event
from uuid import uuid4

from fastapi import BackgroundTasks, FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from starlette.middleware.trustedhost import TrustedHostMiddleware

from moodify.isolation import FILES, EXTRA
from moodify import analyze, InvalidAudio, LIMIT, CACHE, library
from fastapi import Query
from typing import Literal
import httpx

root = Path(os.getenv("MOODIFY_LIBRARY", ".cache/library"))
tracks = library.inventory(root, Path("data"))

app = FastAPI(title="Moodify local analysis")
app.add_middleware(
    TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1", "testserver"]
)
cache = Path(os.getenv("MOODIFY_CACHE", CACHE))
models = Path(os.environ["MOODIFY_MODELS"]) if os.getenv("MOODIFY_MODELS") else None
jobs = {}
slots = {key: BoundedSemaphore(1) for key in ("quick", "studio")}
job_lock = Lock()
pending = {}
fetch_locks = {code: Lock() for code in tracks}


class Cancelled(Exception):
    pass


def schedule(tasks, raw, mode, item=None):
    with job_lock:
        job = uuid4().hex
        if len(jobs) >= 100:
            oldest = next(
                k
                for k, v in jobs.items()
                if v["status"] in ("complete", "failed", "cancelled")
            )
            jobs.pop(oldest)
        pending[job] = Event()
        jobs[job] = dict(status="queued", mode=mode)
        tasks.add_task(process, job, raw, mode, item)
        return dict(job=job)


def process(job, raw, mode="studio", track=None):
    def update(stage, fraction):
        if pending[job].is_set():
            raise Cancelled()
        jobs[job] = dict(status="running", stage=stage, stage_fraction=fraction)

    try:
        if track:
            path = library.location(root, track)
            if not path.exists():
                update("fetch", 0)
                with fetch_locks.setdefault(track["id"], Lock()):
                    update("fetch", 0)
                    path = library.acquire(root, track, update)
            raw = path.read_bytes()
        report, _, hit = analyze(
            raw,
            quick=mode == "quick",
            cache=cache,
            model_dir=models,
            progress=update,
            checkpoint=os.getenv("MOODIFY_DEMUCS"),
        )
        if track:
            library.remember(root, track, mode, report)
        jobs[job] = dict(
            status="complete",
            mode=mode,
            track=library.describe(root, track, cache) if track else None,
            cached=hit,
            recording=report["id"],
            export=f"/v1/files/{report['id']}/analysis.json",
        )
    except Cancelled:
        jobs[job] = dict(status="cancelled", mode=mode)
    except httpx.HTTPError:
        jobs[job] = dict(
            status="failed",
            error="Publisher unavailable. Try an offline track or retry later.",
        )
    except InvalidAudio as exc:
        jobs[job] = dict(status="failed", error=str(exc))
    except Exception:
        logging.exception("Analysis failed")
        jobs[job] = dict(
            status="failed",
            error="Analysis failed. Check local model files and cache space.",
        )
    finally:
        with job_lock:
            pending.pop(job, None)
        slots[mode].release()


@app.post("/v1/jobs", status_code=202)
async def submit(
    request: Request,
    tasks: BackgroundTasks,
    mode: Literal["quick", "studio"] = "studio",
):
    if request.headers.get("content-type") != "application/octet-stream":
        raise HTTPException(415, "Send raw audio as application/octet-stream.")
    if not slots[mode].acquire(blocking=False):
        raise HTTPException(429, "Analysis busy. Retry when the current job finishes.")
    try:
        raw = bytearray()
        async for chunk in request.stream():
            if len(raw) + len(chunk) > LIMIT:
                raise HTTPException(413, "Maximum upload is 128 MiB.")
            raw.extend(chunk)
        return schedule(tasks, raw, mode)
    except BaseException:
        slots[mode].release()
        raise


@app.get("/v1/jobs/{job}")
def status(job: str):
    state = jobs.get(job)
    if not state:
        raise HTTPException(404, "Unknown or expired job.")
    return state


@app.delete("/v1/jobs/{job}")
def cancel(job: str):
    with job_lock:
        if job not in jobs:
            raise HTTPException(404, "Unknown or expired job.")
        if job in pending and jobs[job]["status"] in ("queued", "running"):
            pending[job].set()
            return {"status": "cancelling"}
        return jobs[job]


@app.get("/v1/ready")
def ready():
    items = []
    for track in tracks.values():
        if not (root / (track["id"] + ".studio.json")).exists():
            continue
        entry = library.describe(root, track, cache)
        if "studio" in entry:
            entry["session"] = "/v1/session/" + track["id"]
            items.append(entry)
    items.sort(key=lambda row: (row["id"] != "fishin", row["title"]))
    return {"total": len(items), "items": items}


@app.get("/v1/session/{code}")
def session(code: str):
    import json

    entry = library.describe(root, lookup(code), cache)
    link = entry.get("studio") or entry.get("quick")
    if not link:
        return {"status": "unprepared", "track": entry}
    folder = cache / link.split("/")[3]
    report = json.loads((folder / "analysis.json").read_text())
    return dict(
        status="ready",
        mode="studio" if report["stems"] else "quick",
        track=entry,
        report=report,
        parts={name: link.replace("analysis.json", name) for name in report["stems"]},
    )


@app.get("/v1/files/{recording}/{name}")
def artifact(recording: str, name: str):
    if len(recording) != 64 or any(c not in "0123456789abcdef" for c in recording):
        raise HTTPException(404)
    if name not in {*FILES, *EXTRA, "analysis.json", "harmonic.wav", "percussive.wav"}:
        raise HTTPException(404)
    path = cache / recording / name
    if not path.is_file():
        raise HTTPException(404)
    return FileResponse(path)


# Local explorer. Expose only the explicitly configured sample and bundled assets.
from fastapi.staticfiles import StaticFiles

web = Path(__file__).resolve().parents[1] / "apps" / "web"


@app.get("/v1/tracks")
def catalog(
    q: str = Query("", max_length=300),
    offline: bool = False,
    offset: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
):
    return library.search(root, tracks, q, offline, offset, limit, cache)


def lookup(code):
    if code not in tracks:
        raise HTTPException(404, "Unknown track")
    return tracks[code]


@app.get("/v1/tracks/{code}")
def details(code: str):
    return library.describe(root, lookup(code), cache)


@app.get("/v1/tracks/{code}/audio")
def recording(code: str):
    path = library.location(root, lookup(code))
    if not path.exists():
        raise HTTPException(
            404, "Choose this track for analysis to cache its audio first."
        )
    return FileResponse(
        path, media_type="audio/ogg" if path.suffix == ".ogg" else "audio/mpeg"
    )


@app.post("/v1/tracks/{code}/jobs", status_code=202)
def select(
    code: str, tasks: BackgroundTasks, mode: Literal["quick", "studio"] = "quick"
):
    item = lookup(code)
    if not slots[mode].acquire(blocking=False):
        raise HTTPException(429, "Analysis busy. Retry shortly.")
    return schedule(tasks, None, mode, item)


@app.get("/v1/mix/{recording}")
def mix(recording: str, request: Request):
    import math
    import re
    from api.mix import render

    if not re.fullmatch("[0-9a-f]{64}", recording):
        raise HTTPException(404)
    available = {"harmonic", "percussive", *(name[:-4] for name in FILES + EXTRA)}
    levels = {}
    for part, value in request.query_params.multi_items():
        try:
            gain = float(value)
        except ValueError:
            raise HTTPException(422, "Use numeric levels from 0 to 1.5")
        if part not in available or not math.isfinite(gain) or not 0 <= gain <= 1.5:
            raise HTTPException(422, "Invalid part or level")
        levels[part] = gain
    if levels.keys() & {"harmonic", "percussive"} and levels.keys() - {
        "harmonic",
        "percussive",
    }:
        raise HTTPException(422, "Use one separation method per mix")
    return render(cache / recording, levels, request.headers.get("range"))


@app.get("/sample")
def sample():
    path = os.getenv("MOODIFY_SAMPLE")
    if not path or not Path(path).is_file():
        raise HTTPException(404, "No sample configured")
    return FileResponse(path)


@app.get("/fonts/{name}")
def font(name: str):
    if name not in {"sans.woff2", "serif.woff2"}:
        raise HTTPException(404)
    return FileResponse(web / "site" / name)


from moodify.schema import Report
from pydantic import BaseModel, Field


@app.get("/v1/schema")
def schema():
    return Report.model_json_schema()


class Vote(BaseModel):
    recording: str = Field(pattern="^[0-9a-f]{64}$")
    topic: Literal["separation", "rhythm", "discovery", "harmony", "art"]
    helpful: bool
    second: float = Field(ge=0, le=600)


@app.post("/v1/feedback", status_code=201)
def feedback(vote: Vote):
    if not (cache / vote.recording / "analysis.json").is_file():
        raise HTTPException(404, "Unknown analysis")
    directory = cache.parent / (cache.name + "-feedback")
    directory.mkdir(exist_ok=True, parents=True)
    (directory / (uuid4().hex + ".json")).write_text(vote.model_dump_json())
    return {"saved": True}


def song_dna(raw, track=None, vocal=False):
    from moodify import dna

    if not models or not (models / "dna.json").is_file():
        raise HTTPException(503, "Local Song DNA weights unavailable")
    if not slots_dna.acquire(blocking=False):
        raise HTTPException(429, "Song DNA is busy")
    try:
        if vocal:
            return dna.vocal_excerpt(raw, models)
        return dna.contextualize(dna.predict(raw, models), track)
    except InvalidAudio as exc:
        raise HTTPException(422, str(exc)) from exc
    except (ImportError, OSError, RuntimeError, ValueError, KeyError) as exc:
        raise HTTPException(503, "Song DNA inference unavailable") from exc
    finally:
        slots_dna.release()


slots_dna = BoundedSemaphore(1)


@app.get("/v1/dna/{code}")
def track_dna(code: str):
    path = library.location(root, lookup(code))
    if not path.is_file():
        raise HTTPException(409, "Prepare this track first")
    if path.stat().st_size > LIMIT:
        raise HTTPException(413)
    return song_dna(path.read_bytes(), lookup(code))


async def read_audio(request: Request, vocal: bool = False):

    raw = bytearray()
    async for block in request.stream():
        if len(raw) + len(block) > (4 * 1024**2 if vocal else LIMIT):
            raise HTTPException(413)
        raw.extend(block)
    return bytes(raw)


async def upload_analysis(request: Request, vocal: bool):
    from starlette.concurrency import run_in_threadpool

    return await run_in_threadpool(
        song_dna, await read_audio(request, vocal), None, vocal
    )


def journey_report(raw, lyrics):
    from moodify import journey
    from moodify.lyrics import transcribe

    if not slots_dna.acquire(blocking=False):
        raise HTTPException(429, "Analysis busy")
    try:
        result, x = journey.analyze(raw, models)
        result["lyrics"] = (
            transcribe(
                x, models / "whisper-tiny" if models else None, result["windows"]
            )
            if lyrics
            else {"status": "disabled"}
        )
        return result
    except InvalidAudio as exc:
        raise HTTPException(422, str(exc)) from exc
    except (ImportError, RuntimeError, ValueError, OSError, KeyError) as exc:
        raise HTTPException(503, "Journey analysis unavailable") from exc
    finally:
        slots_dna.release()


@app.post("/v1/journey")
async def upload_journey(request: Request, lyrics: bool = False):
    from starlette.concurrency import run_in_threadpool

    return await run_in_threadpool(journey_report, await read_audio(request), lyrics)


@app.get("/v1/journey/{code}")
def track_journey(code: str, lyrics: bool = False):
    path = library.location(root, lookup(code))
    if not path.is_file():
        raise HTTPException(409, "Prepare this track first")
    if path.stat().st_size > LIMIT:
        raise HTTPException(413)
    result = journey_report(path.read_bytes(), lyrics)
    item = lookup(code)
    result["publisher"] = {
        k: item[k] for k in ("instruments", "source", "title", "artist") if item.get(k)
    }
    return result


@app.post("/v1/dna")
async def audio_dna(request: Request):
    return await upload_analysis(request, False)


@app.post("/v1/vocal-technique")
async def vocal_technique(request: Request):
    return await upload_analysis(request, True)


class Correction(BaseModel):
    sha256: str = Field(pattern="^[0-9a-f]{64}$")
    group: Literal[
        "genre",
        "subgenre",
        "instrumentation",
        "vocal_style",
        "delivery",
        "production",
        "mood",
        "atmosphere",
        "emotion_cues",
        "emotion",
    ]
    label: str = Field(min_length=1, max_length=80, pattern=r"^\S[^\r\n]*$")
    action: Literal["agree", "reject", "missing"]
    version: int = Field(ge=1, le=100)


@app.post("/v1/dna/corrections", status_code=201)
def correct_dna(item: Correction):
    directory = cache.parent / (cache.name + "-dna-corrections") / item.sha256
    directory.mkdir(parents=True, exist_ok=True)
    key = uuid4().hex
    temp = directory / (key + ".tmp")
    temp.write_text(item.model_dump_json(), encoding="utf8")
    temp.replace(directory / (key + ".json"))
    return {"saved": True, "id": key}


@app.get("/v1/dna/corrections/{digest}")
def dna_history(digest: str):
    import json

    if len(digest) != 64 or any(ch not in "0123456789abcdef" for ch in digest):
        raise HTTPException(404)
    directory = cache.parent / (cache.name + "-dna-corrections") / digest
    return [
        json.loads(p.read_text(encoding="utf8"))
        for p in sorted(directory.glob("*.json"), key=lambda f: f.stat().st_mtime_ns)
    ]


app.mount("/", StaticFiles(directory=web / "explorer", html=True), name="explorer")
