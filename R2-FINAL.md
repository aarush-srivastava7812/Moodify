# R2 final decision protocol

Before scoring any new work, compare the frozen dev36 margin with a catalog-assisted rule. For work identity, compare the highest score with the best different catalog work. Include five fixed background recordings (USA band, France Navy, Syne Army, Sabre and Post), excluding the candidate work. Never use the query work to make a decision. Abstain if a background recording wins or no competitor exists. This requires reliable catalog IDs. Do not infer a precise occurrence from a work score.

Use cached single and expanded predictions from the 30 earlier queries for development diagnostics, excluding the query recording and same-work background tracks through the existing negative pool. For new Anchors Aweigh performances use all available files, four five-second marks at fifths in each, all other versions as positives, and each of the five distractors alone as negative trials. For single negative trials compare with the other four background tracks. Positive searches include the same five distractors. Original margin compares nonoverlapping passages. Count accepted correct and wrong works and false absent suggestions. The independent unit is one new composition. Close this iteration regardless of direction. No default promotion without the pilot evidence.

## Decision

Reject the catalog margin for automatic matching. Close this development cycle with CPU shortlists for manual review and optional frozen MuQ comparisons. R3 stays paused. Reopen validation only with independently annotated data. The engineering comparison is complete. The evidence requirement for natural passage placement remains unmet.

| Dataset | Method | Accepted correct, original to catalog | Accepted wrong on present, original to catalog | Single unrelated errors, original to catalog |
|---|---|---|---|---|
| Earlier 30 queries | CPU |8 to 11|1 to 2|33 to 8 of 318|
| Earlier 30 queries | MuQ |8 to 11|0 to 3|6 to 18 of 318|
| New 8 queries | CPU |0 to 0|0 to 0|0 to 1 of 40|
| New 8 queries | MuQ |0 to 0|0 to 0|1 to 0 of 40|

The held-out CPU ranked a mate first in 3/8 and in the first three in 6/8. MuQ reached 1/8 on each measure. Both rules abstained on all positive searches. The earlier four withheld cases per method with two correct proposals included repeated windows from the same recording. Across all earlier positive queries, only two MuQ queries and zero CPU queries had two distinct correct recordings in the first two positions. Grouping suppresses competition from repeated wrong passages too. The extra risk outweighs the gain.

The single-track experiment adds reference competitors, so the proposed method needs access to a background collection. Earlier negative pools were constructed with known mates removed, which limits deployment conclusions. For expanded queries, the diagnostic also uses the remaining unrelated track winners to find a competitor beyond the shortlist. Use the result for rejection of this design only.

## Evidence and replay

New recordings in local filename order are [AnchorsAweigh brass recording](https://commons.wikimedia.org/wiki/File:AnchorsAweigh.ogg) and [2009 Quebec Navy Band performance](https://commons.wikimedia.org/wiki/File:Anchors_Aweigh_(2009).oga). Two additional requests returned HTTP 429. The available pair tests one unseen work with catalog labels. Neither arrangement change nor instrument levels nor corresponding passage boundaries were independently verified. Eight windows cannot count as eight independent works. The pilot false-claim bound cannot be established. Future evidence must include independent work splits, paired passage marks, original part gains and wrong-repeat controls as specified in R2-CLOCK.md.

Use anchor0.ogg and anchor1.ogg in the private pilot folder. SHA256 values in order are 02e5d7e4399f6900a08c0e0560fbd7af815c097ced5fb3e353eb059cc59b5ba8 and 0cf8a5fbe5b9522ff625099bdc23e403d66f9299a5b867c11f8f55b65a88182d. Run r2_final_cache.py anchorcache1 in the frozen environment, then r2_final.py anchorcache1 with the research interpreter. Requires confidence1, poolr2.json, ev2.json and the five background tracks. Subsequent runs summarize saved predictions. Output lists total, original correct, original wrong, catalog correct and catalog wrong. These optional scripts do not change the existing search.
