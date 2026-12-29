# R1 decision record

## Decision

Close the CPU baseline investigation with a negative result for automatic passage matching. Keep ranked suggestions for research. Do not promote a single timestamp, infer a feeling from a recording, lower review thresholds or train a model on these predictions. R2 has not started. The owner listening review is complete. Independent human verification of exact cross-arrangement endpoints remains unavailable. That limitation prevents a validation pass even though the engineering experiment has a decision.

## What the owner heard

Use pair_dimensions.py on the delivered comparisons. Musical correspondence uses centered 200 ms pitch profiles resampled to 32 positions and one constant rotation. Acoustic resemblance uses normalized long-term spectral energy in 24 bands plus a separate RMS difference. Neither is a probability. Perception and emotion are the owner's reported judgments only. Missing judgments remain empty. Progression combines the reported impression with the change in mean frame level from the first to last third. Clip cuts and instrumentation can change all these measurements.

| Pair | Pitch cosine | Spectral cosine | Listening evidence |
| --- | ---: | ---: | --- |
| 1 | .34 | .70 | Shared victory and energy despite parade versus song |
| 2 | .16 | .98 | Almost identical to the owner, possibly a continuation |
| 3 | .18 | .59 | Beginning versus ending. Levels rose 4.1 dB and fell 4.7 dB respectively |
| 4 | .51 | .77 | An audible difference without clear recognition of the buried pattern |
| 5 | .34 | .59 | Owner emphasized loudness. Earlier integrated measurement differed by 1.9 LU |

Pair 2 and pair 4 reverse order depending on the question. Preserve the distinction. Pair 3 does not establish an Amazing Grace correspondence. No emotional classifier or pooled score is warranted. The earlier six controlled families and 24 new synthetic families remain regression material. See R1-OWNER-REVIEW.md and R1-LISTENING.md.

## External cross-arrangement test

See R1-CONTINUOUS-PLAN.md for the protocol written before the continuous search. Source is Bountouridis and Van Balen's [Utrecht Cover Song Variation dataset](https://www.projects.science.uu.nl/COGITCH/CSV/). The authors grouped corresponding excerpts across versions. This test uses their numerical analysis, with no external recordings or MIDI. The project previously inspected section retrieval on these families. Only the continuous test and full track features are new. This is not a fresh corpus.

Of 243 usable excerpts and 200 full analyses, 92 excerpts had a unique supported same-recording location using timbre landmarks. The other 151 were unavailable for scoring. Of those linked, 73 had an eligible alternate recording. The development set had 31 directed comparisons across 10 families. Evaluation had 42 across 17 families. A family can contribute multiple dependent queries. Coverage is selective. Neither a low-error subset nor the 42 queries represent all songs.

Each excerpt searches an alternate full track and one unrelated full track with no reference boundaries supplied to the matcher. Repeat without the alternate. Compare centered pitch profiles at fixed key and with one shift using subsequence alignment. Set each review threshold to the maximum unrelated development score (0.369389 and 0.486295). These are research settings. Count withheld items in the denominator.

| Evaluation over 42 queries | Fixed | Shift |
| --- | ---: | ---: |
| Right recording ranked first | 30 | 35 |
| Right recording and both endpoints within 400 ms | 2 | 4 |
| Right recording and interval overlap at least half (IoU) | 4 | 9 |
| Sent to review | 19 | 18 |
| Wrong recording sent to review | 1 | 1 |
| Both endpoints within tolerance and sent to review | 2 | 2 |
| Unrelated track sent to review when alternate removed | 6 | 1 |

A separate post hoc check searched by loudness contour. It located 67 of 92 starts within 400 ms of the timbre estimate. The timbre locator passed zero of 92 unrelated controls. In the 22 evaluation trials with corroborated starts on both sides, the shifted method selected 19 right recordings but only one interval met both tolerances. Both checks share segmentation and use supplied clip duration for the end. Neither supplies independently heard endpoints. Other repetitions may be musically correct while missing the specific annotated occurrence. No single explanation for the errors has been established.

## Reproduction and scope

Run python -B check_r1.py in the restart folder for offline regression. For the external audit use the local pilot directory, R1-listen and the two ranges described in R1-LISTENING.md plus Data.zip bytes 3399174–20997764 inclusive saved as csv-songfeatures.bin. All three hashes are checked. Use fresh report names.

    python -B "D:/Opencode_/Moodify Restart/check_r1_decision.py" decision1.json

The regression checks consistency, not an accuracy pass. For rollback omit these additive audit scripts. No defaults, model weights or B4 files changed. Keep the existing no-return controls. Reopen the accuracy claim only with independent full-track start and end labels including alternative valid returns and no-return judgments. The next technical question is whether a new representation improves passage localization at matched false-review risk. No repeat of the five owner judgments is needed.
