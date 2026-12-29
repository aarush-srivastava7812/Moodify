# Moodify · Detailed implementation plan

**Draft for owner review. No implementation has started.** This plan supersedes the earlier suggested order where the two differ. It retains B4 intact and treats the restart as a separate research project.

Read [the engineering review and pinned sources](PREIMPLEMENTATION-REVIEW.md) for the tool decisions and [the pilot protocol](PILOT-PROTOCOL.md) for labels, scoring and failure tests. The earlier [scope](README.md), [music research](RESEARCH.md), [measurement ideas](METRICS.md), [story examples](STORY.md) and [listener studies](LISTENING-LAB.md) remain background.

## The first thing worth hearing

Choose a short musical idea in an original recording. Find a return performed with a different sound. Find a second return beneath another part. Reject a third passage that uses the same backing but a different tune. Let the listener compare each claim with the original moment. If the method found only the backing, say exactly that.

A successful first demonstration teaches the listener something they can hear. It does not require a language model, automatic character names, track separation, a catalogue of commercial soundtracks or a new application design.

## Decisions the owner should be able to change

| Decision | My proposal | Consequence |
| --- | --- | --- |
| First question | Find a marked idea elsewhere, including one buried return | Narrows the first hard problem to finding and verifying an occurrence. Unprompted discovery follows as a separate test |
| First material | One original or expressly permitted family with independent performances, clean parts and deceptive examples | We can tell whether a miss came from the musical comparison or from a part being obscured |
| Meaning of a match | Same recognisable core. Keep fragments and shared backing useful but separate | A valid musical relationship can exist without the same melody or story role |
| Technology | CPU reference first, then one optional frozen model against the same tests | The owner can remove every learned model and still reproduce a baseline |
| Public scope | Keep local research and any future redistributable demonstration separate | Optional noncommercial checkpoints do not become required public dependencies |

These are proposals. The owner sees evidence and chooses whether to proceed at each checkpoint. Approval of an experiment does not approve subsequent product changes, publication or an irreversible architecture choice.

## R0 · Freeze the question and the reference answers

**Inputs** — an approved musical example, its exact recording version and permission for the intended use. No need to collect the entire corpus before the first listening check.

1. **R0.1 Inventory.** Catalogue available original takes, true isolated parts, alternate arrangements and possible decoys. Record creation or permission source, allowed actions and exclusions. Identify what is missing. Existing B4 analysis can test plumbing later. It contains no verified cross-arrangement labels.
2. **R0.2 Mark a core.** Select one passage and two genuinely separate returns. Mark the essential material independently of lead-in and aftermath. Label a same-backing decoy, a same-source decoy and a no-return query. If a second listener is unavailable, keep the first review exploratory.
3. **R0.3 Challenge the definition.** Ask the reviewer to choose the musical relative without track or character names. Record the reasoning before disclosing creator context. Decide whether an ornamented fragment still counts as the complete core. Preserve both judgments if unresolved.
4. **R0.4 Lock the experiment.** Write the first reference manifest and expansion plan. Assign parent families before producing variants. Record the search pool, exclusions, baseline, acceptance criteria, scoring revision and which examples are reserved. Lock the large trial separately after feasibility tests.

**Evidence for review** — a one-page listening sheet with times and reasons, the disputed cases and a list of material we can use. **If blocked** — with one available mixed recording, demonstrate the review method on a within-recording return. Keep cross-arrangement claims pending. With no suitable source material, prepare the inventory and protocol only.

## R1 · Build a reproducible reference search

### R1.1 Clock, inventory and cached features

- Establish a separate local research environment after approval. Test imports and a short original recording before choosing a lockfile. No changes to B4’s environment, services or caches.
- Use the decoded source frame as the authoritative position. Keep original sample rate, channel count, frame count and duration. Store internal intervals as start-inclusive, end-exclusive. Retain original audio and a documented channel-mix policy. Flag cancellation and missing channels.
- Validate known positions near the beginning, middle, last frame and chunk overlaps at 44.1 and 48 kHz. Include mono, stereo, anti-phase stereo, silence, truncated input, a very quiet return and empty regions. Test an encoded copy against its own decode, accounting for codec delay. A deterministic frame-to-seconds round trip must stay within one original sample. A feature peak has its own tolerance of one analysis hop plus documented filter delay.
- Prove cache behaviour with repeated analysis, changed configuration, changed audio and interruption before the final write. A partial cache is never evidence of success.

**Exit** — runs reproduce times and feature identity. Unknown inputs fail explicitly. Any drift must be resolved before judging musical similarity.

### R1.2 A baseline that can lose fairly

