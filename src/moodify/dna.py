"""Optional local Music4All tag predictions, independent of B1 report caches."""

import hashlib
import json

import numpy as np
from scipy.signal import resample_poly
from scipy.special import expit

from . import decode, InvalidAudio
from .models import patches, FILES
from .effnet import compare
from functools import lru_cache

EMOTION = {
    "deam": "beb5eeb0909266eeb78b8d6bb1323b10829cf2fe55e3c01a13fa1846fa98b371",
    "emomusic": "fcfb486510213b35e0a691975325f58170f648ad4a02d749bce790da13ded43b",
}


@lru_cache(maxsize=2)
def emotion_head(path, digest):
    import openvino as ov

    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError("Unexpected emotion weights")
    core = ov.Core()
    return core.compile_model(str(path), "CPU", {"INFERENCE_PRECISION_HINT": "f32"})


def emotions(vectors, folder):
    values = {}
    unavailable = []
    for name, digest in EMOTION.items():
        path = folder / (name + "-msd-musicnn-2.pb")
        try:
            out = emotion_head(path, digest)([vectors])[0].copy()
            if out.shape != (len(vectors), 2) or not np.isfinite(out).all():
                raise ValueError("Bad regression output")
            values[name] = out.mean(axis=0)
        except (OSError, ImportError, RuntimeError, ValueError):
            unavailable.append(name)
    scales = {}
    if len(values) == 2 and (folder / "emotion-scale.json").is_file():
        scales = json.loads((folder / "emotion-scale.json").read_text())
    axes = {}
    for i, axis in enumerate(("valence", "arousal")):
        if values:
            estimates = {name: float(v[i]) for name, v in values.items()}
            scores = list(estimates.values())
            raw = float(np.mean(scores))
            value = np.polyval(scales[axis], raw) if axis in scales else raw
            axes[axis] = dict(
                raw_mean=raw,
                calibrated=axis in scales,
                estimate=float(np.clip(value, 1, 9)),
                comparison=estimates,
                disagreement=float(np.ptp(scores)) if len(scores) > 1 else None,
            )
    return dict(
        axes=axes,
        scale=[1, 9],
        unavailable=unavailable,
        interpretation="Perceived positivity and activation. Model spread is not a confidence interval.",
    )


@lru_cache(maxsize=1)
def encoder_session(encoder, digest):
    import onnxruntime as ort

    if hashlib.sha256(encoder.read_bytes()).hexdigest() != digest:
        raise RuntimeError("Incompatible DNA encoder")
    return ort.InferenceSession(str(encoder), providers=["CPUExecutionProvider"])


def score(profile, model):
    x = np.asarray(profile, dtype=float)
    if x.shape != (50,) or not np.isfinite(x).all() or x.min() < 0 or not x.any():
        raise ValueError("Invalid MusicNN profile")
    views = [v / np.linalg.norm(v) for v in (x, np.sqrt(x))]
    groups = {}
    for tag, head in model["heads"].items():
        logits = [
            w[0] + np.dot(w[1:], v) for w, v in zip(head["views"], views, strict=True)
        ]
        fusion = head["fusion"]
        p = float(expit(fusion[0] + np.dot(logits, fusion[1:])))
        groups.setdefault(head["group"], []).append(
            dict(
                tag=tag,
                probability=p,
                status=(
                    "research_only"
                    if not head.get("supported")
                    else "candidate" if p >= head["threshold"] else "below_threshold"
                ),
                threshold=head.get("threshold"),
                training_prior=head["prior"],
                lift=p / head["prior"],
                comparison=dict(zip(("normalized", "sqrt"), expit(logits).tolist())),
            )
        )
    for rows in groups.values():
        rows.sort(key=lambda r: -r["probability"])
    return dict(
        groups=groups,
        split=model["split"],
        version=model["version"],
        interpretation="Estimated Music4All tag frequency. Tags can overlap. "
        "Style and emotion cues are indirect. Low scores do not imply absence.",
    )


@lru_cache(maxsize=5)
def binary_head(path):
    import openvino as ov

    core = ov.Core()
    graph = core.read_model(str(path))
    model = ov.Model([graph.output("model/Sigmoid:0")], graph.get_parameters())
    model.reshape([-1, 187, 96])
    return core.compile_model(model, "CPU", {"INFERENCE_PRECISION_HINT": "f32"})


def specialists(frames, folder):
    scores = {}
    for name, label in (
        ("voice_instrumental", "voice"),
        ("mood_happy", "happy"),
        ("mood_relaxed", "relaxed"),
        ("mood_sad", "sad"),
        ("mood_party", "party"),
    ):
        path = folder / (name + "-musicnn-msd-2.pb")
        try:
            idx = json.loads(path.with_suffix(".json").read_text())["classes"].index(
                label
            )
            values = binary_head(path)([frames])[0][:, idx].copy()
            if len(values) == len(frames) and np.isfinite(values).all():
                scores[label] = float(values.mean())
        except (ImportError, OSError, RuntimeError, KeyError, IndexError, ValueError):
            continue
    return scores


