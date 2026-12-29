# R2 checkpoint B · Frozen representation comparison

**Decision** Keep R1 CPU search for manual research review. Do not enable a default learned matcher or automated claims. Keep layer 8 available as an optional second opinion for buried material. No fine-tuning, weight updates, uploads or production integration. The larger independent listening trial remains unavailable. The owner already completed the R1 listening check.

## Research and choice

[MuQ implementation](https://github.com/tencent-ailab/MuQ/tree/28847ea50cd31ac4b8b6a7dacc051ad7d1c7606a) provides a music encoder with frame-level states. The [MuQ model](https://huggingface.co/OpenMuQ/MuQ-large-msd-iter/tree/0562a57814f6f8bbd9fdea0a25921a2fce1a841a) is CC BY-NC 4.0. Code is MIT. This is local noncommercial research only. [MERT 95M](https://huggingface.co/m-a-p/MERT-v1-95M) also carries noncommercial restrictions and requires separate custom-code review. MuQ fit memory and latency for this experiment, so the resource fallback was not triggered. The protocol is in R2-PLAN.md. The earlier Utrecht, SPAM, Ballroom and Winterreise numerical labels cannot be input to this waveform model. Only local public-domain pilot tracks and the project's procedural test signals were used.

## Worker

The isolated process and environment use installed system Python libraries read-only plus local GPU wheels. Windows Python 3.13.2, FFmpeg 8.1.1, PyTorch 2.6.0+cu126, RTX 4050 Laptop. The pinned wrapper overrides the nested depth configuration. Verified 12 encoder blocks, 13 returned states including the input, indices 8 and 11 at width 1024. Strict safetensors loading, eval mode, gradients disabled, inference mode, offline imports. The legacy upstream weight_norm interface produced a deprecation warning. The original system Python remains CPU-only.

10/20/30 seconds of mono 24 kHz produced 250/500/750 frames. A second 10-second pass was identical. Cold smoke worker initialization 51.37 s including imports and hash checks, first inference 0.97 s, second 0.09 s. Peak allocated GPU 2.18 GiB and peak host working set 3.21 GiB. These are process measurements, not total device usage. Extraction run initialization 26.71 s and 219 calls totaling 39.69 s including transfers, excluding decoding and writing. 110 array files, about 530 MiB. Median candidate generation on fresh trials after loading, excluding refinement and waveform extraction, was 170 ms CPU and 117 ms layer 8 in the first run.

On the same four seconds of a controlled signal, cosines for states 8/11 versus a 10-second view were .951/.951 in 20 seconds, .932/.927 in 30 and .938/.928 at the shifted edge. Across 12 reference passages isolated versus in context, means fell to .817/.766 and minima to .754/.627. No frame-exact invariance claim. Worker keeps a 20 s core with up to 4 s per side. No duplicated target frames. Queries encoded separately. Half precision storage round trip preserved all three layer 8 candidate IDs and intervals in all 36 controlled searches. No half precision inference was used.

## Controlled results

The fresh batch is six new random families from the same generator, not new musicians. Each has three true returns and two absence trials, one empty and one with valid matches removed. Same backing decoys remain. Each positive query competes against 24 continuous tracks. Both endpoints must be within 400 ms. The shortlist has three slots. The review threshold for the single top suggestion exceeds every development negative score for the method. These experimental thresholds do not replace R1. Alignment uses bounded subsequence matching within an expanded local window. It did not change the aggregate hit counts. Fusion uses alternating ranks with CPU first. Reranking cannot rescue a missing CPU candidate.

| Method | Hits /18 | Timbre /6 | Duration /6 | Buried /6 | Correct top reviews /6 | Wrong absence reviews /12 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| CPU | 18 | 6 | 6 | 6 | 6 | 0 |
| MuQ 8 | 11 | 2 | 3 | 6 | 0 | 1 |
| MuQ 11 | 13 | 5 | 2 | 6 | 3 | 1 |
| MuQ 8 pooled 12.5 Hz | 10 | 2 | 4 | 4 | 2 | 2 |
| MuQ 11 pooled 12.5 Hz | 10 | 2 | 3 | 5 | 2 | 2 |
| CPU then MuQ 8 | 18 | 6 | 6 | 6 | 6 | 3 |
| Alternating ranks | 18 | — | — | — | unscored | unscored |

CPU ranked the changed-timbre return first in all six fresh cases. Both native MuQ layers and reranking put the buried return first in all six. The buried version shares pitch and timing. This could reflect those shared properties rather than selective listening. All six buried top scores from layer 8 fell below its review cutoff. Empty family 3 pointed to family 4's decoy. A post hoc comparison at zero observed absence errors on the fresh set would retain six correct CPU top results, zero for layer 8, three for layer 11 and six for reranking. This is a descriptive ceiling only. No evaluation-derived cutoff was installed.

## Natural recordings

Three five-second marks per direction on the anthem and Auld Lang Syne, six strings-to-vocal Grace marks. Each search includes seven targets, repeated with the mate removed. Results count work identity only. This is the simple scaled tonal CPU comparator, not the earlier R1 context verifier.

| Method | Other two works top one /12 | Top three /12 | Grace top one /6 | Top three /6 |
| --- | ---: | ---: | ---: | ---: |
| CPU | 5 | 6 | 1 | 1 |
| MuQ 8 | 6 | 10 | 0 | 0 |
| Rerank | 6 | 6 | 0 | 1 |
| Alternating | 5 | 8 | 1 | 1 |

Layer 8 rescued the band 40 s, solo 10 s and Navy 25 s queries at rank one. It displaced Navy 10 and 40 s and Grace 70 s. Applying synthetic cutoffs accepted all 18 unrelated CPU-only winners and none of the layer 8 winners with the mate absent. Layer 8 also withheld all present trials. Neither threshold generalizes. Other repeated passages may genuinely be similar. No independent endpoints or listener judgments can be inferred. Keep emotional interpretation, sound texture and phrase role separate from embeddings.

## Next decision

The observed gains do not justify GPU dependency. Preserve the optional worker for research. A larger trial needs previously unseen cleared waveforms with independently marked cores, plausible alternate occurrences, unrelated works and real level-matched decoys. No user rating, budget or training decision is inferred. R3 and training have not started.

## Local reproduction and rollback

Run from the public-domain pilot folder. Inputs dev36 and reserved36 come from check_diagnostic.py as documented in R1-CHECKPOINT.md. The required PD recording names and sources are in R1-CONTEXT.md, R1-VARIABLE.md and PUBLIC-DOMAIN-PILOT.md. FFmpeg must be on PATH. Pin files in that folder, never commit weights or caches. The worker checks all three file digests before importing upstream code.

- muq-source.zip from [upstream archive](https://codeload.github.com/tencent-ailab/MuQ/zip/28847ea50cd31ac4b8b6a7dacc051ad7d1c7606a)
- muq-config.json from [configuration](https://huggingface.co/OpenMuQ/MuQ-large-msd-iter/resolve/0562a57814f6f8bbd9fdea0a25921a2fce1a841a/config.json)
- muq-weights.safetensors from [weights](https://huggingface.co/OpenMuQ/MuQ-large-msd-iter/resolve/0562a57814f6f8bbd9fdea0a25921a2fce1a841a/model.safetensors)

The existing r2env shares baseline packages with read-only system imports. The version list records resolved runtime dependencies. To rebuild in a fresh isolated environment on the same platform use uv venv --python 3.13 r2new, then uv pip install --python r2new/Scripts/python.exe --no-deps --index-url https://download.pytorch.org/whl/cu126 torch==2.6.0+cu126 torchaudio==2.6.0+cu126 followed by uv pip install --python r2new/Scripts/python.exe -r "$r/r2-requirements.txt". Clean environment recreation was not separately tested. Use the new interpreter throughout if rebuilding without system libraries.

    $r = 'D:/Opencode_/Moodify Restart'
    r2env/Scripts/python.exe -B "$r/r2_worker.py" smoke-new.json
    r2env/Scripts/python.exe -B "$r/r2_cache.py" cache-new
    python -B "$r/r2_eval.py" cache-new diagnostic-new.json
    python -B "$r/r2_real.py" cache-new real-new.json
    python -B "$r/r2_regression.py" cache-new diagnostic-new.json real-new.json

Current artifacts are smoke1.json, r2cache, ev1.json, ev2.json, real1.json and real2.json. The original cache has output-hashes.json alongside manifest.json. New runs include hashes in the manifest. Do not overwrite prior results. Cached reruns reproduced identical diagnostic proposals and scores apart from elapsed-time fields, and byte-identical real-recording reports. Regression assertions pin this hardware and fixture evidence only. No existing defaults were edited. To revert to the CPU workflow omit the R2 scripts. The checkpoint, wheel cache and local environment occupy several GB and remain available for reuse.