- Begin with unlabelled search audio and a single marked query. Compare a full-resolution tonal representation against a lightly smoothed variant. Add multiband attack timing independently. Retain silence and validity masks.
- Search the whole permitted target pool at a fixed five-second reference scale and at the exact query length. Record one raw baseline without transposition, then enable a single shift over the phrase. Keep the same negative set.
- Run the manual movement-and-timing comparison before estimating an automatic melody. Hard cases include a lower line beneath a louder lead, an ornamented return and a common chord progression with an unrelated melody.
- Produce two original time references, matched coverage, an alternative explanation and a reason for rejecting the best decoy. Keep query titles and story facts away from scoring.

**Exit** — the owner can check the correct and incorrect results by ear. If a clean marked comparison fails, revisit the definition and matcher first.

### R1.3 Increase the chance of finding short ideas

- Compare 2, 4, 8 and 16 second windows at one-quarter-window hops against the reference. Search marked core and complete phrase separately. Add exact-length passes for awkward lengths such as three seconds. Keep each proposal’s scale and contributing view.
- Compare each pitch-class view across twelve rotations with one consistent transposition per phrase. For the rhythm branch, start with relative attack spacing. For non-fixed pitch or free time, preserve continuous contours and clock time. Never force a key or bar grid.
- Test equal-sized candidate lists for tonal evidence alone, rhythm alone and their union. Reserve representation diversity before final ranking. If one view floods the list, use per-view limits and deduplicate by target position.
- Measure which true occurrences never appear. Route failures from obscured parts to the clean-part diagnostic in R3 without requiring completion of R2.

### R1.4 Verify and decide when to stay uncertain

- Keep the candidate list fixed while comparing a rigid time comparison, subsequence alignment and a fragment-only local alignment. Expand margins for verification, independently of the shortlist metric. Inspect failures where paths cling to one sustained sound or skip the characteristic pause.
- Starting diagnostic settings are a candidate margin of 25% of query length per side, a bounded local slope experiment around ratios 0.5–2, and 70% minimum informative query coverage for the full-core label. Test against stricter alternatives on development examples. Keep annotation overlap for scoring separate from coverage for making predictions.
- Rank by agreement and quality of evidence. Begin with per-view ranks rather than incomparable scores. Penalise extreme stretch and repeated low-information matches. Only expose supported transformation claims. A high score alone cannot identify an instrument, story or cause.
- Use no-return queries and hard decoys to set a rejection threshold on development data. Record both the best unfiltered candidate and the final decision. If the ranking is correct but thresholds fail, retain shortlist review and withhold confident automatic claims.

**Checkpoint A** — review one convincing transfer, one buried recurrence, one rejection and the most informative failure. Decide whether a model comparison is justified by the observed misses. The [pilot protocol](PILOT-PROTOCOL.md) specifies how the 36-passage diagnosis differs from later validation.

## R2 · Spend GPU time only where a model might help

1. **Resolve one worker.** Inspect checkpoint terms, fixed revisions, required packages and supported device. Use a separate worker and a local model cache. Check a short original clip twice. Capture actual device, peak memory, elapsed time and the shape and clock of every retained output. Do not disable the CPU path.
2. **Test MuQ on controlled boundaries.** Start with one 10-second window, then compare 20 and 30 seconds if feasible. Use context overlap and score the central region. Shift the same event across a boundary. If representation changes are large, enlarge margins or mark edge results unreliable. Compare identical material within its full cue and cut out as a standalone query. Matching context must not leak the answer.
3. **Compare representations.** Evaluate hidden states corresponding to layers 8 and 11 independently. Verify indexing, 24 kHz input, observed output length and native frame clock. Test 25 versus 12.5 frames/s on short material. Compare reduced-precision stored features with the full-precision ranking on a small reference.
4. **Separate discovery from ranking.** Compare CPU only, MuQ only, combined shortlist, and MuQ reranking of CPU candidates. Match total candidate counts and report results before and after alignment. Test a changed-timbre relative against an unrelated passage using the original timbre.
5. **Choose the smallest useful option.** If the model fails memory or latency, shorten the window and recheck boundaries, then test MERT 95M if there is a remaining musical case. If it offers no benefit on the registered measures, leave it out. No fine-tuning in this phase.
6. **Run the larger blind trial.** Review both lost and rescued examples before approving any default. If there is no independent collection, publish internal exploratory results only. Do not tune on a locked batch.

**Checkpoint B** — side-by-side error counts by musical change, ranking quality at equal false claims, wall time, peak memory, cold and cached search cost, and licence implications. Owner chooses CPU-only, optional learned branch or a revised experiment.

### Automatic discovery is a separate expansion

After query search works, propose diverse anchors across a whole permitted collection. Compare them in blocks, exclude self-copies, consolidate duplicate time spans, and form families around a verified representative. Check the case where A matches the start of B and C matches its end. A and C must not merge automatically. Measure coverage across all occurrences, not only easy hand-selected queries. A manually chosen query result does not prove this stage works.

