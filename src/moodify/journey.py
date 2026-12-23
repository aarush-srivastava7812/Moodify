"""Time-local music analysis. All boundaries are decoded audio seconds."""

from pathlib import Path
import numpy as np
from scipy.signal import find_peaks, resample_poly
from . import decode, InvalidAudio

RATE = 16000
STEP = 3


def structure(x):
    duration = len(x) / RATE
    frames = []
    levels = []
    for i in range(0, len(x), RATE):
        chunk = x[i : i + RATE]
        levels.append(float(10 * np.log10(1e-10 + np.mean(chunk**2))))
        mag = np.abs(np.fft.rfft(chunk * np.hanning(len(chunk)), RATE))
        bins = np.geomspace(40, 8000, 97).astype(int)
        frames.append(np.log1p(np.add.reduceat(mag, bins)[:-1]))
    f = np.array(frames)
    f /= np.maximum(np.linalg.norm(f, axis=1, keepdims=True), 1e-8)
    novelty = np.zeros(len(f))
    for i in range(1, len(f)):
        left = f[max(0, i - 3) : i].mean(0)
        right = f[i : i + 3].mean(0)
        novelty[i] = np.linalg.norm(left - right) + abs(levels[i] - levels[i - 1]) / 60
    baseline = np.median(novelty)
    spread = np.median(abs(novelty - baseline))
    peaks = find_peaks(
        novelty,
        distance=6,
        prominence=max(0.06, 2 * spread),
        height=max(0.10, baseline + 2 * spread),
    )[0]
    bounds = [0, *[int(i) for i in peaks if 4 <= i <= duration - 4], duration]
    sections = []
    for a, b in zip(bounds, bounds[1:]):
        sections.append(
            dict(
                start_s=a,
                end_s=b,
                mean_db=float(np.mean(levels[a : int(np.ceil(b))])),
                novelty=float(novelty[a]),
            )
        )
    width = 6
    repeats = []
    if len(f) >= 2 * width:
        sim = f @ f.T
        typical = float(np.median(sim))
        cutoff = typical + max(0.005, 0.45 * (1 - typical))
        for i in range(len(f) - 2 * width + 1):
            if (
                np.mean(levels[i : i + width]) < -60
                or np.linalg.norm(np.std(f[i : i + width], axis=0)) < 0.025
            ):
                continue
            scores = np.mean(
                [
                    sim[i + t, i + width + t : len(f) - width + t + 1]
                    for t in range(width)
                ],
                0,
            )
            j = i + width + int(scores.argmax())
            score = float(scores.max())
            if score > 0.83 and score > cutoff and np.mean(levels[j : j + width]) > -60:
                repeats.append(
                    dict(
                        start_s=i,
                        repeat_s=j,
                        length_s=min(width, duration - j),
                        similarity=min(1.0, score),
                    )
                )
    repeats.sort(key=lambda r: -r["similarity"])
    hooks = []
    for r in repeats:
        if all(abs(r["start_s"] - h["start_s"]) >= width for h in hooks):
            hooks.append(r)
        if len(hooks) == 3:
            break
    n = min(10, len(levels))
    peak = int(np.argmax(np.convolve(levels, np.ones(n) / n, "valid")))
    return dict(
        duration_s=duration,
        sections=sections,
        transitions=[s["start_s"] for s in sections[1:]],
        novelty_per_second=novelty.tolist(),
        hook_candidates=hooks,
        loudest_passage=dict(start_s=peak, end_s=min(peak + n, duration)),
    )


def analyze(raw, folder=None):
    a, sr, _ = decode(raw)
    mono = a.mean(axis=1)
    if np.max(abs(mono)) < 1e-5:
        mono = a[:, 0]
    if np.max(abs(mono)) < 1e-5:
        raise InvalidAudio("Silent recording")
    x = resample_poly(mono, RATE, sr)
    report = structure(x)
    report.update(
        experimental=True,
        schema_version="journey-1",
        reliability=dict(
            sections="candidate",
            hook_candidates="candidate",
            activity="clip_estimate",
            emotion="window_estimate",
            regional_instruments="unsupported",
            raga="unsupported",
            tala="unsupported",
        ),
        windows=[],
        unavailable=["raga", "tala", "regional_instruments"],
        interpretation="Repeated passages are hook candidates. Boundaries and local scores are estimates.",
    )
    if folder is None:
        report["unavailable"] += ["emotion", "instruments"]
    else:
        timeline(x, Path(folder), report)
    return report, x


def timeline(x, folder, report):
    from . import dna, effnet
    import json
    from scipy.special import expit

    encoder = net = head = None
    if (folder / "dna.json").exists():
        encoder = dna.encoder_session(
            folder / "msd-musicnn-1.onnx",
            json.loads((folder / "dna.json").read_text())["encoder"],
        )
    if (folder / "om-head.npz").exists() and (
        folder / "discogs-effnet-bs64-1.pb"
    ).exists():
        net, _ = effnet.load(folder / "discogs-effnet-bs64-1.pb")
        with np.load(folder / "om-head.npz") as h:
            head = dict(h)
    if net is None:
        report["unavailable"].append("instruments")
    if encoder is None:
        report["unavailable"].append("emotion")
    starts = list(range(0, len(x), RATE * STEP))
    for offset in range(0, len(starts), 64):
        times = starts[offset : offset + 64]
        frames = np.concatenate([dna.patches(x[t : t + RATE * STEP]) for t in times])
        rows = [
            dict(start_s=t / RATE, end_s=min((t + RATE * STEP) / RATE, len(x) / RATE))
            for t in times
        ]
        if encoder:
            for i in range(0, len(rows), 4):
                vectors = encoder.run(
                    ["embeddings"], {"melspectrogram": frames[i : i + 4]}
                )[0]
                for j, v in enumerate(vectors):
                    axes = dna.emotions(v[None], folder)["axes"]
                    rows[i + j]["emotion"] = {k: d["estimate"] for k, d in axes.items()}
                    if not axes and "emotion" not in report["unavailable"]:
                        report["unavailable"].append("emotion")
        if net is not None:
            batch = np.zeros((64, 128, 96), np.float32)
            batch[: len(rows)] = frames[:, :128]
            z = net([batch])[1][: len(rows)].copy()
            for row, p in zip(rows, expit(z @ head["w"].T + head["b"])):
                row["activity"] = {
                    str(head["classes"][j]): float(p[j])
                    for j in np.argsort(-p)
                    if p[j] >= head["thresholds"][j]
                }
        for t, row in zip(times, rows):
            if (
                row["end_s"] - row["start_s"] < 2
                or np.mean(x[t : t + RATE * STEP] ** 2) < 1e-9
            ):
                row.pop("emotion", None)
                row.pop("activity", None)
                row["insufficient_audio"] = True
        report["windows"].extend(rows)
