"""Local recording analysis. All timestamps are seconds from decoded sample zero."""

import hashlib
import io
import json

from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pyloudnorm as pyln
import soundfile as sf
from scipy.signal import resample_poly

from . import dsp, models

VERSION = "1.1.0"
LIMIT = 128 * 1024**2
CACHE = Path(".cache/moodify")


class InvalidAudio(ValueError):
    pass


def decode(raw):
    try:
        with sf.SoundFile(io.BytesIO(raw)) as f:
            rate = f.samplerate
            if f.channels > 2 or not 8000 <= rate <= 96000:
                raise InvalidAudio("Use mono or stereo audio at 8–96 kHz.")
            if not rate <= f.frames <= min(rate * 600, 30_000_000):
                raise InvalidAudio("Use 1–600 seconds, up to 30 million frames.")
            audio = f.read(f.frames, dtype="float32", always_2d=True)
            if (
                len(audio) != f.frames
                or not np.isfinite(audio).all()
                or abs(audio).max() > 32
            ):
                raise InvalidAudio("Incomplete or invalid sample data.")
            return audio, rate, f.format
    except (sf.LibsndfileError, RuntimeError) as exc:
        raise InvalidAudio(
            "Cannot decode recording. Try a valid WAV, FLAC or Ogg file."
        ) from exc


def levels(audio, rate):
    step = rate // 20
    waveform, rms = [], []
    for i in range(0, len(audio), step):
        part = audio[i : i + step]
        waveform.append([float(part.min()), float(part.max())])
        rms.append(float(np.sqrt(np.mean(part**2))))
    with np.errstate(divide="ignore", invalid="ignore"):
        loudness = pyln.Meter(rate).integrated_loudness(audio)
    db = 20 * np.log10(np.maximum(rms, 1e-6))
    return dict(
        waveform=waveform,
        waveform_step_s=step / rate,
        integrated_lufs=float(loudness) if np.isfinite(loudness) else None,
        peak_amplitude=float(abs(audio).max()),
        rms_dbfs_p95_minus_p05=float(np.percentile(db, 95) - np.percentile(db, 5)),
    )


def analyze(raw, *, cache=CACHE, model_dir=None, checkpoint=None, progress=lambda stage, fraction: None):
    """Return (JSON-compatible report, artifact directory, cache hit)."""
    if not raw or len(raw) > LIMIT:
        raise InvalidAudio("Expected 1 byte to 128 MiB.")
    progress("fingerprint", 0)
    digest = hashlib.sha256(raw).hexdigest()
    weights = models.identity(Path(model_dir)) if model_dir else None
    from . import isolation
    model_hash = isolation.identify(checkpoint) if checkpoint else None
    key = hashlib.sha256(json.dumps([VERSION, digest, weights, model_hash]).encode()).hexdigest()
    target = Path(cache) / key
    report = target / "analysis.json"
    if report.exists():
        progress("cached", 1)
        return json.loads(report.read_text()), target, True
    progress("decode", 0)
    audio, rate, fmt = decode(raw)
    result = dict(
        schema_version=1,
        engine_version=VERSION,
        id=key,
        sha256=digest,
        sample_rate_hz=rate,
        channels=audio.shape[1],
        format=fmt,
        duration_s=len(audio) / rate,
        model_hashes=weights,
        stems=["harmonic.wav", "percussive.wav"],
        measurements=levels(audio, rate),
        evidence=dict(
            spectrum="100 ms bins, peak Hann magnitude dB, 16 kHz mono",
            balance="Power fractions below 250 Hz, 250–2000 Hz, 2000–8000 Hz",
            rhythm="Spectral flux, constant tempo, assumed four beats per bar",
            harmony="1 s peak chroma, major/minor templates, score gap is uncalibrated",
            stems="Median harmonic/percussive masks",
            presence="MusiCNN excerpt averages, uncalibrated",
        ),
    )
    mono = audio.mean(1)
    if audio.shape[1] == 2 and np.linalg.norm(mono) < 0.01 * np.linalg.norm(
        audio[:, 0]
    ):
        mono = audio[:, 0]
        result["mono_fallback"] = "left due to phase cancellation"
    x = resample_poly(mono, dsp.RATE, rate)
    result["analysis"] = dsp.describe(x, progress)
    progress("models", 0)
    if weights and np.max(abs(x)) > 1e-5:
        try:
            result["specialist"] = models.predict(x, Path(model_dir))
        except (ImportError, RuntimeError, ValueError, OSError, KeyError) as exc:
            # Keep transient model failures out of the successful inference cache.
            key = hashlib.sha256((key + type(exc).__name__).encode()).hexdigest()
            target = Path(cache) / key
            report = target / "analysis.json"
            result["id"] = key
            result["specialist"] = None
            result["unavailable"] = "Specialist failed: " + type(exc).__name__
    else:
        result["specialist"] = None
        result["unavailable"] = (
            "Models absent or disabled" if not weights else "Silent input"
        )
    target.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=target.parent) as tmp:
        folder = Path(tmp) / "output"
        folder.mkdir()
        dsp.separate(audio, rate, folder, progress)
        if checkpoint:
            names = isolation.isolate(audio, rate, folder, Path(checkpoint), progress, model_hash)
            result["stems"].extend(names)
            result["isolation"] = {"model":"htdemucs_6s" if model_hash == isolation.SIX else "htdemucs", "sha256":model_hash, "groups":[names,result["stems"][:2]]}
        (folder / report.name).write_text(json.dumps(result, allow_nan=False))
        try:
            folder.rename(target)
        except OSError:
            if not report.exists():
                raise
    progress("complete", 1)
    return result, target, False