def contextualize(result, track=None):
    import re

    track = track or {}
    credits = track.get("instruments") or ""
    result["publisher"] = {
        k: track[k]
        for k in ("instruments", "feel", "source", "artist", "title")
        if track.get(k)
    }
    result["experimental"] = True
    result["specialist_interpretation"] = (
        "Uncalibrated classifier scores. Voice measures presence, not delivery."
    )
    result["ranking_interpretation"] = (
        "Discogs and Jamendo ranks plus OpenMIC clip estimates where available. A high rank alone does not establish presence."
    )
    for key, rows in result.get("effnet_ranks", {}).items():
        if key == "incomplete":
            continue
        for row in rows:
            row["status"] = "research_only"
            if key in ("instrument", "openmic") and credits:
                terms = {
                    re.sub("[^a-z]", "", term.casefold()) for term in credits.split(",")
                }
                row["publisher_match"] = (
                    row["tag"] in terms or row["tag"] + "s" in terms
                )
    voice = result["specialists"].get("voice")
    for group, rows in result["groups"].items():
        for row in rows:
            if row["status"] != "candidate":
                continue
            if group in ("delivery", "vocal_style") and (voice is None or voice < 0.5):
                row["status"] = "unconfirmed_voice"
            if group == "instrumentation":
                if row["tag"] == "instrumental":
                    if voice is not None and voice >= 0.5:
                        row["status"] = "voice_disagreement"
                elif credits and not re.search(
                    r"\b" + re.escape(row["tag"]) + r"s?\b", credits, re.I
                ):
                    row["status"] = "unlisted_in_credits"
    return result


def predict(raw, folder):
    model = json.loads((folder / "dna.json").read_text())
    encoder = folder / FILES[0]
    if model["version"] != 2:
        raise RuntimeError("Incompatible DNA model")
    audio, rate, _ = decode(raw)
    mono = audio.mean(axis=1)
    if np.max(abs(mono)) <= 1e-5:
        mono = audio[:, 0]
    if np.max(abs(mono)) <= 1e-5 or len(mono) < 3 * rate:
        raise InvalidAudio("Song DNA needs at least three seconds of audible music.")
    frames = patches(resample_poly(mono, 16000, rate))
    session = encoder_session(encoder, model["encoder"])
    tags, vectors = session.run(
        ["activations", "embeddings"], {"melspectrogram": frames}
    )
    result = score(tags.mean(axis=0), model)
    result["model_id"] = hashlib.sha256((folder / "dna.json").read_bytes()).hexdigest()
    size = 188 * 256
    duration = len(mono) / rate
    starts = (
        np.linspace(0, max(0, round(duration * 16000) - size), len(tags), dtype=int)
        / 16000
    )
    # Only candidate tags receive an excerpt. Peak model response is not a verified event.
    for rows in result["groups"].values():
        for row in rows:
            if row["status"] != "candidate":
                continue
            head = model["heads"][row["tag"]]
            local = [
                score(t, dict(model, heads={row["tag"]: head}))["groups"][
                    head["group"]
                ][0]["probability"]
                for t in tags
            ]
            start = float(starts[np.argmax(local)])
            row["excerpt"] = dict(
                start_s=start,
                end_s=min(duration, start + size / 16000),
                method="highest sampled response",
            )
    return dict(
        result,
        effnet_ranks=compare(frames, folder, starts, duration),
        specialists=specialists(frames, folder),
        patches=len(frames),
        duration_s=duration,
        emotion=emotions(vectors, folder),
        sha256=hashlib.sha256(raw).hexdigest(),
    )


def vocal_excerpt(raw, folder):
    """Research-only inference on a user-selected isolated vocal excerpt."""
    from scipy.special import softmax

    audio, rate, _ = decode(raw)
    if not 2.95 <= len(audio) / rate <= 3.1:
        raise InvalidAudio("Select three seconds of isolated singing.")
    mono = audio.mean(axis=1)
    if np.max(abs(mono)) <= 1e-5:
        raise InvalidAudio("Silent vocal excerpt.")
    m = patches(resample_poly(mono, 16000, rate)[:48000])
    model = json.loads((folder / "dna.json").read_text())
    session = encoder_session(folder / FILES[0], model["encoder"])
    v = session.run(["embeddings"], {"melspectrogram": m})[0].mean(0)
    from .vocal_features import vocal_features

    features = vocal_features(m, v)
    head = json.loads((folder / "singer-technique.json").read_text())
    features = features[: len(head["w"][0])]
    scores = softmax(np.asarray(head["w"]) @ features + head["b"])
    rows = []
    for i in np.argsort(-scores)[:3]:
        label = head["labels"][i]
        rows.append(
            dict(label=label, score=float(scores[i]), clip_f1=head["f1"][label])
        )
    return dict(
        status="research_only",
        ranking=rows,
        interpretation="Isolated three-second vocals only. Scores are uncalibrated. Evaluated on five held-out VocalSet singers. Separated stems and mixed songs remain unvalidated.",
    )
