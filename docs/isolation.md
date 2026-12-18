# Optional source separation and calibration

Install the isolation extra with CPU builds of torch and torchaudio. Supply a trusted checkpoint from the HTDemucs distribution. The engine verifies the entire SHA-256 before loading. No weights or audio are included. The two supported files are [four stems](https://dl.fbaipublicfiles.com/demucs/hybrid_transformer/955717e8-8726e21a.th) and [six stems](https://dl.fbaipublicfiles.com/demucs/hybrid_transformer/5c90dfd2-34c22ccb.th).

For the development machine, use PowerShell from the root.

~~~powershell
$env:PYTHONPATH="src;E:/Moodify-Data/separator;E:/Moodify-Data/sepdeps"
$env:MOODIFY_CACHE="E:/Moodify-Data/analysis"
$weights="E:/Moodify-Data/torch/hub/checkpoints"
$env:MOODIFY_DEMUCS="$weights/955717e8-8726e21a.th"
$six="$weights/5c90dfd2-34c22ccb.th"
.venv/Scripts/python.exe -m uvicorn api.analysis:app --host 127.0.0.1 --port 8010
~~~

Set MOODIFY_DEMUCS to the six-source file before starting for piano and guitar. For CLI runs pass --demucs with the checkpoint path. The Python argument is checkpoint. The isolation.groups field lists alternative sets of stems. Listen to one group at a time. Files share the input sample rate, channel count and frame count. CPU inference uses overlapping windows. Long recordings still require memory for the complete outputs.

~~~powershell
.venv/Scripts/python.exe benchmarks/separation.py example.wav $env:MOODIFY_DEMUCS $six
.venv/Scripts/python.exe benchmarks/reliability.py
~~~

On a 5.33 s solo trumpet recording, relative RMS reconstruction errors were 0.97% for four stems and 4.13% for six. On a local song excerpt (441,000 frames starting at frame 1,323,000 of the Karissa Hobbs recording), errors were 1.79% and 5.53%. Both returned aligned finite audio. Median harmonic/percussive separation reconstructed both within 1e-7 by construction. The four-source model is the starting choice for voice, bass, drums and remaining accompaniment. Use six for extra instrument controls. Without isolated references these figures cannot quantify leakage or source accuracy.

The reliability benchmark uses a reference set and a separate random seed for testing. It measures accuracy by score band with Laplace smoothing. Lower and higher bands split at 0.45 autocorrelation or 0.08 harmony margin. The tempo test uses 96 jittered onset sequences with alternating accents at 70–165 BPM. All 96 were within 2 BPM. Key and chord each matched 70 of 86 answers with 10 abstentions on the same 96 noisy triad examples. Expected calibration errors among answers were 0.0203 for tempo and 0.0568 for each harmony estimate. The weaker harmony band had only eight answers and overestimated accuracy by 25 percentage points. These tests cover synthetic controls only. A single triad is a weak proxy for a song key. Real recording confidence remains uncalibrated. Do not interpret these rates as individual song probabilities.
