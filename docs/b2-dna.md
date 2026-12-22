# B2 Song DNA backend, version 2

## Reproduce locally

Install the project with api, models and training extras. Keep the research data and weights local. See benchmarks/dna-models.json for source URLs and SHA-256 hashes. Place the files under data/ alongside Music4All-Onion musicnn.bz2, ivec.bz2 and the m4a-train.parquet and m4a-test.parquet metadata. Run python train_dna.py from the project root. The script checks the frozen data/dna-split.json and writes data/dna-results.json and data/dna.json. Use Start-Moodify.ps1 on the development machine. Elsewhere set MOODIFY_MODELS=data and configure MOODIFY_LIBRARY before starting api.analysis:app on loopback.

## Contract and owner checks

- GET /v1/dna/{code} uses a prepared recording. Try USUAN1400011. Compare publisher credits with model rankings. A missing exact match can reflect a vocabulary difference.
- POST /v1/dna accepts raw recording bytes. Check a familiar file, a damaged file, then the valid file again. The endpoint uses up to 16 sampled windows. Excerpt timestamps identify peak sampled responses, not verified events.
- Inspect groups for candidates, per-view estimates, thresholds and training priors. Estimates model tagging frequency. Calibration on Music4All may not transfer to uploaded audio. Voice screens vocal suggestions. Vocal jazz, screamo, ballad and rap are style associations, not direct technique measurements.
- Discogs-EffNet and Jamendo relative rankings and specialist scores are uncalibrated. DEAM and emoMusic regress positivity and activation on a 1 to 9 scale. Disagreement measures model spread. Missing heads are reported separately.
- POST /v1/dna/corrections accepts sha256 from the result, version 2, group, label and action (agree, reject or missing). GET /v1/dna/corrections/{sha256} reads the local history. Training never reads this directory.

## Evaluation

The historical artist split has 65,618 fitting, 11,469 calibration, 10,855 threshold selection and 20,420 evaluation recordings. The audit found 16,207 normalized artists and 105,519 artist/title families with no cross-fold overlap by those keys. Aliases and upstream overlap remain possible. Earlier experiments used this evaluation bucket. Treat it as regression evidence.

44 tags trained, 40 passed validation filters. Nine sparse labels were skipped. Macro average precision was 0.0301 for prevalence, 0.1557 for normalized MusicNN, 0.1573 for its square-root transform, 0.1577 for calibrated fusion, 0.1392 for i-vectors and 0.1732 for combined representations. Only MusicNN fusion is deployed for these heads because i-vectors are precomputed catalog features. Macro F1 was 0.1982. Brier loss improved over training prevalence for 41 tags.

Run python benchmarks/check_dna.py with PYTHONPATH=src and MOODIFY_LIBRARY pointing at the prepared catalog. Six publisher recordings yielded 4 of 16 eligible instrument credits in the first five ranks. Exact names allow plural and spacing differences. Median inference took 1.79 seconds. Mean absolute disagreement was 0.22 for valence and 0.48 for arousal. These are not errors against human ratings. This small single-artist check cannot establish general accuracy. Keep rankings experimental. Independent listener-rated emotion and vocal-technique recordings are still needed for accuracy claims.

## B2 follow-up evaluation

B2 remains open. The earlier six-track result above is the unadjusted baseline. The optional instrument-ranker.json uses ridge regression on log Jamendo scores to predict corrections. Only audio enters the ranking at inference. The score field preserves the original activation, ranking_score controls order and publisher_match is an exact normalized credit match. Keep the estimates experimental. Excerpts reflect the base head.

From 48 seeded development selections, 44 usable recordings yielded 47/113 original and 68/113 corrected eligible credits at rank five in five-fold tuning. A prior normalization attempt was rejected after it lost four hits in the second half. On 40 fresh songs the original ranking recovered 34/71 and the corrected one 42/71. The paired song bootstrap 95% interval for additional hits spans 0 to 16. The original six recovered 9/16 after adjustment. All songs are Kevin MacLeod recordings, and the measure excludes out-of-vocabulary instruments. It measures recall, not false positives. Aggregate gains can hide losses on individual tracks.

With PYTHONPATH=src and MOODIFY_LIBRARY set, run benchmarks/b2confirm.py then benchmarks/b2features.py with b2publisher and again with b2confirm as the respective argument. The frozen IDs are in b2split.json. Offline features use SoundFile and a four-second catalog duration tolerance, so this does not test upload acceptance. Run benchmarks/b2instruments.py to fit and with --confirm to evaluate. The locally enabled data/instrument-ranker.json is a copy of data/instrument-candidate.json.

The first 32 excerpts of the CHIME DEAM shard in benchmarks/b2emotion.py have listener-averaged song ratings. Run benchmarks/b2metrics.py for the analysis. Mean absolute errors on the 1 to 9 scale, valence then arousal, were 0.900 and 1.216 for midpoint, 0.493 and 0.573 for DEAM, 0.604 and 0.632 for emoMusic, 0.512 and 0.571 for the ensemble. Ensemble Pearson correlations were 0.862 and 0.879. DEAM training overlap is possible and independence of the other head is unverified. Source https://huggingface.co/datasets/ltuncay/chime-deam

