import numpy as np
from scipy import signal, ndimage
import soundfile as sf

RATE = 16000
NOTES = "C C# D Eb E F F# G Ab A Bb B".split()


def harmony(chroma, key=False):
    if not chroma.any():
        return None
    profiles = (
        (
            [6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88],
            [6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17],
        )
        if key
        else (
            [1, 0, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0],
            [1, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 0],
        )
    )
    scores = []
    for profile, mode in zip(profiles, ("major", "minor")):
        template = profile - np.mean(profile)
        for i, note in enumerate(NOTES):
            score = chroma @ np.roll(template, i) / np.linalg.norm(template)
            scores.append((score, note + " " + mode))
    best, second = sorted(scores, reverse=True)[:2]
    margin = (best[0] - second[0]) / np.linalg.norm(chroma)
    return (
        dict(label=best[1], margin=round(float(margin), 5)) if margin > 0.005 else None
    )


def rhythm(flux, duration):
    empty = dict(bpm=None, beats_s=[], downbeats_s=[], periodicity=None)
    if duration < 6 or max(flux) < 1e-5:
        return empty
    env = np.asarray(flux) / max(flux)
    env = ndimage.gaussian_filter1d(env.astype(float), 1.2)
    env -= env.mean()
    ac = signal.correlate(env, env, method="fft")[len(env) - 1 :]
    if ac[0] < 1e-8:
        return empty
    ac /= ac[0]
    peaks = signal.find_peaks(ac, height=0.18)[0]
    candidates = peaks[(peaks >= 30) & (peaks <= 100)]
    if not len(candidates):
        return empty
    lag = max(candidates, key=lambda i: ac[i] + 0.3 * ac[2 * i])
    # Alternating accents can make every second beat dominate.
    halves = [i for i in candidates if abs(2*i-lag)<=3 and ac[i] >= .45*ac[lag]]
    if halves:
        lag = max(halves, key=lambda i: ac[i])
    # Refine fractional periods across several cycles to limit drift.
    periods = [float(lag)]
    for count in range(2, min(17, len(ac) // lag)):
        center = count * lag
        radius = count // 2 + 1
        offset = np.argmax(ac[center - radius : center + radius + 1]) - radius
        if ac[center + offset] > 0.18:
            periods.append((center + offset) / count)
    lag = float(np.median(periods))
    phases = range(round(lag))

    def grid(phase):
        ticks = np.rint(np.arange(phase, len(env), lag)).astype(int)
        return ticks[ticks < len(env)]

    phase = max(phases, key=lambda i: env[grid(i)].sum())
    ticks = grid(phase)
    accents = [env[ticks[i::4]].mean() if len(ticks[i::4]) else -1 for i in range(4)]
    beats = (ticks / 100).tolist()
    return dict(
        bpm=round(6000 / lag, 2),
        beats_s=beats,
        downbeats_s=beats[np.argmax(accents) :: 4],
        periodicity=round(float(ac[round(lag)]), 4),
    )


def describe(x, progress):
    # Centred 32 ms windows, 10 ms hop. Keep only compact summaries across blocks.
    windows = np.lib.stride_tricks.sliding_window_view(np.pad(x, 256), 512)[::160]
    flux, spectrum, chords = [], [], []
    previous = np.zeros(257)
    freqs = np.fft.rfftfreq(512, 1 / RATE)
    groups = np.array_split(np.arange(1, 257), 64)
    power = np.zeros(257)
    chroma = np.zeros(12)
    grid = np.fft.rfftfreq(RATE, 1 / RATE)
    for start in range(0, len(x), RATE):
        t = start // RATE
        clip = x[start : start + RATE]
        frames = windows[t * 100 : t * 100 + (len(clip) + 159) // 160]
        mag = np.abs(np.fft.rfft(frames * np.hanning(512))) / 128
        power += (mag**2).sum(0)
        log = np.log1p(100 * mag)
        flux.extend(np.maximum(0, np.diff(log, axis=0, prepend=previous[None])).sum(1))
        previous = log[-1]
        bands = mag[:, 1:].reshape(len(frames), 64, 4)
        for i in range(0, len(frames), 10):
            spectrum.append(
                np.rint(20 * np.log10(np.maximum(1e-6, bands[i : i + 10].max((0, 2)))))
                .astype(int)
                .tolist()
            )
        spec = abs(np.fft.rfft(clip * np.hanning(len(clip)), RATE))
        peaks = signal.find_peaks(spec, height=max(0.001, spec.max() * 0.15))[0]
        peaks = peaks[(peaks >= 55) & (peaks <= 2000)]
        notes = np.rint(69 + 12 * np.log2(grid[peaks] / 440)).astype(int)
        local = np.bincount(notes % 12, weights=spec[peaks], minlength=12)
        chroma += local
        pitch = int(peaks[spec[peaks].argmax()]) if len(peaks) else None
        chords.append(
            dict(
                start_s=t,
                end_s=(start + len(clip)) / RATE,
                dominant_pitch_hz=pitch,
                chord=harmony(local) if np.count_nonzero(local) >= 3 else None,
            )
        )
        progress("spectrum", (start + len(clip)) / len(x))
    total = power.sum()
    return dict(
        spectrum_db=spectrum,
        band_centers_hz=[float(freqs[g].mean()) for g in groups],
        centroid_hz=float(freqs @ power / total) if total else None,
        balance=(
            [float(p.sum() / total) for p in np.split(power, [8, 64])]
            if total
            else None
        ),
        segments=chords,
        key=harmony(chroma) if np.count_nonzero(chroma) >= 3 else None,
        rhythm=rhythm(flux, len(x) / RATE),
    )


def separate(audio, rate, directory, progress):
    # Shared soft mask preserves stereo placement. Discard padded context at joins.
    with (
        sf.SoundFile(
            directory / "harmonic.wav", "w", rate, audio.shape[1], subtype="FLOAT"
        ) as h,
        sf.SoundFile(
            directory / "percussive.wav", "w", rate, audio.shape[1], subtype="FLOAT"
        ) as p,
    ):
        for start in range(0, len(audio), rate * 10):
            stop = min(start + rate * 10, len(audio))
            left = max(0, start - 8192)
            block = audio[left : stop + 8192]
            _, _, z = signal.stft(block.T, rate, nperseg=2048, noverlap=1536)
            mag = np.abs(z).mean(0)
            tonal = ndimage.median_filter(mag, (1, 17)) ** 2
            attack = ndimage.median_filter(mag, (17, 1)) ** 2
            mask = tonal / (tonal + attack + 1e-20)
            _, y = signal.istft(z * mask, rate, nperseg=2048, noverlap=1536)
            part = y.T[start - left : stop - left]
            h.write(part)
            p.write(audio[start:stop] - part)
            progress("separation", stop / len(audio))


