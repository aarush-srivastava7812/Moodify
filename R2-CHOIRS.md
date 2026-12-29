# R2 choir evidence and stop decision

Keep CPU search as the default. Do not promote any choir rule. Leave R3 paused. No training, waveform downloads, music rendering, source separation, or changes to MuQ. The evidence addresses part identity under simultaneity. It cannot establish what is audible in a room mix or how frozen MuQ would score that mix.

## Sources and validity

- Rosenzweig, Cuesta, Weiss, Scherbaum, Gomez and Mueller, [Dagstuhl ChoirSet](https://doi.org/10.5281/zenodo.4607867), v1.2.1, CC BY-NC-SA 4.0, [paper](https://doi.org/10.5334/tismir.48). Built six-second query features from the DYN microphone pYIN estimates of quartet members. Combined one measured singer per SATB line from a separate full-choir performance. Estimated matching endpoints by interpolation between supplied beat timestamps with matching beat IDs. These are approximate timing references. Vocal pitch estimates can contain bleed and tracking errors.
- Helena Cuesta, [ESMUC Choir Dataset](https://doi.org/10.5281/zenodo.5848990), v1.0.0, CC BY-NC 4.0. Used the corrected Haydn Der Greis note annotations for isolated sections and full takes. No reference for corresponding exact passage boundaries. Do not count a work selection as a correctly localized tune.
- The sets represent different performers, takes and ensemble sizes. They do not verify independently reorchestrated arrangements or naturally low acoustic levels. Negative variants drop one measured stream. Other singers may double the same pitches. The omission test is a strict section-specific check. Its false suggestions are not automatically perceived musical mistakes. No active listening judgments inferred.

## Results

The register-aware baseline kept octave information. The revised diagnostic capped evidence per pitch, included two seconds per side and subtracted the strongest of 15 block-shuffled search scores. The two cutoffs came only from missing-section searches on original Locus Iste takes. See R2-CHOIR-PLAN.md for the sequence. Each row compares baseline then revised. Exact means both boundaries within 400 ms. Accepted refers to candidates clearing the cutoff. Counts reuse works and take pairs.

| Comparison | Queries | Correct work first | Exact top interval | Accepted exact | Missing part accepted | Unrelated accepted |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original Locus Iste, development | 24 | 21 / 23 | 8 / 18 | 0 / 14 | 0 / 0 | 0 / 0 |
| Original Tebe Poem, explored | 24 | 17 / 22 | 8 / 14 | 0 / 9 | 2 / 5 | 0 / 0 |
| Additional Locus Iste | 24 | 23 / 22 | 6 / 14 | 0 / 14 | 1 / 3 | 0 / 1 |
| Additional Tebe Poem | 24 | 15 / 16 | 9 / 11 | 0 / 6 | 2 / 4 | 0 / 0 |
| Original Haydn | 14 | 14 / 7 | unavailable | unavailable | 0 / 0 | 0 / 0 |
| Additional Haydn | 14 | 10 / 5 | unavailable | unavailable | 0 / 0 | 0 / 0 |

Four Haydn comparisons lacked an eligible six-second tenor mark and were excluded, not successes. The revised rule selected 12 of 28 Haydn work comparisons versus 24 for baseline. Only five positive Haydn suggestions passed review, with no exact reference. This reversal argues against a global change.

## Final take check and failure ledger

36 distinct marks from three unused Locus Iste quartet performances, sharing one unused choir performance. The first two rows were specified before reviewing these results. The last row reuses them after failure analysis. The verification step has access to individual pitch streams. It cannot be applied to an ordinary stereo recording as implemented.

| Method | Correct accepted | Wrong timing accepted | Omission accepted | Other work accepted |
| --- | ---: | ---: | ---: | ---: |
| Pooled and shuffled | 24 | 6 | 8 | 3 |
| Require one line supporting both halves | 16 | 6 | 0 | 3 |
| Plus longer context, exploratory | 16 | 1 | 0 | 1 |

The original top time was accurate for 28/36 before rejection. The single-line rule lost eight correct reviews. All three wrong-work suggestions used the early soprano mark. Five timing errors landed about 83 seconds early, consistent with a repeated figure. Requiring six additional seconds on each side to support both endpoints removed those five and two unrelated suggestions. The remaining errors are a middle alto mark and an early soprano mark. No blind result for that final change. A fresh composition with isolated parts, synchronized room audio, independent phrase labels and level checks would be needed to make a deployment decision.

## Reproduce

Local noncommercial research only. From the pilot working directory use the last 1500000 bytes of each pinned Zenodo ZIP as dag-tail.bin and esm-tail.bin. The range downloader checks those indexes and fetches only the required annotation ranges. Existing files are reused with checksum verification. Do not overwrite reports. Checksums cover the two indexes and 42 inputs. The rerun reproduced choir2.json byte for byte.

    $r = 'D:/Opencode_/Moodify Restart'
    python -B "$r/choir_ranges.py"
    python -B "$r/r2_choir.py" choir1.json
    python -B "$r/r2_choir_support.py" choir2.json
    python -B "$r/r2_choir_support.py" choir3.json
    python -B "$r/r2_voice_check.py" choir2.json voices1.json
    python -B "$r/r2_choir_context.py" voices1.json context-voices1.json
    python -B "$r/check_r2_choirs.py"

To return to the preceding R2 workflow omit these optional scripts. No previous search files or thresholds changed.
