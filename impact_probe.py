"""Inspect audible transitions in a local 16-bit PCM WAV."""
import argparse
from dataclasses import asdict, dataclass
import json
import math
from pathlib import Path
import wave

import numpy as np


FRAME_SECONDS = 0.2
QUIET_POWER = 1e-8


@dataclass(frozen=True)
class Transition:
    seconds: float
    before_seconds: tuple[float, float]
    after_seconds: tuple[float, float]
    rms_change_db: float
    band_distance: float | None
    pitch_class_distance: float | None
    score: float


def recording_features(path):
    with wave.open(str(path), "rb") as recording:
        channels = recording.getnchannels()
        rate = recording.getframerate()
        if recording.getsampwidth() != 2 or channels not in (1, 2) or rate < 8000:
            raise ValueError("Use a 16-bit PCM WAV with one or two channels at 8 kHz or higher.")

        frame_size = round(rate * FRAME_SECONDS)
        frame_seconds = frame_size / rate
        frame_count = recording.getnframes() // frame_size
        if frame_count == 0:
            raise ValueError("The WAV is shorter than one analysis frame.")

        frequencies = np.fft.rfftfreq(frame_size, d=1 / rate)
        audio_bins = frequencies >= 20
        band_ids = np.digitize(frequencies[audio_bins], [250, 2000])
        pitch_bins = (frequencies >= 165) & (frequencies <= 1800)
        pitch_positions = 12 * np.log2(frequencies[pitch_bins] / 440)
        pitch_ids = np.rint(pitch_positions).astype(int) % 12
        taper = np.hanning(frame_size)[None, :, None]

        rms_power = np.empty(frame_count)
        bands = np.empty((frame_count, 3))
        pitches = np.empty((frame_count, 12))
        for first in range(0, frame_count, 32):
            length = min(32, frame_count - first)
            pcm = recording.readframes(length * frame_size)
            expected_bytes = length * frame_size * channels * 2
            if len(pcm) != expected_bytes:
                raise ValueError("The WAV ends before its declared audio data.")
            samples = np.frombuffer(pcm, dtype="<i2").reshape(length, frame_size, channels)
            samples = samples.astype(np.float64) / 32768
            rms_power[first:first + length] = np.mean(samples ** 2, axis=(1, 2))
            spectra = np.fft.rfft(samples * taper, axis=1)
            power = np.sum(np.abs(spectra) ** 2, axis=2)
            for index, spectrum in enumerate(power, start=first):
                bands[index] = np.bincount(band_ids, spectrum[audio_bins], minlength=3)
                pitches[index] = np.bincount(pitch_ids, spectrum[pitch_bins], minlength=12)

        tail = recording.getnframes() % frame_size
        if len(recording.readframes(tail)) != tail * channels * 2:
            raise ValueError("The WAV ends before its declared audio data.")

    return frame_seconds, rms_power, bands, pitches


def distribution_distance(before, after):
    totals = (before.sum(), after.sum())
    if min(totals) <= 0:
        return None
    return float(np.abs(before / totals[0] - after / totals[1]).sum() / 2)


def measure(index, window, frame_seconds, rms_power, bands, pitches):
    before = slice(index - window, index)
    after = slice(index, index + window)
    before_power = float(rms_power[before].mean())
    after_power = float(rms_power[after].mean())
    rms_change = 10 * math.log10(max(after_power, QUIET_POWER) / max(before_power, QUIET_POWER))
    band_distance = pitch_distance = None
    if min(before_power, after_power) > QUIET_POWER:
        band_distance = distribution_distance(bands[before].sum(axis=0), bands[after].sum(axis=0))
        pitch_distance = distribution_distance(pitches[before].sum(axis=0), pitches[after].sum(axis=0))
    score = min(abs(rms_change) / 12, 1) + (band_distance or 0) + (pitch_distance or 0)
    seconds = round(index * frame_seconds, 9)
    return Transition(
        seconds,
        (round((index - window) * frame_seconds, 9), seconds),
        (seconds, round((index + window) * frame_seconds, 9)),
        rms_change,
        band_distance,
        pitch_distance,
        score,
    )


def active_span(rms_power):
    """Return the first and last sustained active frames as a half-open span."""
    threshold = max(QUIET_POWER, float(np.percentile(rms_power, 95)) * 10 ** (-24 / 10))
    active = rms_power > threshold
    starts = np.flatnonzero(active[:-2] & active[1:-1] & active[2:])
    if starts.size == 0:
        return None
    return int(starts[0]), int(starts[-1]) + 3


def scan(valid, window, features, limit):
    candidates = [measure(index, window, *features) for index in valid]
    selected = []
    for candidate in sorted(candidates, key=lambda item: item.score, reverse=True):
        if candidate.score < 0.05 or len(selected) == limit:
            break
        if all(abs(candidate.seconds - item.seconds) >= 3 for item in selected):
            selected.append(candidate)
    return selected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wav", type=Path, help="Local PCM WAV file")
    mode_options = parser.add_mutually_exclusive_group()
    mode_options.add_argument("--at", type=float, action="append", metavar="SECONDS",
                              help="Inspect a timestamp. Repeat to inspect more than one.")
    mode_options.add_argument("--interior", action="store_true",
                              help="Scan within the estimated active part of the recording.")
    parser.add_argument("--window", type=float, default=2, metavar="SECONDS",
                        help="Context requested on each side, rounded to an analysis frame (default: 2).")
    parser.add_argument("--limit", type=int, default=5, help="Maximum scan candidates (default: 5).")
    args = parser.parse_args()

    if not math.isfinite(args.window) or args.window < FRAME_SECONDS:
        parser.error("--window must be at least 0.2 seconds and finite.")
    if args.limit < 1:
        parser.error("--limit must be positive.")
    if args.at and any(not math.isfinite(seconds) or seconds < 0 for seconds in args.at):
        parser.error("--at must be a finite, nonnegative timestamp.")

    try:
        features = recording_features(args.wav)
    except (OSError, EOFError, wave.Error, ValueError) as error:
        parser.error(str(error))

    frame_seconds, rms_power, _, _ = features
    duration = len(rms_power) * frame_seconds
    if args.window > duration:
        parser.error("The WAV is too short for the requested context on both sides.")
    window = round(args.window / frame_seconds)
    valid = range(window, len(rms_power) - window + 1)
    if not valid:
        parser.error("The WAV is too short for the requested context on both sides.")

    mode = "scan"
    span_seconds = None
    if args.interior:
        valid = range(0)
        bounds = active_span(rms_power)
        if bounds is not None:
            start, end = bounds
            valid = range(start + window, end - window + 1)
            span_seconds = [round(start * frame_seconds, 9), round(end * frame_seconds, 9)]

    if args.at:
        mode = "inspect"
        transitions = []
        for seconds in args.at:
            if seconds > duration:
                parser.error(f"Timestamp {seconds:g}s is outside the analysable audio.")
            index = round(seconds / frame_seconds)
            if index not in valid:
                parser.error(f"Timestamp {seconds:g}s has insufficient context on one side.")
            transitions.append({"requested_seconds": seconds, **asdict(measure(index, window, *features))})
    else:
        transitions = [asdict(item) for item in scan(valid, window, features, args.limit)]

    report = {
        "mode": mode,
        "analysis_frame_seconds": frame_seconds,
        "analysed_seconds": round(duration, 9),
        "transitions": transitions,
    }
    if args.interior:
        report["active_span_seconds"] = span_seconds
    print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
