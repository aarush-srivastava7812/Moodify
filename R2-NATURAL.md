# R2 natural returns in mixed performances

Keep CPU as the baseline. Reject automatic placement and keep the three-statement check experimental. No training or R3. [Protocol](R2-NATURAL-PLAN.md)

## Evidence

The [Marine Band guide](https://vmirror.imslp.org/files/imglnks/usimg/3/36/IMSLP474541-PMLP03235-53_StarsAndStripesForever.pdf#page=5) describes the trio returning under piccolo. The soft return in three existing performances measured 11–16 dB below the loud reprise in whole-mix RMS. This compares changed orchestration across performances of one march. The score cannot establish the level of a specific instrument or what a listener heard in each mix.

On 20 dependent five-second queries outside the development direction, searching preselected regions gave the following counts. Good means the quiet region won over all alternatives above threshold and the midpoint was within two seconds. Absent tests remove both returns, leaving the break and unrelated music. Loud counts wins above threshold when only the quiet return was removed.

| Method | Within tolerance searching quiet alone | Good | Wrong accepted timing | Absent false | Unrelated alone false | Loud |
|---|---:|---:|---:|---:|---:|---:|
| CPU |16|13|2|12|8|18|
| Frozen MuQ L8 |13|8|1|7|0|13|
| CPU low pass |16|14|2|8|8|12|
| L8 low pass |13|8|1|7|0|12|

A brighter competing line is only one possible problem. Filtering also changes the query and loses useful information. The four development examples do not calibrate a release threshold.

## Full recordings

The exploratory CPU check uses ten-second context, the best 100 starts per duration and shift, and a known three-statement form. Compare against the highest single score in that same search. Improvements cannot be attributed to filtering or to a model. The shuffled maximum is a heuristic, not a significance test.

| Target | Trials | Single hit | Proposed inside soft region | Within two seconds | False when masked |
|---|---:|---:|---:|---:|---:|
| Earlier performances excluding development direction |20|1|19|15|0|
| Fresh [Army Band performance](https://commons.wikimedia.org/wiki/File:The_Stars_and_Stripes_Forever_-_U.S._Army_Band.ogg) |12|0|10|0|0|

The Army proposals were 2.6–2.8 seconds late against the fixed RMS proxy. All four earlier proposed misses targeted Navy. Consistent offsets could reflect inaccurate level boundaries, differing section durations or a repeated figure. Preserve the misses. Independent beat or bar annotations are needed to distinguish those explanations. No time corrections were fitted.

Masking excludes overlapping windows from both real and shuffled searches. This simulates absence without producing an edited recording. No proposals across 24 full Rossini and Chopin trials or 72 additional trials across anthem, band, ragtime, early jazz and opera recordings. Only eight negative tracks and twelve repeated source queries. Another march sharing this form could still fool the check. A piece with fewer returns can be rejected by design.

## Broader cross-arrangement check

Reused [Utrecht CSV](https://www.projects.science.uu.nl/COGITCH/CSV/) numerical features. Of 42 evaluation directions, 16 across nine families had reference levels at least 3 dB below typical. The earlier shifted search found the work in 14, met the 400 ms timing criterion in three, proposed four incorrect locations and gave zero absent false reviews. Only one of twelve with corroborated offsets met timing. Quiet mixes are a proxy. These examples do not certify a naturally masked individual line. No independent cross-work validation of the three-return rule.

## Replay

Run from the private pilot directory with Restart scripts on the path. Use the existing frozen environment for r2_natural_cache.py natural1. Then run r2_natural.py natural1 natural1.json, r2_quiet_audit.py quiet1.json, r2_three.py three2.json and r2_army.py army1.json on fresh paths. Retained reports support check_r2_natural.py. The Army file army-stars.ogg has SHA256 DD719DFC8B91C764FAC10D766D9A3313E5D4EA6DED51843902A8AF2E2473DD02. Existing inputs include continuous1.json, offsets1.json and the earlier pilot collections. No product paths changed. To revert, omit these standalone scripts and follow R2-CHOIRS.md.
