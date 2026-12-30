# R3 closure protocol

Compare fixed rules on S3 instrument-beats. Mozart is development, Beethoven 9 was explored previously, reserve Dvorak and Tchaikovsky as whole-work checks of the new rules (labels previously summarized). No parameter selection on evaluation results. Reference rule assigns melody to highest register, rhythm on integer beat attacks, harmony for durations of a quarter beat unit or longer (one crotchet). Alternative uses upper quartile register with recent motion, rhythmic repetition with synchronized attacks, and sustained or synchronized slower activity. Use up to four preceding beats. Score every labeled instrument beat including empty predictions. Report per-role PRF, macro F1, exact multi-role matches and exact set changes. Keep claims restricted to annotated parts.

Add example-guided spectral masking to the previous 12 real-source mixtures. Use separate vocal and band recordings as templates. Predict dominant energy at 250 ms resolution. Compare against original HDemucs predictions and raw mixture template similarity. Count direction-matched changes within one frame. Evaluate B after the programmed switch and reverse direction. No audio exports. Stop after the registered comparisons. Require improvement on both reserved works and independent audio confirmation for automatic claims.

Owner approved three local classifiers. Before fitting, fix one L2 logistic model per role using only Mozart beats with features. Standardize using Mozart mean and population deviation, minimize mean binary log loss plus 0.01 times half the squared slope norm, intercept unpenalized. Use 30 Newton steps and probability >= 0.5. Keep missing beats as empty predictions. Freeze before other works. No tuning after evaluation. Prior rule outcomes are known, so work isolation applies to fitting only.

## Decision

Close R3 as a research comparison with Checkpoint C unmet. Retain the simple rules for inspection and HDemucs base for experimental balance estimates. Reject automatic handoff claims. No further tuning on this set. Future validation requires synchronized parts and independent performer, theme and role marks in unfamiliar mixed performances. The R2 natural arrangement requirement remains deferred.

### Part recognition

All 16 movements and 364 tracks matched by instrument name. Every labeled instrument-beat contributes to evaluation. Empty event windows (Mozart 6175, Beethoven 22388, Dvorak 6467, Tchaikovsky 12881) may include rests inside annotated spans. Features cover the full current beat, so results are offline. Melody, rhythm and harmony receive equal weight in macro F1.

| Work | Simple | Context | Logistic | Melody F1, simple / context / logistic |
|---|---:|---:|---:|---|
| Beethoven |.4520|.5463|.5692|.2640 / .4645 / .6430|
| Dvorak |.5227|.5713|.5947|.3879 / .5101 / .6260|
| Tchaikovsky |.4663|.4978|.3930|.4236 / .5082 / .5411|

The three classifiers used 52387 Mozart instrument-beats. Tchaikovsky harmony recall was .1563. Exact simultaneous-role recovery on Tchaikovsky fell from 2367 simple to 610 logistic of 20515. Exact changed sets (simple / context / logistic) were 457 / 562 / 733 of 2927 Beethoven, 486 / 328 / 541 of 1892 Dvorak and 200 / 247 / 223 of 1640 Tchaikovsky. These include all adjacent labels without the earlier three-beat history filter.

### Transition audit

At the 168 marked Beethoven transfers, check predicted melody on the known receiver beginning at the first integer beat at or after the mark until the next mark. Two cases lacked a usable grid start. Count an exchange only when the old part was melodic immediately before the grid start and ceases by the receiver's first positive beat.

| Rule | Already positive | New within one beat | Later | Missed | Exchange subset |
|---|---:|---:|---:|---:|---:|
| Simple |65|34|10|57|25|
| Context |100|32|9|25|5|
| Logistic |137|13|10|6|5|

Already-positive receivers can be doubling or false alarms. The grid can also straddle a transfer. These are conditional checks at supplied positions. They cannot establish spontaneous audio detection or prove theme continuity.

### Example-guided separation

France Navy and the pilot vocal recording supplied six-second independent spectral examples. Compare square-root power template similarity with a fixed per-frequency ratio mask on identical inputs. Actual source changes are matched once in the same direction within 250 ms.

| Method | Balance macro F1 | Changes matched / proposed, 31 actual |
|---|---:|---:|
| Raw similarity |.5995|12 / 57|
| Example mask |.6418|14 / 73|
| HDemucs base |.9716|25 / 30|
| HDemucs Plus |.9535|23 / 29|

The mask adds false transitions. The test uses constructed switches between real recordings. Broad voice versus accompaniment estimates do not resolve individual orchestral players.

### Replay

Use the pilot directory, prior R3 labels, theme tables, and mix3 reports. Run r3_aggregate.py with the pinned S3 index, then r3_part_rules.py. The one authorized fit used r3_logistic.py fit mozart3.json. For replay use r3_logistic.py evaluate mozart3.json and r3_delay.py mozart3.json with the retained local model SHA256 0c23107dbc7e4481369216ec97875b8517cbf7508f3c7fdb1147fd559d57d325. Run r3_guided.py with the R2 Python environment. No weights or data committed. Further training requires approval.