For benchmarks/b2voice.py use the test parquet from https://huggingface.co/datasets/DynamicSuperb/VocalTechniqueClassification_VocalSet as data/b2voice.parquet. This repurposes the 200 examples for exploratory two-fold stratified cross-validation, then fits all examples locally. Do not claim an official benchmark score. Spectral features alone achieved 65.5% clip accuracy. The combination with MusicNN achieved 73.5%, macro F1 0.619. F1 by class was belt .67, breathy .82, inhaled 0, lip trill 1, spoken .50, straight .72, trill .52, trillo .38, vibrato .83, vocal fry .75. Only two spoken and five inhaled clips were present. POST /v1/vocal-technique accepts a raw 2.95 to 3.10 second isolated vocal excerpt and returns uncalibrated research scores. This does not validate full mixes or unknown singers. Next validation needs singer-disjoint performances, multiple publishers and independent emotion ratings.

## Multi-artist and singer-disjoint evaluation

This section supersedes the exploratory clip results above. The local API exposes the new instrument model under effnet_ranks.openmic, keeps the old Jamendo rankings for comparison, and uses singer-technique.json for isolated vocals. Emotion responses retain raw_mean alongside estimate. Model weights and audio remain local. All reported checks concern experimental models.

### Instruments

OpenMIC train and test excerpts joined to FMA artist IDs. A preliminary DynamicSuperb sample covered 333 excerpts by 180 artists. Those artists were excluded from the final test. The new model fitted 3,000 clips by 1,858 artists with 6,021 annotated pairs. Four-fold grouped validation chose among three logistic penalties on Discogs-EffNet features, then fitted probability mappings and selected thresholds on out-of-fold scores. There were 800 separate test clips by 502 artists with 1,631 annotated pairs. Unknown labels are masked. These splits cannot rule out upstream encoder overlap.

On the 15 shared classes the original, previous and new models recovered 332, 343 and 436 of 547 positives in the first five positions. Macro average precision was 0.740, 0.714 and 0.772. The new versus previous gain was 17.0 percentage points with a paired bootstrap interval of 12.4 to 21.6 points over 5,000 artist resamples. All 20 classes gave 515/700 top-five hits and 0.762 macro average precision. At class-specific thresholds 596 of 877 assessed predictions matched positives, out of 700 actual positives. Macro F1 was 0.728. These are short-clip benchmarks. Thresholds are experimental on long songs.

The 14 named FMA genres covered 307 clips. Another 493 had unspecified top genre. Jazz improved from 10/18 to 16/18, rock from 27/40 to 32/40 and electronic from 14/20 to 18/20. Classical declined from 25/28 to 22/28. Pop declined from 2/2 to 1/2. Per-genre samples are too small for broad claims.

### Vocal technique

The VocalSet official singer partition supplied 1,295 eligible recordings from 15 training singers and 441 from five different test singers. One central three-second excerpt per recording, ten techniques, minimum duration 2.95 seconds. Checked disjoint singer identifiers and audio hashes. Five-fold grouped selection compared five combinations of features and penalties. Training macro F1 rose from 0.632 with embeddings to 0.732 with spectral summaries and 0.741 with modulation features. On unseen singers the spectral baseline scored 71.9% accuracy and 0.712 macro F1. The modulation model reached 73.0% and 0.732. Inhaled F1 was 0.783, trill 0.609, vibrato 0.684. Singer accuracy ranged from 50.6% to 89.7%. The anonymous 200-clip study used the same source collection and is not an independent comparison. The endpoint is for isolated performances. Full-mix and separator artifacts are outside this validation.

### Emotion

Linear scaling fitted on the original 32 DEAM excerpts was checked on 64 different excerpts from two more shards. Mean absolute error fell from 0.635 to 0.612 for valence and 0.579 to 0.552 for arousal. Midpoint errors were 0.959 and 1.093. Pearson correlations were 0.756 and 0.839. This tests the scaling step. One underlying model learned from DEAM, so this is not independent validation of the entire pipeline.

### Reproduction

Run from the repository root with PYTHONPATH=src and the local research dependencies. Keep source licensing and attribution with each dataset. No audio or weights are bundled. The scripts below live in benchmarks/.

- Use fetch_singers.py, singer_features.py and singer_train.py with https://huggingface.co/datasets/ltuncay/chime-vocalset derived from https://zenodo.org/records/1203819 .
- Place https://os.unil.cloud.switch.ch/fma/fma_metadata.zip under data/. Save the test parquet from https://huggingface.co/datasets/DynamicSuperb/InstrumentCombinationRecognition_OpenMIC-2018 as data/DynamicSuperb.parquet. Run openmic_features.py and artist_eval.py 0.5 for the preliminary check. Then fetch_openmic.py, multiartist.py, train_openmic.py and check_openmic.py for https://huggingface.co/datasets/CPJKU/openmic . Use a fresh output folder for cached features if the corpus changes.
- Run b2emotion.py with shard arguments 0, 1 and 2 separately then validate_emotion.py. The final script saves the two local scale mappings.
- Inspect data/om-results.json and data/singer-report.json for per-class results. Restart the local backend after changing weights.

### Full-recording transfer check

Run benchmarks/full_song_transfer.py with the local B2 weights and b2confirm recordings. On the same 15 shared classes, the publisher-adjusted ranker recovered 37 of 46 eligible credits in its top five on 40 tracks. OpenMIC recovered 33. These recordings come from one composer and were used in earlier evaluations. The clip improvement did not transfer here. Retain the publisher ranking for full-recording comparisons and OpenMIC for short windows. The B2 implementation covers the planned experimental heads, confidence mapping and baselines. It does not establish commercial-song or regional accuracy.
