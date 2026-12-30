# R3 instrument and transfer protocol

Freeze after inspecting the opening of Beethoven 9 movement 1, the overlap between [S3](https://github.com/iis-mctl/mctl-symphony-dataset) and [Hauptstimme](https://github.com/MarkGotham/Hauptstimme). This is an exploratory cross-annotation test. Use the first movement only to avoid uncertain repeat expansion and changing meters in the other movements. Treat qstamp as quarter beats in this 2/4 movement. Use the published times unchanged. No tuning on later passages.

1. Count consecutive same-theme changes of instrument throughout the Hauptstimme corpus. Keep exact lowercase single letters except x. Exclude tied start times, missing instruments, special labels and changes within an instrument family. Keep same-player and changed-theme controls. Count available audio timing links only at unique exact qstamp rows, never interpolate. Timings come from automated score alignment.
2. In Beethoven 9 movement 1 compare the designated part after each cross-instrument change with S3 melody carriers at that point. Compare all active vs melody vs newly melodic in the preceding one quarter beat. Retain misses. Report candidate sizes and singleton successes. Test changed themes too. Role continuity cannot by itself establish theme identity.
3. Evaluate fixed signal-independent rules on Beethoven 9 movement 1 numerical note annotations. Predict melody by highest current register and by current register plus motion and recent activity. Use anonymous part indices for features. No label fitting. Compare with the human-selected part at the same marks. Record timing and score-annotation limitations. No audio rendering, weights or training.

## Decision and results

Keep role changes as review candidates. A change of player is insufficient to infer the same idea. Automated identification from a recording remains open. No model training. The two new prediction models are fixed score-based rules. Both get the exact marked boundary. The second adds up to 12 semitones of recent movement and up to four points for recent onsets to current pitch. These choices are exploratory. No claim about salience or listeners follows from register alone.

The [Hauptstimme conventions](https://github.com/MarkGotham/Hauptstimme/blob/9309b15c44b8e1e8c5ebce5b88173a16f72dd243/docs/annotation.md) allow one selected carrier even under doubling. Across 96 annotation tables and 39 alignment tables spanning eight composers, the filter found 4,850 same-label changes across 91 movements, 1,020 different-label changes and 2,283 same-part transitions. 2,064 same-label changes had a unique matching alignment row with at least one nonnegative recording time. These counts include voices. Different instrument codes define changes, including changes between related instruments. Labels can cover broad thematic context or intervening rests.

### Beethoven 9, first movement

| Candidate rule | Includes chosen part / 168 | Correct as sole candidate | Mean candidates |
|---|---:|---:|---:|
| Any annotated role |167|0|13.83|
| S3 melody |158|10|6.10|
| S3 melody now but absent one beat earlier |54|18|1.10|
| Highest sounding part |87|57|1.38|
| Register plus movement and activity |76|56|1.26|

The first three rows use published role labels. Only the last two predict from note statistics. Neither identifies the selected part alone often enough for automatic use. This movement was inspected during design. No held-out generalization claim.

Follow-up diagnostic. At each marked boundary check the outgoing S3 part 0.001 quarter beats before and incoming part at the mark. Both carried melody in 120/168 same-theme cases and 7/11 changed-theme controls. Shifting the S3 check one beat earlier and later yielded 94 and 110 same-theme agreements. A stricter requirement that the old part leaves and the new part enters at that instant retained only one same-theme case and three changed-theme controls. Other simultaneous melody carriers are allowed. S3 supplies role corroboration only. Theme identity comes from Hauptstimme alone.

| Measure | Candidate | IMSLP 729208 | 484062 | 736777 |
|---|---|---:|---:|---:|
| 321 | First violin to first flute, same theme |492.45 s|580.71 s|628.21 s|
| 371 | First violin to first oboe, changed theme |573.39 s|668.59 s|726.23 s|

[Theme annotations](https://github.com/MarkGotham/Hauptstimme/blob/9309b15c44b8e1e8c5ebce5b88173a16f72dd243/data/Beethoven,_Ludwig_van/Symphony_No.9,_Op.125/1/Beethoven_Op.125_1_annotations.csv) and the matching alignment table give review locations. Times are machine aligned and require confirmation against each performance. No corresponding waveform was evaluated here.

## Reproduction

From the pilot directory follow R3-RESULTS.md for verified S3 tables. Save the recursive GitHub tree index for MarkGotham/Hauptstimme revision 9309b15c44b8e1e8c5ebce5b88173a16f72dd243 as main3tree.json. Run r3_theme_data.py, then r3_theme.py themes1.json and r3_transfer.py. The first evaluation verifies the pinned S3 numerical tables online in memory. A saved JSON replays summary counts. Use a new filename to recompute. Optional scripts leave previous R3 paths intact.
