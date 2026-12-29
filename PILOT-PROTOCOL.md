# Moodify · Pilot protocol for recurring musical ideas

[Delivery plan](IMPLEMENTATION-PLAN.md) · [Evidence and dependencies](PREIMPLEMENTATION-REVIEW.md)

**Draft for review before implementation.** Settings below are initial experimental choices. Record changes and why they were made before opening reserved examples. No results are claimed.

## 1. A reproducible question

Given a human-marked musical phrase in an authorised recording, locate independently performed returns of its core in other cues. Produce at most three distinct proposed spans or an explicit no-match decision. Each proposal includes timing, the strongest supporting feature, the strongest competing explanation and the location where the match weakens. Do not name a character unless a separate source supports it.

Keep three tasks separate. **Location** asks whether the idea is present at a time. **Identity** asks whether it is musically related. **Association** asks whether it points to a story entity. This pilot scores the first two. A new instrument and a new dramatic purpose can coexist with the same idea.

## 2. Establish reference material

### Smallest useful listening check

Use one original idea with a clear beginning and ending, an independent return in a different timbre, a second return behind another part, a same-accompaniment example with a different tune, a same-player example with unrelated material and a separate query with no return. Preserve isolated sources if available. Put returns inside longer passages with different intros and endings. Hide filenames, ordering, text credits and family IDs from retrieval.

An author can review a first set alone. Label it a method check. For a blind claim use independent judgments. If only a mixed recording is available, one within-piece recurrence and two near misses can exercise the review procedure. They do not validate cross-arrangement search. A digitally shifted copy checks time and pitch mechanics only.

### Diagnostic collection · 36 passage instances

| Group | Count | Design |
| --- | ---: | --- |
| Reference | 6 | Six original idea families, three with cores about 2–4 seconds, three about 5–10 seconds. Choose continuous takes with meaningful surrounding context |
| New source | 6 | Replay each idea in a contrasting timbre. Keep timing and key close to the reference where practical |
| Time change | 6 | Independent performance with a different duration. Include ratios near 1.25 and between 1.5 and 2. Mark any inserted material |
| Background return | 6 | Move the same idea behind a new prominent line. Preserve the verified part and accompaniment to locate extraction failures |
| Look-alikes | 6 | A related surface without the target idea. Include same backing, same rhythm and same source decoys across families |
| Empty queries | 6 | Six independent ideas without another true occurrence in the permitted search pool |
| **Total** | **36** | Controlled diagnosis only |

For each reference, add controlled variants as needed to isolate one change at a time, including transposition, altered start position and an omitted phrase. Count synthetic variants separately and group them with their parent. Use independent real performances to assess combined changes. Keep the empty-query check honest by reviewing the entire search pool for accidental returns.

Use three families for development and three behind a lock. Split decoys by parent and empty queries independently. Keep at least one short and one longer family on each side. No held-out passage may be heard while tuning. Build development and reserved retrieval pools separately. Preserve the IDs of every mix, take and performer connected to a parent. When a single author supplies everything, this is within-author validation. If revisions use a reserved failure, retire that batch to development and obtain a fresh test.

### Why the previous top-25 test would mislead us

In a toy list with 36 pre-cut passages and the query removed, a random ranking places any given return in its first 25 with probability 25/35, about **71%**. If exactly three returns exist, a random top 25 contains at least one with probability 1 − (10 × 9 × 8)/(35 × 34 × 33), about **98.2%**. With separate development and reserved pools the list could be even shorter. These calculations illustrate a pre-cut ranking problem. Continuous audio search has many more correlated windows and needs an empirical chance baseline.

Therefore score first place, first three, reciprocal rank and the specific decoy comparisons on the small set. Do not certify candidate recall at 25 here. For the later search trial, use a separately reviewed, continuous collection containing at least 100 distinct plausible candidate locations per query and at least 30 independent no-return queries, or label it exploratory. These are planning floors. Run shuffled-ranking controls after deduplication and compare against a simple, fixed-length time search on the identical pool. Report pool size and reviewed hours.

