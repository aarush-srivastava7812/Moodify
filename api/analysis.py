"""Run from the checkout with PYTHONPATH=src. Bind only to loopback."""

import logging
import os
from pathlib import Path
from threading import BoundedSemaphore
from uuid import uuid4

from fastapi import BackgroundTasks, FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from starlette.middleware.trustedhost import TrustedHostMiddleware

from moodify.isolation import FILES, EXTRA
from moodify import analyze, InvalidAudio, LIMIT, CACHE

app = FastAPI(title="Moodify local analysis")
app.add_middleware(
    TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1", "testserver"]
)
cache = Path(os.getenv("MOODIFY_CACHE", CACHE))
models = Path(os.environ["MOODIFY_MODELS"]) if os.getenv("MOODIFY_MODELS") else None
jobs = {}
slot = BoundedSemaphore(1)


def process(job, raw):
    def update(stage, fraction):
        jobs[job] = dict(status="running", stage=stage, stage_fraction=fraction)

    try:
        report, _, hit = analyze(raw, cache=cache, model_dir=models, progress=update, checkpoint=os.getenv("MOODIFY_DEMUCS"))
        jobs[job] = dict(
            status="complete",
            cached=hit,
            recording=report["id"],
            export=f"/v1/files/{report['id']}/analysis.json",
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
        slot.release()


@app.post("/v1/jobs", status_code=202)
async def submit(request: Request, tasks: BackgroundTasks):
    if request.headers.get("content-type") != "application/octet-stream":
        raise HTTPException(415, "Send raw audio as application/octet-stream.")
    if not slot.acquire(blocking=False):
        raise HTTPException(429, "Analysis busy. Retry when the current job finishes.")
    try:
        raw = bytearray()
        async for chunk in request.stream():
            if len(raw) + len(chunk) > LIMIT:
                raise HTTPException(413, "Maximum upload is 128 MiB.")
            raw.extend(chunk)
        job = uuid4().hex
        if len(jobs) >= 100:
            jobs.pop(next(iter(jobs)))
        jobs[job] = dict(status="queued")
        tasks.add_task(process, job, raw)
        return dict(job=job)
    except BaseException:
        slot.release()
        raise


@app.get("/v1/jobs/{job}")
def status(job: str):
    state = jobs.get(job)
    if not state:
        raise HTTPException(404, "Unknown or expired job.")
    return state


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
