# R2 external validation and buried-copy review

## Decision

Retain CPU search as the reference and keep both learned routes experimental. Native-resolution MuQ with spectral confirmation merits further testing for copies hidden under another recording. Do not use it as an automatic claim about a different performance, an emotion or a listener's ability to hear a part. The tests found a strong sensitivity to search stride, speed and threshold transfer. No model training, weight changes, production switch or R3 work.

## Independent work recognition

The Library of Congress Citizen DJ [blues](https://citizen-dj.labs.loc.gov/loc-jukebox-blues/use/), [classical](https://citizen-dj.labs.loc.gov/loc-jukebox-classical/use/), [folk](https://citizen-dj.labs.loc.gov/loc-jukebox-folk-songs/use/), [jazz](https://citizen-dj.labs.loc.gov/loc-jukebox-jazz/use/) and [opera](https://citizen-dj.labs.loc.gov/loc-jukebox-opera/use/) public-domain collections supplied 43 candidate excerpts. The pinned inventory retains URLs, contributor metadata and checksums. Selected 22 distinct recording IDs, 1902–1921, two versions per title. One archive, five collections. The first four works supplied eight development queries, the remaining seven supplied fourteen evaluation queries. No work or recording shared between splits. Excerpts are from different artists or ensembles. The title is a weak label for the work. The selected portions need not contain corresponding phrases. Both directions reuse each work and the evaluation pool is larger than development.

Each 3.2 s query searched 13 other recordings then 12 after removing the other version. Count unique recording IDs. The threshold is the highest absence score on development per method, separately for work and mixture tasks. Results below use held-out titles only.

| Method | First /14 | Top three /14 | Right reviews | Wrong reviews with mate present | False reviews when absent /14 |
| --- | ---: | ---: | ---: | ---: | ---: |
| R1 scaled tonal | 5 | 8 | 4 | 0 | 0 |
| MuQ layer 8 | 3 | 7 | 2 | 2 | 2 |
| MuQ layer 11 | 4 | 6 | 2 | 1 | 1 |
| CPU and layer 8 agree | 3 | — | 2 | 0 | 0 |
| Spectral copy check | 3 | 8 | 1 | 4 | 4 |

Agreement removed both incorrect layer 8 suggestions, but CPU alone retained more correct reviews. The copy detector is inappropriate as a general work matcher. No new exact cross-arrangement labels were generated.

## Buried returns using real recordings

Here the query is a known inserted waveform. Alternate mixes use an unrelated insert at the same location and gain over the same background. Absence means removing the matching mix, retaining that decoy and the other beds. The fourteen held-out queries share six chosen backgrounds. The three levels reuse sources and candidate pools. Hits require correct mix and both endpoints within 400 ms. Shortlists are per recording. Level is RMS relative to the local bed before peak normalization.

| First-place hits /14 | Equal RMS | -6 dB | -12 dB |
| --- | ---: | ---: | ---: |
| CPU, 200 ms steps | 12 | 7 | 1 |
| Layer 8, 200 ms steps | 14 | 13 | 10 |
| Layer 11, 200 ms steps | 14 | 11 | 5 |
| Standalone copy check | 14 | 14 | 14 |

These insertions aligned exactly with the original grid. The standalone copy check incorrectly passed seven of fourteen absence trials at every level. The same negative beds recur. Original layer 8 passed 14, 13 and 6 correct reviews respectively with zero absence errors. CPU passed 10, 2 and 0 with one wrong review at -12 dB.

## Timing stress and error analysis

At a 73 ms offset, layer 8 fell to 7, 4 and 0 first-place hits. The 40 ms route scans every native frame. It recovered 14, 13 and 9, but passed two unrelated winners per level in absence trials. A secondary spectral check compares both halves near the proposed start at 10 ms resolution. The verification threshold is the largest such score on development negatives. On the shifted set this retained 14, 12 and 4 correct reviews without an incorrect review. A 4% stretch including pitch change dropped those counts to 12, 5 and 1. The separate coarse copy-only test scored 14, 13 and 11 first-place hits off grid. Local refinement raised these to 14, 14 and 12 but still produced one absence error per level. These are follow-up diagnostics on reused material.

## Locked transfer check

Kept both thresholds fixed (0.1836576759815216 and 0.037243658933186596). Used five different public-domain sources from the R1 library, previously unused by this MuQ benchmark. Chopin piano, Joplin, Rossini, 1917 jazz and the 2017 Sousa performance. Three marks per work, two gains, unrelated beds and different off-grid positions. Fifteen correlated cases per level.

| Level | First hit | Correct review | Wrong boundaries reviewed | False review when absent |
| --- | ---: | ---: | ---: | ---: |
| -6 dB | 15/15 | 12 | 0 | 0/15 |
| -12 dB | 11/15 | 5 | 1 | 0/15 |

Confirmation changed no decisions here. The error on the first piano mark selected the intended mix at 0.600–4.600 s instead of 1.113–4.313 s. Keep as a failure. Absence errors of zero on these small dependent pools do not establish safety at library scale. No tuning on this batch. A new collection of naturally obscured, independently timed performances remains needed for listener-level claims.

## Reproduction

See R2-EXTERNAL-PLAN.md for the initial plan and explicitly identified follow-ups. Run from the pilot folder, with the R2 environment from R2-RESULTS.md. Files under dj-pd are named by recording ID, hyphen and zero-based URL index with .wav suffix, using r2-sources.json. Only the prepared WAV and feature cache are local. The scripts refuse changed inputs and use fresh destinations. Existing evidence can be checked directly with check_r2_external.py. Below are the commands for an empty evidence folder with the same source files, model cache and environment.

    $r = 'D:/Opencode_/Moodify Restart'
    r2env/Scripts/python.exe -B "$r/r2_external_audio.py" external1
    python -B "$r/r2_external.py" external1 external1.json
    python -B "$r/r2_external.py" external1 external2.json
    python -B "$r/r2_offgrid.py" external1 external1.json offgrid1.json
    r2env/Scripts/python.exe -B "$r/r2_shift_cache.py" external1 shifted1
    python -B "$r/r2_shift_test.py" external1 shifted1 external1.json shift1.json
    foreach ($i in 1,2) {
        python -B "$r/r2_native.py" external1 shifted1 "native$i.json"
        python -B "$r/r2_confirm.py" external1 shifted1 "native$i.json" "confirm$i.json"
    }
    r2env/Scripts/python.exe -B "$r/r2_cross_cache.py" cross1
    python -B "$r/r2_cross.py" cross1 cross1.json
    python -B "$r/check_r2_external.py"

All 194 primary WAV inputs regenerated identically. Primary, native and confirmation reports reproduced from cached features. The later checks cover the stored results, not a new independent GPU extraction. No defaults changed. Omit the external scripts for the original R2 workflow.