## 3. Human annotations before model output

A reviewer first listens without character labels or other reviewers’ answers. Mark an essential core and an optional outer context. Listen to the candidate independently, then to the pair. Record whether the relationship survives a change of sound colour or accompaniment and what would make the judgment wrong. Allow an uncertain answer.

| Field | Required decision |
| --- | --- |
| Recording and take | Exact version, local identifier, original rate and duration, permission to analyse, edit and share separately |
| Query and candidate core | Start inclusive and end exclusive in source frames plus displayed seconds. Mark uncertain start or end ranges |
| Musical relationship | Independent same core, fragment/development, shared backing only, similar surface only, duplicate, unrelated, disputed or unknown |
| Change type | Key, timbre, duration, ornament, role, new counterline, re-harmonisation or combination. Separate observed from reported |
| Evidence | Pitch movement, relative onset pattern, characteristic rest or return, verified source, conflicting evidence and alternative interpretation |
| Provenance | Reviewer, review order, date, material heard, annotation revision and optional creator statement after the blind pass |

Primary positives are independent returns of the same core. Score fragments separately. Duplicate edits are excluded and reported. Do not silently treat an unreviewed region as negative. For unresolved judgments, show the result on judged material and a conservative range under alternate treatments. If reviewers disagree on identity, review their rationales before changing a model. Publish agreement counts and median endpoint disagreement separately.

### A blank review sheet for the first family

Complete the musician’s reference first and keep it hidden from the search. The identifiers below are placeholders. None of these recordings or results is claimed to exist.

| ID | What belongs here | Essential evidence to record | Expected treatment |
| --- | --- | --- | --- |
| Q01 | Independent query performance | Recording, start/end, core, what to follow | Remove this occurrence from results |
| R01 | Same idea played by a new source | Core time, changed timbre, what survived | Full match if reviewers agree |
| R02 | The idea under a different lead | Clean part reference and full-mix time | Full match, report whether isolated help was needed |
| D01 | Same backing with a new tune | Backing-only comparison and the point of divergence | Reject as a melody claim |
| D02 | Same performer, unrelated phrase | Independent musical reason it differs | Reject |
| N01 | A different query without a return | Exact reviewed target pool and exclusions | No confident answer |

For each judgment record a first impression, any revision after hearing the clean part, and the final reason. Keep the search input separate from the answer key. Evaluate original audio only before disclosing isolated sources. The R02 result after a hint measures guided recognition.

## 4. Reference experiments

| Run | Change from reference | What it isolates |
| --- | --- | --- |
| A | Randomised distinct locations and a trivial same-length tonal comparison | Chance and an inexpensive baseline |
| B | Marked movement and relative timing from the underlying part, with the same sequence matcher used in C | Can the matcher recognise the intended relationship if given clean evidence? |
| C | Automatic estimates on the verified part, then the full mix | Extraction versus masking. Keep these two results separate |
| D | Multi-length pitch-class and rhythm proposals separately, then their union at matched cost | Whether each view adds unique correct candidates |
| E | Reuse D’s frozen candidate list and compare fixed, subsequence and partial alignment | Gains from verification without changing search coverage |
| F | New MuQ proposals added to D, then a separate trial using MuQ only on D’s list | Whether the learned model discovers missing material or merely reorders it |
| G | Repeat the best development configuration on hidden examples and a larger continuous pool | Generalisation under frozen settings |

Use a five-second-only run alongside the multi-length search. Compare fixed time with optional beat-relative timing independently. Perturb a query boundary by ±250 ms and ±500 ms. Shift an identical event from the centre of a feature chunk to the overlap and near the tail. Record whether the distinct hit changes. For a negative control, remove the motif from an authorised multitrack while leaving the backing. A high score that persists is a clue about the feature being matched.

### Candidate and final scoring

