"""Playback evidence derived from the actual exported audio."""
import numpy as np
import soundfile as sf


def summarize(folder, report):
    tracks = {}
    for name in report["stems"]:
        peaks, levels = [], []
        with sf.SoundFile(folder / name) as source:
            rate = source.samplerate
            for block in source.blocks(blocksize=rate):
                levels.append(float(np.mean(block ** 2)))
                peaks.extend(round(float(np.max(np.abs(part))), 5)
                             for part in np.array_split(block, min(len(block), 20)))
        tracks[name] = dict(peaks=peaks, power=levels)
    group = report.get("isolation", {}).get("groups", [report["stems"]])[0]
    moments = []
    for name, track in tracks.items():
        power = np.array(track.pop("power"))
        track["rms_dbfs"] = np.round(10*np.log10(np.maximum(power, 1e-12)), 2).tolist()
        if name not in group or power.max() < 1e-6:
            continue
        peak = int(power.argmax())
        moments.append(dict(stem=name, start_s=max(0, peak-1),
                            end_s=min(peak+2, report["duration_s"]), peak_s=peak,
                            peak_dbfs=track["rms_dbfs"][peak]))
    report["parts"] = tracks
    report["moments"] = sorted(moments, key=lambda m: m["peak_dbfs"], reverse=True)
    report["evidence"]["parts"] = "20 peak bins per second. RMS dBFS in one-second blocks of each separated estimate."
    report["evidence"]["moments"] = "Peak RMS window per audible part. Leakage possible."
    report["analysis"]["segments"][-1]["end_s"] = report["duration_s"]
    for segment in report["analysis"]["segments"]:
        hz = segment["dominant_pitch_hz"]
        segment["dominant_midi"] = round(69 + 12*np.log2(hz/440)) if hz else None
    # Compact normalized spectral descriptor available without third-party weights.
    rows = np.asarray(report["analysis"]["spectrum_db"], dtype=float)
    descriptor = np.concatenate([rows.mean(0)+120, rows.std(0)])
    report["spectral_embedding"] = (descriptor/max(1e-10,np.linalg.norm(descriptor))).round(7).tolist()
