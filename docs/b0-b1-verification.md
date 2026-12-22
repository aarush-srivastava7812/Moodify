# B0 and B1 verification

The working monorepo is Moodify. Source snapshots, exclusions and provenance are recorded in services/catalog/README.md and docs/analysis-backend.md. The previous repositories still exist on GitHub. Neither private catalog data nor experimental weights are distribution inputs.

## B0 baseline

Windows Python 3.13, NumPy 2.5.5, SciPy 1.18.1, SoundFile 0.14.0, pyloudnorm 0.2.0, FastAPI 0.168.0, Pydantic 2.14.4, Uvicorn 0.56.0. Optional inference used PyTorch and torchaudio 2.8.0 CPU, Demucs 4.0.1, ONNX Runtime 1.32.0 and OpenVINO 2026.5.1. GPU inventory showed 6141 MiB total on the RTX 4050. All runs used CPU providers without GPU model allocation.

Run Start-Moodify.ps1 on the development machine. In a second PowerShell session set $env:PYTHONPATH="src" and use .venv/Scripts/python.exe to run benchmarks/controls.py, benchmarks/reliability.py, benchmarks/live_api.py and -m unittest discover -s tests. The live check needs MOODIFY_SAMPLE configured on the server. GET /v1/schema returns the validated JSON contract. Version 1.2 adds measured part activity and a 128-dimensional spectral embedding.

The fixed controls.json manifest contains 95 generated PCM fixtures keyed by SHA-256. Generator IDs designate distinct tempo controls. These are synthetic test cases, not independent human artists. The partition groups credited artists and recording families. There are 77 development, 7 validation and 11 test controls. All decoded correctly with a maximum observed error of 0.16 BPM. The entire suite is now a regression set. The real song excerpts used for smoke testing have no labels and are excluded from accuracy claims. Before B2 any real corpus needs a separate frozen manifest.

| CPU candidate | Offline assets | Fresh seconds | Output bytes | Decision |
|---|---|---:|---:|---|
| Median masks and MusiCNN | 6.4 MB | 1.66 | 7109587 | Fast fallback for two parts |
| Same plus HTDemucs | additional 84.1 MB | 11.80 | 21229935 | Best mix reconstruction of neural candidates |
| Same plus six-source HTDemucs | additional 55 MB | 5.95 | 28290080 | Local explorer default for guitar and piano |

Single sequential measurements on the same ten-second excerpt, including shared runtime warmup on the first neural run. Cache replay took 0.074 s. See isolation.md for quality measurements and their limitations. Demucs code is MIT. Its maintainers flag weak piano results. Keep checkpoints external. Essentia MusiCNN assets remain optional local research inputs with redistribution unverified. DSP dependencies use BSD, MIT or similar open licenses with libsndfile under LGPL. No weights are included. Additional separation candidates are deferred because both required channel layouts work offline and this comparison has no labeled multitrack corpus.

- https://github.com/facebookresearch/demucs
- https://essentia.upf.edu/models.html

## Owner checks before B2

Play a familiar recording. Compare a solo part with the original at the same timestamp and listen for leakage. Try a click track and inspect the beat grid. Submit a damaged file, then a valid one. Reload the same file and confirm cache reuse. Check a saved mix against the settings you chose. Feedback stays in a sibling directory of the analysis cache and never starts training.
The live server peaked at 1,902,317,568 bytes working set during the sample and fresh trumpet checks. Both served eight aligned WAV artifacts, recovered after damaged input and reused cached reports.
