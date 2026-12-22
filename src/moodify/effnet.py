"""Optional local Discogs-EffNet and Jamendo heads. Return ranks, not calibrated probabilities."""

import json
from functools import lru_cache
import numpy as np


@lru_cache(maxsize=4)
def load(path):
    import openvino as ov

    core = ov.Core()
    graph = core.read_model(str(path))
    if path.name.startswith("discogs"):
        vector = next(
            op.output(0)
            for op in graph.get_ordered_ops()
            if "PartitionedCall:1" in op.output(0).get_names()
        )
        param = next(
            p for p in graph.get_parameters() if len(p.output(0).partial_shape) == 3
        )
        graph = ov.Model([graph.output("PartitionedCall:0"), vector], [param])
    labels = json.loads(path.with_suffix(".json").read_text())["classes"]
    return core.compile_model(graph, "CPU", {"INFERENCE_PRECISION_HINT": "f32"}), labels


def rank(labels, scores, starts, duration, calibration=None):
    if scores.shape != (len(starts), len(labels)) or not np.isfinite(scores).all():
        raise ValueError("Invalid EffNet result")
    means = scores.mean(axis=0)
    ranking = means
    if calibration is not None:
        if calibration["labels"] != labels:
            raise ValueError("Unexpected instrument vocabulary")
        ranking = (
            means
            + np.asarray(calibration["w"]) @ np.log(means + 0.001)
            + calibration["b"]
        )
        if ranking.shape != means.shape or not np.isfinite(ranking).all():
            raise ValueError("Invalid instrument ranking")
    rows = []
    for i in np.argsort(-ranking)[:8]:
        start = float(starts[np.argmax(scores[:, i])])
        rows.append(
            dict(
                tag=labels[i],
                score=float(means[i]),
                ranking_score=float(ranking[i]),
                start_s=start,
                end_s=min(duration, start + 129 * 256 / 16000),
            )
        )
    return rows


def openmic(embeddings, starts, duration, head):
    """Clip-trained scores. Whole-song averaging remains experimental."""
    from scipy.special import expit

    logits = embeddings @ head["w"].T + head["b"]
    scores = expit(logits.mean(axis=0))
    if not np.isfinite(scores).all():
        raise ValueError("Invalid instrument scores")
    rows = []
    for i in np.argsort(-scores):
        start = float(starts[logits[:, i].argmax()])
        rows.append(
            dict(
                tag=str(head["classes"][i]),
                score=float(scores[i]),
                threshold=float(head["thresholds"][i]),
                above_threshold=bool(scores[i] >= head["thresholds"][i]),
                start_s=start,
                end_s=min(duration, start + 129 * 256 / 16000),
            )
        )
    return rows


def compare(frames, folder, starts, duration):
    result = {}
    try:
        encoder, labels = load(folder / "discogs-effnet-bs64-1.pb")
        batch = np.zeros((64, 128, 96), dtype=np.float32)
        n = len(frames)
        batch[:n] = frames[:, :128]
        outputs = encoder([batch])
        result["style"] = rank(labels, outputs[0][:n], starts, duration)
        embeddings = outputs[1][:n].copy()
        for key in ("instrument", "genre", "moodtheme"):
            path = folder / ("mtg_jamendo_" + key + "-discogs-effnet-1.pb")
            if path.exists():
                head, labels = load(path)
                weights = folder / "instrument-ranker.json"
                calibration = (
                    json.loads(weights.read_text())
                    if key == "instrument" and weights.exists()
                    else None
                )
                result[key] = rank(
                    labels, head([embeddings])[0], starts, duration, calibration
                )
        if (folder / "om-head.npz").is_file():
            with np.load(folder / "om-head.npz", allow_pickle=False) as f:
                result["openmic"] = openmic(embeddings, starts, duration, dict(f))
    except (OSError, RuntimeError, ImportError, ValueError, KeyError, StopIteration):
        result["incomplete"] = True
    return result
