# R2 external pilot protocol

Freeze before scores. Citizen DJ public-domain excerpts only, ordered by dj-plan.json. First four works development, remaining seven held out. Keep both directions within each split. Longest of the first three available excerpts per recording, capped at 24 seconds centered. Use a 3.2 second center query because the shortest item is 4.02 seconds. No target from the same recording in work recognition. Compare other rendition to all other works in split. No claim that different arrangements contain the exact query. Work title only is the weak label. Distinct IDs and waveform hashes required.

Exact-time masking trial is separate. Each query inserted into a different-work eight-second real excerpt at a randomized 200 ms grid position, RMS relative levels 0, -6 and -12 dB. Include a same-bed decoy with a different passage at equal gain and position, the bed alone and unrelated beds. Use the same fade on both inserts. Test without the correct mix. No target receives the clean source alone. These controlled insertions are copies of real audio, not natural performances of a common passage.

Keep CPU scaled tonal and frozen layer 8 primary. Compare layer 11, late agreement (same recording and start within 400 ms for mixes, same ID for work) and a new copy detector using per-frequency temporal contrast in log spectra, exact duration only, requiring consistent evidence in both halves. Calibrate each method and task on the largest development absence score, pooled across masking levels. Require strict improvement for the top review only. Agreement requires both CPU and layer 8 to pass. No retraining or tuning held-out data. Report raw rank, reviews, errors and omissions by level. Do not replace defaults.

## Timing stress check

Before viewing scores, repeat the copy-detector trial with insertion shifted by 73 ms, same levels, sources, decoy and split. Compare a 200 ms search stride with a 10 ms refinement over plus or minus 100 ms around the top proposal in each target. Use original copy threshold for the coarse path and a separately fixed development absence maximum for refinement. Keep the 400 ms endpoint criterion. This extra check does not change GPU embeddings or real work outcome.

## Secondary robustness check

After initial results, keep the original MuQ layer 8 cutoff unchanged. Repeat the held-out masking trials with a 73 ms offset, with and without stretching both inserts by 4 percent via linear waveform interpolation (changes pitch too). Compare layer 8 alone to requiring confirmation by the original copy detector at the same target and within 400 ms of the layer 8 start. Compare query against the proposed mix with no knowledge of true offset. This reuses test material, so it measures sensitivity only.

## Failure investigation

After the 73 ms stress test, isolate candidate-grid loss. Keep weights fixed. Search all 40 ms starts versus the original 200 ms starts using identical normalized embeddings and duration factors, calibrate a new development-only maximum across all negative mixes at native stride and report positive and absent outcomes for both timing shifts. No claim of a fresh blind test. Do not retune the prior cutoff.

## False-match confirmation

As a post hoc diagnostic only, require two signals before suggesting a copy. Use the native MuQ winner, including its development cutoff. Search the log-spectrum verifier within 100 ms of that start at 10 ms increments, enforcing the original 3.2 second duration. Its cutoff is the largest local verification score on any native development negative winner. Include the time-stretched trials to expose the cost of assuming fixed duration. This rule is specific to buried copies.

## Frozen cross-source check

Apply the native threshold 0.1836576759815216 and local confirmation threshold 0.037243658933186596 without updates to five existing R1 sources not used in the previous MuQ pilot or Citizen DJ evaluation. Use 3.2 s queries at 12, 40 and 75 s. Overlay at -6 and -12 dB with positions 1.113, 2.477 and 3.859 s into different-work eight-second beds. Include the unaltered beds of the four other works plus a same-bed different-overlay decoy. No tuning. Reused R1 source material, new R2 masking test.