## R3 · Follow an idea across instruments and changing jobs

This phase has a small early diagnostic that can run during R1. Its complete output needs verified time links.

| Work item | Comparison and output |
| --- | --- |
| R3.1 Human labels | Mark melody, rhythmic support and harmonic support independently. Add foreground and bass function only when reviewers can define them consistently. Include melody plus pulse on one source, a handoff, overlap and an absent role |
| R3.2 Clear-source baseline | On verified parts compare highest line, energy and beat-coincidence rules. Extract pitch continuity, relative register, sustained texture and synchrony. Use short evidence intervals plus longer context |
| R3.3 Learned alternative | If labels support it, compare one regularised logistic classifier per role with those rules. Exclude unknown labels from the corresponding task. Validate on whole held-out works. Consider temporal models only if role transitions repeatedly fail |
| R3.4 Mixture diagnostic | Compare clean parts, whole mix, the existing broad separator and only then an example-guided separator. Use separate reference performances. Test a same-player decoy and a different player carrying the idea |
| R3.5 Handoff | Track source identity, musical core and role separately. Score per-role precision, recall, macro F1, simultaneous labels, switch timing and time to follow a returning idea after the handoff |

**Checkpoint C** — demonstrate a player changing jobs and an idea moving to someone else. The role claim must improve over simple rules on held-out examples. If it works only on true parts, keep that mode explicit. A detected role is never an automatic guarantee that an independent clean edit is possible.

## R4 · Make sung words checkable

