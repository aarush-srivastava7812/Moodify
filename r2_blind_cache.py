"""Generate original nonmusical controls and cache frozen embeddings in the R2 worker."""
from pathlib import Path
import sys
import numpy as np
from check_diagnostic import RATE, STEP, write
from r2_worker import Worker, pcm, save_new_report, fingerprint


def generate(root):
    root.mkdir()
    rng = np.random.default_rng(6287341)
    labels = []
    files = []

    def signal(freqs, bright=False):
        t = np.arange(STEP) / RATE
        hz = freqs[:, None, None] + rng.normal(0, 4, (len(freqs), 5, 1))
        phase = 2*np.pi*hz*t + rng.uniform(0, 2*np.pi, hz.shape)
        wave = np.sin(phase)
        if bright:
            wave = .64*wave + .36*np.sin(2*phase)
        return (.35*np.hanning(STEP)*wave.mean(axis=1)).flatten()

    def store(x):
        name = rng.bytes(10).hex()+".wav"
        write(root/name, x)
        files.append(name)
        return name

    def rms(x):
        return np.sqrt(np.mean(x*x))

    for _ in range(12):
        pattern = rng.uniform(330, 1200, 25)
        query = store(signal(pattern) + .4*signal(rng.uniform(180, 300, 25)))
        for reverse in (False, True):
            core = signal(pattern[::-1] if reverse else pattern, True)
            lead = signal(rng.uniform(700, 1500, 25))
            bed = signal(rng.uniform(250, 1300, 80))
            start = int(rng.integers(5, 51))*STEP
            end = start+len(core)
            for db in (0, -6, -12):
                part = core * (rms(lead)/rms(core))*10**(db/20)
                x = bed.copy()
                x[start:end] = part+lead
                measured = float(20*np.log10(rms(part)/rms(lead)))
                labels.append(dict(query=query, target=store(x), reverse=reverse,
                                   start=start, end=end, db=db, measured=measured))
    save_new_report(root/"labels.json", labels)
    worker = Worker()
    for name in sorted(files):
        np.save(root/(name+".npy"), worker.encode(pcm(root/name)), allow_pickle=False)
    save_new_report(root/"manifest.json", dict(stats=worker.stats,
        hashes={p.name:fingerprint(p) for p in root.iterdir()}))


if __name__ == "__main__":
    generate(Path(sys.argv[1]))
