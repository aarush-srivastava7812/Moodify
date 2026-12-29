# R1 performance timing audit

No change to production defaults. Continue using verify_passage.py to reproduce the previous checkpoint. No training. All new scripts are optional and removable as a group.

## Evidence

[Schubert Winterreise v2.1](https://zenodo.org/records/10839767) provides note and measure annotations. We aggregate annotated note durations into 200 ms pitch classes for each of 24 songs. Each source supplies a five-second query near its midpoint with at least 80% voiced frames. Test the voice alone and the full annotated texture against another performance with accompaniment. Compare with the next song cyclically as distractor, then remove the correct song. Each row below includes 24 present and 24 absent searches. No songs skipped.

The reference interpolates both endpoints between corresponding measure starts. A hit requires review, right work and both errors at most 400 ms. This estimates timing between bars. Shared score-derived annotations can make the task easier, and expressive timing inside bars can make the reference imprecise. These are real performance clocks with an artificial removal of accompaniment, not independent audio passage judgments. Rows share compositions and marks.

| Source to target | Query | Correct reviews | Prior timing hits | Strict sparse experiment hits | New contextual hits | Prior / contextual false reviews when absent |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| HU33 to SC06 | voice | 15 | 9 | 13 | untested | 1 |
| HU33 to SC06 | full | 20 | 19 | 17 | untested | 0 |
| FI55 to OL06 | voice | 15 | 12 | 7 | untested | 0 |
| FI55 to OL06 | full | 20 | 17 | 17 | untested | 0 |
| AL98 to QU98 | voice | 14 | 8 | 9 | 9 | 0 |
| AL98 to QU98 | full | 23 | 18 | 16 | 19 | 0 |
| FI80 to TR99 | voice | 12 | 5 | 7 | 9 | 0 |
| FI80 to TR99 | full | 20 | 18 | 16 | 19 | 1 |

The first pair informed an experimental six-vote rule retaining coarse times for sparse queries. It rejected both false reviews but lost hits on fresh performers. Do not adopt it. For the last two pairs, context_bounds.py instead keeps the existing decisions and realigns at 200 ms with six seconds on each side. It falls back to the previous refinement if either boundary moves over 810 ms from coarse. This improved 49/96 to 56/96 with 69 correct work reviews. No wrong work was reviewed when present. Song 19 at 45 seconds still returned song 20 when absent. The gain is small and needs raw-audio replication.

## Additional evidence

[Humming features](https://github.com/ShreyanshGoyal/query_by_humming/tree/ac54fee810a646c3a133d02f95d80649657459d0) yielded the expected top work for three queries spanning two works against 12 excerpts. This uses the same alignment kernel on 100 relative bins per clip because the feature clock is uncertain. The repository labels the fourth query absent. Its best score was 0.662 versus 0.717–0.765 for the others. No cutoff fitted. This ranking test cannot reject missing works or validate times.

For Amazing Grace the [New Britain tune attributed to Southern Harmony, 1835](https://media.churchmusicassociation.org/books/hymns/pbeh_amazing_grace.pdf) inspired an approximate beat contour. A transposed planted control ranked first in both searches. Compare the real contour to 39 shuffled three-beat block orders over all shifts. Fixed tempo ranked 14th for strings and 17th for vocal. Elastic timing ranked 5th and 28th. Both elastic searches preferred the same pitch rotation but an unrelated Auld Lang Syne scored fourth. Accompaniment, ornaments or the approximate reference could explain failure. Do not infer different tunes or accept a timestamp.

## Reproduction in the local pilot folder

Use fresh output paths. The archive ranges for winter-ann.bin and winter-tail.bin are bytes 310507741–312274694 and 515380038–517380037 of Schubert_Winterreise_Dataset_v2-1.zip. The loader verifies hashes. The 16 humming feature files from data/ChromaHum and data/ChromaSet are stored by basename with .data appended. Only numeric payloads are read, without executing pickle instructions. No external recordings used for these benchmarks.

    $r = 'D:/Opencode_/Moodify Restart'
    python -B "$r/check_winter.py" trial.json FI80 TR99
    python -B "$r/compare_bounds.py" trial.json compared.json
    python -B "$r/report_winter.py" compared.json
    python -B "$r/check_hum.py" hum.json
    python -B "$r/grace_contour.py" grace.json strings.wav vocal.ogg usa-solo.ogg syne-navy.ogg piano.ogg

Substitute the performer codes above for each trial. Archived local reports are winter3.json, winter2.json, bounds4.json, bounds5.json, hum1.json and contour2.json in table and experiment order. Keep R2 pending.
