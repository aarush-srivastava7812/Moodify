# Moodify recording analysis · B0 and B1 baseline

Run from the checkout in PowerShell. The existing Python 3.13 environment has the dependencies. For a new environment the package defines optional api and models extras. The ASGI app lives in the repository.

```powershell
$env:PYTHONPATH = "src"
$env:MOODIFY_CACHE = "E:\Moodify-Data\analysis"
$env:MOODIFY_MODELS = "data"  # optional, trusted local weights only
.venv\Scripts\python.exe -m unittest discover -s tests -v
.venv\Scripts\python.exe -m moodify data/sorohanro_-_solo-trumpet-06.hq.ogg --models data --cache $env:MOODIFY_CACHE
.venv\Scripts\python.exe -m uvicorn api.analysis:app --host 127.0.0.1 --port 8010
```

In a second shell, replace the sample with an authorized personal file as needed.

```powershell
$base = "http://127.0.0.1:8010"
$job = Invoke-RestMethod "$base/v1/jobs" -Method Post -ContentType application/octet-stream -InFile data/sorohanro_-_solo-trumpet-06.hq.ogg
do {
    Start-Sleep -Milliseconds 500
    $state = Invoke-RestMethod "$base/v1/jobs/$($job.job)"
    $state
} while ($state.status -in "queued","running")
if ($state.status -eq "complete") {
    $report = Invoke-RestMethod "$base$($state.export)"
    $report.analysis.rhythm
    $report.stems | ForEach-Object { "$base/v1/files/$($state.recording)/$_" }
}
```

Use one worker on loopback. The service has no authentication. A busy job returns 429. Stage fractions refer to the current stage. The last 100 jobs live in memory. Files persist until manually removed. Treat the cache as private since summing the WAVs reconstructs the original. Default cache is .cache/moodify. Allow roughly 42 MiB per minute of stereo 44.1 kHz audio. Inputs are limited to 128 MiB, 1–600 seconds, 30 million frames, 8–96 kHz, mono or stereo. Codec support follows local libsndfile.

## Reading schema 1

Python callers use moodify.analyze(raw_bytes, cache=path, model_dir=path) and receive report, directory and cache-hit flag. File SHA-256 identifies exact bytes. Engine version and optional weight and label hashes qualify the cache. Change the engine version for algorithm changes. Identical audio in a different container gets a different ID.

- Measurements use original channels and levels. Waveform pairs are min/max at waveform_step_s. Dynamic spread uses 50 ms RMS percentiles with a −120 dB floor. Silence has null integrated LUFS.
- Analysis uses a 16 kHz mono copy. Spectrum rows start every 0.1 s. Columns match band_centers_hz. Centroid uses power. Segments are one-second analysis windows with explicit bounds. Dominant pitch is the strongest spectral peak, not a melody transcription.
- Key and chord labels use major/minor template matches. Margin measures the difference between the top scores. Periodicity is normalized onset autocorrelation. Neither is calibrated. Tempo assumes a steady 60–200 BPM and at least six seconds. Downbeats assume four beats per bar. Half-time, double-time and phase errors remain possible.
- Stems are harmonic and percussive estimates with overlapping block context. See [optional Demucs isolation](isolation.md) for vocals and instruments. Compare the summed files with the original and listen for leakage at 10-second boundaries.
- Optional MusiCNN outputs include a 200-value mean embedding and uncalibrated voice, instrumental and guitar scores over up to 16 excerpts. Short clips are padded. See src/moodify/models.py for the four expected filenames. No automatic downloads. Missing assets yield null specialist results. Verify preprocessing and accuracy against reference inference before interpreting scores.

## Foundation and evaluation

Use the MIT root at a1f5637 as the working base. Preserve existing unpublished catalog work. Keep core 41a3dfc and web 1c69efd separate until history, credits, licenses and rollback are reviewed. Neither nested checkout had a tracked top-level license in this inspection. Font licenses cover their own assets. Local data includes private files, catalog exports, archives, recordings and model files. The Embeat metadata declares CC BY-NC 4.0. Keep all of these outside distribution pending individual review.

Use generated clicks, tones, silence and damaged bytes as regression fixtures. For a future authorized manifest use moodify.splits.partition with stable id, family and artists fields. Freeze the manifest and assignments together before training. Connected families and collaborators share a split. Hash buckets target 80/10/10 without guaranteeing proportions. Audit duplicates, large connected components, genres and language coverage before accepting a split. No labeled holdout has been assembled yet.

```powershell
.venv\Scripts\python.exe benchmarks/analysis_cpu.py data/Kevin_MacLeod_-_Vibe_Ace.hq.ogg --models data
```

One local CPU run on 61.46 seconds of audio, excluding input read and interpreter startup, gave the following measurements.

| Pipeline | Fresh | Cached | Artifact bytes |
|---|---:|---:|---:|
| SciPy DSP and median separation | 5.82 s | 0.020 s | 43,629,601 |
| Same plus ONNX and OpenVINO MusiCNN | 7.24 s | 0.040 s | 43,634,152 |

Both work offline with existing assets and require no GPU. DSP is the default because it runs without model files and reconstructs the mix. Keep MusiCNN optional pending rights and quality checks. See the separate Demucs comparison. BS-RoFormer remains unevaluated. MERT remains outside the baseline per the master plan. No comparative quality, peak memory or GPU measurements yet. These timings measure throughput only.

Before F1, try familiar music, check beat and chord alignment by ear, repeat for a cache hit and submit damaged audio followed by valid audio. The automated suite covers the synthetic controls and API recovery. No frontend changes are included.