1. Log the raw proposed spans and their proposing methods. A proposal needs a comparable-length window. A whole-track result is not a successful location.
2. Exclude the reference itself, overlapping copies and known duplicated edits before ranking. Starting rule for duplicate proposals is temporal intersection over union (IoU) ≥ .5 in the same recording and compatible mapped core. For nested lengths, also merge if both map the same core within the annotation tolerance. Preserve adjacent independent repetitions. Fix this rule before testing.
3. For shortlist recall, use the unpadded proposal and require at least half of the reference target core to be covered and at least half of the proposal to lie within that core. Search may use extra margins only after shortlisting. Log coverage by each branch, then the union at a common K.
4. For final results, match distinct predictions to reference cores one-to-one within each recording. Assign highest ranked predictions first to the unmatched eligible reference with largest IoU. Use IoU ≥ .5 as primary and .3 as a sensitivity check. Report start and end errors in milliseconds and relative to core duration. A correct target cue at the wrong time remains a miss.
5. For each positive query record first-place success, success in the first three and reciprocal rank with zero for a miss. Also count how many distinct returns were recovered. A system finding one easy return and missing all other returns must be visible.
6. For absent queries record the fraction with any incorrect claim. Count false proposals per query-hour only over exhaustively reviewed audio. Separately report rejections, unjudged locations and confidence. Pool by family before averaging so a long recurring theme cannot dominate.

The focus on precision and recall follows the problem of [rare positives](https://journals.plos.org/plosone/article?id=10.1371%2Fjournal.pone.0118432). Separate temporal coverage from identity in the spirit of [sound event evaluation research](https://arxiv.org/abs/2010.13648). These are project-specific scoring choices rather than a claim of reproducing a published benchmark.

### Suggested gates to agree before the larger trial

- Candidate recall at 25 ≥ 80%, with the search-pool minimum met. Report results separately under five seconds, under masking, and at large duration changes.
- Hit in first three ≥ 70% of answerable queries with abstentions counted as misses. Beat the fixed-length baseline at the same false-claim budget. Never hide a failed subgroup behind the average.
- A false claim on ≤ 10% of empty queries. Publish a one-sided 95% upper confidence bound as well as the observed fraction. To assert the rate is below 10%, require the upper bound below 10% on independent cases. Zero failures in 30 independent queries gives about 9.5%. One failure in 30 already needs more evidence. Related examples are not independent.
- For a costlier model, propose a minimum gain of five percentage points in candidate recall or hit@3 at matched risk. Report paired changes by family and uncertainty. On the diagnostic set use the actual cases rescued and damaged, not a percentage gate.
- If the collection is small, a claim remains exploratory. A strong demo can still proceed to owner review with its limitations visible. A benchmark is never a condition for the owner to hear an example.

## 5. Failure report for every missed query

Record the first broken step, one alternative explanation and the smallest next experiment.

| Observation | Likely issue | Next comparison |
| --- | --- | --- |
| Reviewers disagree even with context | Ambiguous idea or unclear core | Separate fragment from full match and recheck without titles |
| Marked events fail | Representation or matcher | Inspect relative movement, rhythm and path constraints before adding a model |
| Clean part works, mixture fails | Dominant line or masking | Compare pitch-class, multiple active pitches and targeted separation before search |
| Candidate was present but fell in rank | Length, shift, scoring or competing evidence | Replay the identical candidate set through alternative alignments |
| Only the backing survives removal | Confused accompaniment with identity | Reclassify the evidence and add the decoy to development |
| Correct sites occupy several result slots | Duplicate suppression | Compare mapped cores and check adjacent repetitions |
| False positives increase with catalogue size | More chances for spurious matches | Calibrate on same-size negative pools and measure the best score per query |
| Model improves ranking but nobody hears the proposed link | Weak explanation, cueing bias or creator-only lineage | Compare blind listening, cue-only replay and guided replay |

A demonstrated failure is useful. Promote changes only after recording which error they fix, which earlier examples regress, and whether resource cost changes.