1. Begin with an original exchange whose meaning changes when the performer stresses a different word. Capture ordinary speech, a clear vocal performance, a mix, a repeated line and overlapping voices. Register the exact transcript and language. If available, include a vetted second language as a separate test.
2. Mark trusted boundaries manually in [Praat TextGrid](https://praat.org/manual/TextGrid.html) or an equivalent timestamp table. Give simultaneous singers independent time lines. Retain text normalisation and correction history. A human marks the words whose loss reverses the meaning.
3. Test a compatible singing-specific aligner only after hand timings exist. Score median and tail error, fraction within 100/250 ms, skipped words, wrong repeats and correction time per minute. Compare raw mix, clean vocal and permitted estimated vocal. Retain manual timing if setup or correction costs outweigh the benefit.
4. Compare duration, pitch movement, level, beat position and surrounding attacks within a singer. Separate lexical stress from the word the actor is contrasting. A fluent speaker reviews unfamiliar languages. For invented syllables keep sound and timing, with no invented translation.
5. Compare matched emphasis and accompaniment conditions. Ask which fact was understood, what each person was trying to do and whether the delivery still sounded natural. Hearing every word does not guarantee understanding the exchange.

**Checkpoint D** — one reviewed sentence where timing and delivery are measurable, plus an example where a tempting interpretation fails. Record any unsupported language or source condition explicitly.

## R5 · Connect the music to the story without inventing one

- Create an ordered event record for a short original scene. Separate what happened, what a character believes, what a listener was shown, what the creator states and what a reviewer infers. Each claim links to a span or a supplied source.
- Include one hidden identity, one musical resemblance without a shared character and one shared situation without a recognisable musical resemblance. The last two are controls against interpreting every similarity as narrative intent.
- Begin with human-marked acts such as request, refusal, delay and revelation. Keep alternative readings. Use structured descriptions assembled from reviewed facts before considering a language model. If evidence is missing, display the uncertainty in the research result.
- Perform a future-information test. Hide the ending and all later character annotations. Earlier claims must remain supportable. Add or change an ending and verify that the saved pre-reveal state does not change. Permit a separately labelled retrospective reading.

**Checkpoint E** — compare a first encounter and a replay. Every factual claim must have a source. If the reference to a character rests solely on an audio similarity, withdraw that label and retain the musical relationship.

## R6 · Check what listeners actually learn

Use reviewed time marks first so the listener study does not depend on perfect automation. Repeat with automatic detections only after the manual study works.

1. **Procedure check.** Walk through the instructions with the author using original material. This catches mistakes in ordering, missing audio and leading questions. It is not listener evidence.
2. **Balanced study.** Give one group consistent idea–character pairings, another equal musical exposure with shuffled pairings and another the scene without the cue. Keep the dialogue, length and other audio matched where feasible. Balance the identity assigned to each idea across people. Test a new arrangement, a same-timbre decoy and an unrelated idea.
3. **Separate questions.** Collect free responses before hints. Ask about recognition, then expected character or outcome and confidence before the reveal. Test later retention separately. Keep first exposure and replay distinct. Never use the same surprise twice to estimate a first reaction.
4. **Controls.** Record prior familiarity, actual listening order, skipped spans and repeated plays, using consented pseudonymous records. Include a cue-only replay against guided explanation. Preload audio and record timing limitations if using [jsPsych](https://www.jspsych.org/latest/overview/timing-accuracy/). Avoid precision claims about remote reaction times.
5. **Modelling.** Compare a prior-only guess, exposure count plus recency and a regularised model. Predict before adding the current response. Test on unfamiliar listeners and unfamiliar pieces separately, then both. Measure false recognitions, the association advantage over shuffled pairings, Brier score and reliability. Account for variation across people and musical items. Choose sample size after a pilot and specify the smallest useful difference before confirmation.

**Checkpoint F** — if context alone explains the outcome or familiarity improves without association, report exactly that. A playback log only establishes exposure. No personalised psychological claim follows from play counts.

## R7 · Decide whether a reversible musical change is justified

This remains a decision point. The first possible demonstration uses clean original multitracks. Keep the arrival identical, remove a low part before it, compare with reducing the whole lead-in level, an unchanged rendering pass and a different audible edit. Check effects tails and sample alignment. Collect edit detection and perceived impact separately. The [earlier experiment](METRICS.md) provides the detailed comparison. If an unrelated adjustment is equally effective, revise the proposed explanation. Do not begin generated arrangements or public exports as a side effect of approving research.

## Shared engineering contract

| Record | What it preserves | What invalidates it |
| --- | --- | --- |
| Recording | Exact version, source permissions, channel policy, rate, frame count and parent take | Changed recording or decoding rules |
| Feature | Original time mapping, evidence type, preprocessing, package and weight revisions, precision, chunk policy and validity mask | A changed input or feature method |
| Proposal | Query and target ranges, view, scale, search pool, rank and method revision | Changed retrieval or pool. Preserve old proposals to test a new verifier |
| Verification | Mapped path, informative coverage, time stretch, matched region, contradicting evidence, threshold and verdict | A changed alignment, calibration or annotation version |
| Review | Identity, roles, transcript, provenance, alternatives, author and correction history | Superseded explicitly. Raw measurements stay intact |
| Trial | Consented participant identifier, condition, actual exposure order and data visible at prediction time | Frozen as observed. A newly computed interpretation gets a new version |

Dense arrays live outside the catalogue. Store their locations and revisions in SQLite. One local worker writes complete artefacts to temporary locations and advertises a result only after validation. On restart, detect interrupted jobs and stale references. Test a missing file, a cancelled job, a changed model, and a failed optional extractor. Every stage can be resumed independently. No network service is required to run the baseline on local material.

## Resource and stop policy

- **Measure first.** Record CPU time, peak host and GPU memory, cache bytes per audio minute, cold processing speed and repeated-query latency on one minute, one cue and a longer collection. Record device and precision. A tentative usability target is a cached query within two seconds at the 95th percentile on a one-hour local collection. This is a design target, not a measured capability.
- **Bound memory.** A single 1,024-value layer at 12.5 frames/s in half precision uses about 92 MB per hour. Retaining layers 8 and 11 at 25 Hz for ten hours would use about 3.69 GB before metadata. Retain both only for comparisons. A ten-hour all-pairs float32 matrix at 12.5 Hz is about 810 GB. Compare a marked query to blocks and release each block.
- **If slow**, isolate decode, feature computation, scanning and alignment. Use an exact, blocked reference before any approximate index. Compare missed candidates against that reference. An index cannot fix expensive reranking.
- **If the optional model fails**, fall back to the reference method and record the failed mode. No automatic switch of weights, uploads, model provider or dependency versions.
- **If results fail**, keep the simplest usable prior stage and publish the internal failure cases. Change one assumption per follow-up experiment. Neither more model size nor more controls should be the automatic response.

## Milestones for the next decision

These are work units, not calendar promises. Data access, musical review and listener recruitment determine elapsed time. Each row ends with something the owner can assess.

| Order | Bounded deliverable | Decision |
| --- | --- | --- |
| 1 | R0 listening sheet for one family, two independent returns, two decoys and a negative query | Is this the relationship we actually want to find? |
| 2 | R1.1 time-base and cache evidence, including an interrupted run and a boundary case | Are the measurements trustworthy? |
| 3 | R1.2–1.4 diagnostic comparison, examples heard in context and failure ledger | Which failures deserve a model experiment? |
| 4 | R2 frozen comparison, larger untouched test and resource report | Which optional representation earns a place? |
| 5 | R3 role handoff, R4 reviewed exchange, R5 narrative evidence, each reviewed on its own | What can we demonstrate without overclaiming? |
| 6 | R6 listener study proposal and separate review of results when available | Has the explanation changed what people can recognise or predict? |
| 7 | R7 controlled change proposal | Does the evidence justify editing this particular relationship? |

**Recommended first commitment** — approve R0 only. A correct answer on one carefully chosen hard example is a useful design check. It is not evidence of general accuracy.
