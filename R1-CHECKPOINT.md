# R1 checkpoint A — evidence and decision

**Decision** Keep the CPU search for shortlist review. Withhold automatic recognition and R2. No model training. The controlled regression is complete. Independent cross-arrangement passage validity and the listening decision remain open. The project has no approved production accuracy target. Do not keep changing thresholds on these results.

## Reproduce

Run python -B check_r1.py in Moodify Restart. This offline regression checks old fixtures, silence, ambiguity, transposition, corrupted caches, two rates, deliberate interruption before atomic replacement, changed input and hop, channel power, frame edges, truncation and the 36 controls. Synthetic files are temporary. Use the following from the pilot folder for persistent evidence with fresh destinations.

    $r = 'D:/Opencode_/Moodify Restart'
    python -B "$r/check_diagnostic.py" dev36 0
    python -B "$r/check_diagnostic.py" reserved36 1
    python -B "$r/check_harmonic.py" harmonic1.json
    python -B "$r/check_sections.py" sections1.json
    python -B "$r/check_raters.py" raters1.json

No existing search was replaced. Omit these scripts to use the prior checkpoint. Local results remain with the pilot, outside the repository. Do not publish source recordings or research features. Python, NumPy and FFmpeg are the existing environment. The filtered-noise test is a diagnostic signal generator extending check_returns.py. It supplies no listener judgments.

## R1.1 clock

44.1 and 48 kHz passed. Analysis windows are 200 ms, channel powers are pooled separately and the final incomplete window is counted but excluded. Impulses checked frames of analysis 0, 31, 32 and 65 across the read boundary. Frame round trips include the last sample. Very quiet single-channel content fell below the active floor as expected. The WAV channel count does not guarantee a useful signal in both channels. No new codec-delay certification or automatic channel warning is claimed.

## R1.2–4 search and rejection

Six source families with 2.4–8 second marks, split 3/3 before testing. Matching compares each reference and independent empty query against twelve continuous 24-second target tracks in its split. Each family has a +3 semitone brighter replay, a new noise realization at 1.25, 1.5 or 1.8 times duration, a quieter layer behind an unrelated foreground, and a reversed pattern with the same backing. Clean parts retained. One synthetic author, known duration grid, no independent musicians. Neither titles nor marks of the targets enter scoring. One consistent pitch rotation per candidate, three nonoverlapping proposals total, both boundaries within 400 ms, review at existing exploratory 0.75. Empty queries are unrelated by construction. No independent listening audit of accidental resemblance.

| Split | Exact-length recall at three | Multiple durations | Correct reviews | Incorrect reviews | Empty queries withheld |
| --- | --- | --- | --- | --- | --- |
| Development | 6/9 | 9/9 | 6/9 | 0 | 3/3 |
| Reserved | 6/9 | 9/9 | 6/9 | 0 | 3/3 |

The table reports decisions for multiple durations. Exact length reviewed only three true transfers per split. All buried returns entered the wider shortlist and all failed review. Keep them available for inspection. Raising recall by lowering the cutoff on this small set risks admitting shared backing. The held-out families are now regression fixtures. Use new families to evaluate further revisions. For the earlier attack, tonal and alignment comparisons see R1-POOL.md, R1-VARIABLE.md and R1-PERFORMANCE.md.

### Listening sheet

Under reserved36 use 3-reference.wav 6.0–8.4 as the query. Compare 3-transfer.wav 3.4–5.8, 3-duration.wav 5.8–8.8, 3-buried.wav 5.6–8.0 and 3-decoy.wav 5.4–7.8. Compare 3-core.wav and 3-lead.wav separately to inspect masking. The buried score 0.565 is the important failure. The unrelated 3-empty.wav mark 5.4–7.8 produced no review. These are deliberately artificial test sounds.

## External evidence

[MSAF data](https://github.com/urinieto/msaf-data/tree/07290e631752967eeca821958c4b962307d98949), Nieto and Bello, Systematic Exploration Of Computational Music Structure Research, ISMIR 2016. Research-only evaluation using [SPAM features](https://github.com/urinieto/msaf-data/blob/master/SPAM/features/README.md). No training, commercial use, tuning or audio downloads. Use references in tree order, first 12 SPAM entries filtered for .jams (11 files) and every 36th SALAMI JAMS (33 files), basename prefixed by collection and hyphen. Feature archive compressed ranges 0–29999999 and 30000000–179999999 saved as spam-part.tgz and spam-rest.tgz. Only five complete matched feature records were evaluated. No incomplete member used.

First two upper-level annotations, duration at least five seconds, excluding silence and generic placeholders. Both endpoints agreed within 400 ms for 95/197 first-rater SALAMI sections on 22 dual-labeled tracks and 35/152 SPAM sections on 11. Eleven SALAMI tracks lacked a second upper layer. These are agreement counts. Only SPAM had paired frame features. Section returns require matching labels within each rater's own vocabulary at both positions. Search before and after the query using centered 400 ms pitch classes, fixed key and open-ended alignment. The reference comes from rater one with rater two corroborating. Correct requires both predicted boundaries within 400 ms of a corroborated repeat.

11/26 top results qualified, split 10/24 and 1/2 across two tracks. Three had no eligible repeat. A separate exploratory comparison allowing any pair and either annotation level yielded 24/123 over three tracks (15/61, 9/58, 0/4), with two ineligible. Pair selection and assignment of alternative repeats can affect this count. Both reports reproduced exactly. Repeated section labels can include musical variations and alternate valid returns. These dependent within-track probes cannot verify the same core in another arrangement or estimate open-set rejection.

## Amazing Grace and stopping rule

A harmonic salience variant combined four partials for candidate fundamentals from 110–880 Hz. The elastic New Britain contour ranked 26th of 40 orders in both recordings, while Auld Lang Syne ranked second. Fixed timing ranked 13th and 30th. The detector fails specificity. Keep the Grace result unverified. Accompaniment and the approximate contour remain competing explanations. The earlier false review on Winterreise song 19 remains a known regression risk.

**Next evidence required** Two independently annotated performances with exact core start and end, verified absence and same-backing distractors, permission for the recording use, and a listening judgment of the transfer, buried case and failure. Use family-separated evaluation. Until then the correct checkpoint outcome is to withhold claims. Cross-arrangement validity cannot be inferred by repeating synthetic trials or same-recording structure tests.
