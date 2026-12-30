# R3 first checkpoint

R2 independent passage and level validation is deferred by owner decision. R3 uses role annotations and original controlled signals. No training occurred. [Plan and sources](R3-PLAN.md).

## Role changes

All 364 pinned S3 texture tables passed Git blob checks. Five Dvorak movement 1 rows used undocumented labels (four rhyth-n spellings and one melody). Exclude those rows as unknown. Beats use dataset coordinates. Scores below use the preceding three known labels from the same instrument, with gaps excluded. The first work is development. The other three are held out by symphony.

| Work | Eligible instrument beats | Multiple roles / all labeled beats | Copy last macro F1 | Majority macro F1 | Majority exact changes |
|---|---:|---:|---:|---:|---:|
| Mozart 41 |52683|16863 / 58562|.978|.957|0 / 1571|
| Beethoven 9 |126366|42406 / 135540|.984|.968|7 / 2892|
| Dvorak 9 |50478|13844 / 54790|.974|.947|0 / 1872|
| Tchaikovsky 6 |64981|20515 / 70253|.983|.966|3 / 1612|

Persistence misses every change by construction. Majority recovers 10 of 6376 held-out changes. Both depend on prior ground truth. Reject smoothing alone as evidence of a handoff.

Review candidate from dv1 at beat 248, comparing centers 247.5 and 248.5. Violin 1 and 2 move from melody to rhythmic support. Cello and double bass do the reverse. The annotation establishes a role exchange. A new phrase could begin there. Independent idea identity is unknown.

## Controlled signal test

Across 24 seeded trials, the clean-source query rule gave precision .9894 and recall 1.000 against programmed carrier labels. It recognized both sources in 120/120 overlap frames and neither in 238/240 absent frames. The first B detection and A release occurred in the correct 200 ms bins in 24/24 trials each. Energy selection yielded .395 precision and .451 recall. Highest dominant frequency yielded .386 and .500. Ties select both. These baselines always select a source, so they cannot reject absence. A continues pulsing when its reference ends and a shifted decoy begins. Repeated random bins can match accidentally.

The mixture passed only 153 of 720 present frames and zero of 240 absent frames. The query uses known phase in the pattern cycle, identical bin spacing and synchronized frames. This advantage limits transfer to real instruments. The comparison tests carrier identity. General melody, rhythm and harmony recognition from audio remains open.

## Decision and reproduction

Checkpoint C remains open. Require independently checked theme links and roles, clean-part features, and synchronized mixture evidence before enabling handoff explanations. No separator integration in this Restart experiment. Ask before training. Keep B4 separate.

From the private pilot folder obtain the recursive Git tree index for iis-mctl/mctl-symphony-dataset revision f845a46314fc603259bbe9bdf773a7bb2d235295 as s3tree.json. Run r3_labels.py to verify or fetch the texture CSVs. Then run r3_roles.py and r3_handoff.py with Python and NumPy. The role script prints precision, recall and F1 in melody, rhythm, harmony order. All scripts are optional and independent of the R2 search.
