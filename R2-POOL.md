# R2 pool size protocol

Freeze before replay. Use all 30 isolated queries from the earlier real and Canada studies. Recompute CPU and MuQ per recording once. For each query exclude its source and all known mates. Search every single unrelated recording alone and then the union. Add all mates together for a separate positive search. Keep dev36 maximum absent score margins unchanged. Compare pooled positive and absent results against each original pool using identical queries. Count accepted wrong targets even when another true target ranks later. This is a work identity stress test on reused recordings. It provides no independent timing truth.

## Decision

Restrict score margins to experimental review. A large lead over the next passage in a single recording can still select the wrong work. The six MuQ false suggestions arose from four queries. CPU produced 33 across 18 queries. These 318 comparisons reuse the same recordings and are dependent.

| Pool | CPU correct / wrong accepted | MuQ correct / wrong accepted |
|---|---:|---:|
| Single unrelated track, 318 searches |0 / 33|0 / 6|
| Original distractors, 30 searches |0 / 1|0 / 0|
| Expanded distractors, 30 searches |0 / 1|0 / 0|
| Original distractors plus all mates, 30 searches |8 / 1|8 / 0|
| Expanded distractors plus all mates, 30 searches |8 / 1|8 / 0|

Remaining cases were abstentions. Both methods withheld four expanded positive queries each where the top two proposals belonged to the correct work. Multiple valid versions can compete with each other. Earlier Canada results count two separate target directions per query. This test includes both mates simultaneously. The counts cannot be added to the previous evidence.

Replay with python -B r2_pool.py poolr2.json from the pilot directory using the Restart script path. Existing reports are read for summary. A fresh output path recomputes from r2cache, confidence1, real2.json and ev2.json. The script merges each track's top three nonoverlapping proposals by score. It retains the existing CPU query context and isolated MuQ embeddings. No training or default change. Independent natural timing and part balance validation remains open.
