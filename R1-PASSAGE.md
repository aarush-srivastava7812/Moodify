# R1 passage verification

Optional CPU experiment. The original search and its defaults are unchanged. Run from the public pilot directory with the Restart scripts on the indicated path. Use fresh report filenames.

    python "$restart/verify_passage.py" usa-band.ogg usa-solo.ogg france-navy.ogg --at 10 --cache features
    python "$restart/check_timing.py" . --cache features --out ballroom2.json
    python "$restart/check_timing.py" . --cache features --asap --out asap1.json
    python "$restart/check_grace.py" grace40.json
    python "$restart/replay_context.py" replay1.json

Replay reads independent.json, distractors.json and context-dev2.json from check_context.py in default, --distractors and --development modes respectively. Follow R1-CONTEXT.md for recordings. The verification.decision field supersedes the original decision for this experiment. Use refined times only for review. Never promote these estimates to labels.

## Decision rule and known failures

Three overlapping 20-second windows vote in each direction. Require two votes each way and five overall. Forward agreement requires the same shift and both bounds within 0.81 s. Reverse agreement requires the inverse shift and midpoint within 1.2 s. A 200 ms local alignment searches within 1.2 s of coarse bounds. Disagreement over 0.81 s produces ambiguity. Near edges there may be too few distinct windows to qualify. The checks share frames and are dependent.

The Army Band to Caruso error had only one reverse vote. A vocal to unrelated piano error at 60 s survived two votes each way. Both informed the final thresholds. On replay, 10 of 12 anthem and Auld Lang Syne searches retained correct-work suggestions, one became ambiguous and one remained withheld. All 33 absent-work searches were withheld, including six Grace controls. These are development results.

## Known timing tests

Download only [Ballroom beat labels](https://github.com/CPJKU/BallroomAnnotations/archive/refs/heads/master.zip) as beats.zip and [ASAP annotations](https://raw.githubusercontent.com/fosfrancesco/asap-dataset/master/asap_annotations.json) as asap.json. Keep local for research. Input SHA-256 values in order

    c960ae5c69a30c4fddf1331577e57b11a7fc68d84f3d65dbd79a962041a1c81e
    02e4b80f0a78150d1bd0fc21c9cee72ed65a61710c1b1f84368c52216b3e0ff7

Sample 32 curves across median beat intervals from 692 eligible Ballroom files and 109 eligible ASAP directories. Each beat advances half a second in a public-domain recording's pitch features. The target endpoints are beat indices 20 and 30. Each test includes a different-work distractor and repeats with the distractor alone. ASAP uses four other recordings and was run after freezing the thresholds. Only the timing curves are fresh. Negative trials reuse recording pairs and never use the curves.

| Set | Correct reviews / present | Both endpoints within 400 ms before / after among reviews | Median larger endpoint error before / after | False reviews / absent |
| --- | --- | --- | --- | --- |
| Ballroom development | 30/32 | 26 / 30 | 260 / 96 ms | 0/32 |
| ASAP held out | 31/32 | 28 / 31 | 235 / 106 ms | 0/32 |

All reviewed intervals exceeded or met 0.5 intersection over union before and after. The ASAP miss stretched 5 s to 16.67 s, outside the alignment slope range. The wrong recording ranked first and was withheld. These feature warps test timing under tempo changes. They cannot establish real cross-arrangement phrase accuracy or general false positive rates.

## Amazing Grace

The strings MP3 has 216 trailing bytes after the last full frame. Strict decoding of the first 6691278 bytes yielded exactly the WAV samples already used. All six original searches still abstain. The six best vocal alignments disagree on pitch rotation and chronology.

A 40 s context (same 7.6 s lead where possible) ranked vocals first 2/6 times and suggested none. In reverse, strings ranked first 6/19 times. The one correct-work proposal at vocal 150 s mapped to strings 28.8-31.6 s. It had two forward votes and zero reverse votes. The vocal 30 s mark pointed to Caruso with and without strings present and had one forward vote and zero reverse votes. The verifier withheld both. Keep this longer search experimental. Four additional performance downloads were rate limited. No new performance labels were obtained.

Keep R2 pending independently marked phrase boundaries and unrelated examples on fresh performances. No training.
Run the Grace scan before replay, which also reads grace40.json.
