# Current checkpoint · local CPU prototype

This update supersedes the research-only status below. The owner approved building, reserved the personal examples and requested public material. Preserve B4 at d217817. Keep development free and local. Discuss consequential changes with the owner and warn through Kael before training when available.

- R0-A partial. One owner account supports investigating impact. Replay habits, existing solutions, listener benefit and voluntary returns remain unknown. Two optional comparisons are in LISTEN.md alongside the local public-domain pilot files. No other listeners are available.
- R0-B pending. Candidate pairs need independent judgments, deceptive alternatives and a verified no-return example. Never promote predictions to labels.
- R1 exploratory. See PUBLIC-DOMAIN-PILOT.md and run `python find_returns.py recording.ogg --at 118.4 --length 5`. The search compares normalized pitch-class energy every 0.2 seconds, excludes overlap and ranks up to three candidates with fixed pitches and with one circular shift across the entire query. Scores describe similarity. Rejection calibration, source-frame tests, timing features, alignment and independent evaluation remain open.
- The public pilot used five seconds starting two seconds before each top interior transition. Both modes chose the same first candidates in seconds. Livery Stable Blues 96.8 → 150.6, Vesti la giubba 41.4 → 143.8, Sousa 118.4 → 174.2. Synthetic feature checks covered an exact return, a shifted return and invalid queries. No listener has confirmed these pairs.
- R2–R7 pending. Model comparisons need judged examples. Roles and edits need cleared parts. Words and narrative need reviewed references. Learning needs listener trials. The historical roadmap below describes the decision points.

---

# Moodify · Start the next chat here

**Checkpoint · 27 December 2026 · research only**

Open the separate local worktree `D:/Opencode_/Moodify Restart` on `codex/moodify-restart`. At handoff its Git HEAD is `131c23e`. Read the working files on disk. Several planning documents are still uncommitted. A fresh clone or the old B4 folder alone will miss them. The earlier project remains at `D:/Opencode_/Spotify Project` on `codex/b4-realtime-audio` at `d217817`. Do not overwrite it.

**In one sentence.** We have a plausible way to help someone hear what a friend noticed in a song they already love, and no direct evidence yet that they would return for it.

## Decision record

| Status | What to carry forward |
| --- | --- |
| Owner direction | Preserve B4 and explore a fresh direction in parallel. Aim for enjoyable, meaningful discovery with full-song listening and no required downloads. The owner wants to participate in consequential choices. No coding during this research phase |
| Completed work | Literature and public-discussion review, earlier technical and engineering reviews, Context7 documentation checks, five AI advisor perspectives and five anonymised peer reviews. Findings recorded in [audience research](AUDIENCE-RESEARCH.md) |
| Latest recommendation awaiting owner decision | Start with a story fan who previously went looking for a musical connection. Include the friend who struggled to hear it. Test one real occasion before demonstrating curated answers. Keep a casual listener and a musician as comparisons |
| Earlier proposals retained | Hand-marked comparison of one musical family, two independent returns, two deceptive similarities and one no-return query. CPU baseline before optional models. Test storytelling, role changes, words, learning and reversible edits at separate checkpoints |
| Still open | First audience, repertoire and permitted uses, listener access, collaborators, spending limits, sample sizes, success criteria, first technical experiment, model and any publication. No product choice or numerical gate has received owner approval here |
| No results yet | No participant contact, recruitment, audio acquisition, listening trials, private tracking, implementation, model runs or new benchmark results. No application changes, commits or pushes in the audience pass |

This note gives the latest proposed order for the listening work. Where earlier documents start with impact, a surprise reveal or a marked query, keep those as experiments for different questions. This note does not silently approve a change to the product.

## What the owner should decide next

**Which real occasion do we want to investigate first?**

1. **Recommended — recognition.** Someone points to a passage in a story they know and wonders where they heard it earlier. Good fit for Expedition 33, Pokémon and EPIC fans. Use one world at a time. Music from these works is research context, with no assumption of access, analysis or redistribution rights.
2. **Impact.** Someone replays the moment a chorus opens up or a voice enters and wonders why one return feels bigger. A better route if people consistently ask about contrast within a track.
3. **Practice.** Someone repeatedly tries to hear and reproduce a phrase or sound. A serious alternative if this is the repeated problem. Check ordinary looping and teaching tools first.

This choice is for a small observation, without committing the project to a genre, fan community or technical architecture.

## Proposed R0-A · Learn what people actually do

### First conversation, about 10–15 minutes

Choose one consenting adult who recently rewound a moment. Avoid starting with music terminology or a list of proposed features. They can describe the incident or point to a time in their own normal playback. Do not ask for private listening history, uploads or access credentials.

1. “Show me the last time you went back for one part of a song. What was happening just before you did that?”
2. “Where did you go back to? Now point to the bit you were waiting for.” Let them indicate either time approximately.
3. “What were you following there?” Accept singing, pointing or describing a sound. Ask what they were thinking before suggesting a reason.
4. “What did you do next?” If they looked for something, ask them to show the actual path, the answer and what remained unclear. Ordinary replay can be a complete solution.
5. “Has that happened with another song?” Ask for a concrete recent example. If someone sent the passage, ask what the sender wanted them to hear and what they actually heard.
6. “Was there a time you wanted to keep listening without anyone explaining it?” Stop before asking them to praise an imagined app.

**Record one row per incident** using anonymous IDs and agreed retention. Keep raw records outside Git. Leave unknowns blank or mark unknown.

| Session / occasion | Familiarity and setting | Replay start / payoff / earlier reference | Sound followed | What they did and wanted | Existing solution / remaining gap | Another occasion? |
| --- | --- | --- | --- | --- | --- | --- |
| — | — | — | — | — | — | — |

**After the first case**, a proposed small discovery round is six people total, including that first person if eligible. Seek two story fans who searched, one person who received a timestamp and rarely posts, two people who rewind popular or film music, and one player learning by ear. Include at least one person perfectly satisfied by replay alone. These are contrasts for finding failure cases. They cannot estimate audience size or select a winner by vote. Record availability bias. If the first example is inconclusive, preserve it.

### Separate, no-code comparison

Only after choosing a real question and having appropriate material, prepare two hand-written guides in the same familiar story world. Use authorised full recordings through normal listening access. No need for a custom player. Check the recording version, listening permissions, region, spoiler preference and whether participants already know the answer. Give the listener a way to stop or hear the whole song.

- **A useful answer today.** Observe their existing solution first, including a friend, search, a fan wiki or ordinary replay. Did it already solve the question? This observation describes the substitute. Do not call a second exposure a fair controlled comparison.
- **First prepared example.** Start without revealing the theory. Take their first impression. Offer an optional point before the event, then the comparison and one plain-language clue only if wanted. Ask them to point to what stayed the same, what changed, or where the comparison stops making sense. Record whether the clue helped or spoiled it.
- **Independent second example.** Make it available from day one with equal access. Avoid reminders, rewards for returning or an assigned second task. Record same-session exploration separately. If both are consumed immediately, flag the lack of fresh material later. Also leave a way to bring a question outside the prepared examples.
- **Seven-day observation, proposed.** With prior consent, ask once *after* the window whether they returned, when, what they actually did and whether someone prompted it. A private return counts even without a comment. Record self-report separately from observed actions. Missing follow-up is unknown. Without instrumentation a silent visit cannot be verified. Never infer listening from a click. This checks a short-term signal, not lasting retention.
- **If testing the effect of a clue**, use fresh listeners or unseen material. Compare ordinary replay, matched jumps with a neutral prompt and the same jumps with a verified clue. Keep listening time comparable. Rotate material and order across people. A guided second hearing cannot recover the original first impression. Use the fuller [engineering protocol](ENGINEERING.md) when ready.

### Count actions separately

| Outcome | What it would support | What it leaves open |
| --- | --- | --- |
| Enjoys one discovery, continues listening elsewhere | A worthwhile small experience | Any desire for a reusable service |
| Reopens the same pair another day | A reference, practice or sharing use | Why they returned and whether they need search |
| Returns for another prepared comparison | Interest in curated listening guides | Whether they would bring their own query |
| Brings an unprovided moment and asks for help again | Possible recurring search need | Can existing sources already answer it quickly? |
| Shares a link | Sender interest | Recipient value and whether either came back |
| Recognises the relationship in new material without a clue | Possible learning | Long-term retention or transfer beyond that example |
| Reports a connection even in convincing wrong examples | Risk of suggestion | Whether the cue, wording or underlying comparison failed |

For each report give raw counts out of everyone who started, numbers with usable follow-up, unknowns, access failures and already-known answers. Distinguish same-day, later unprompted and prompted actions. Record examples that went badly. A self-selected fan sample cannot measure general demand.

**Proposed stop rules.** If ordinary playback already solves the need, stop expanding that use case. If only prepared examples bring people back, test another carefully curated guide before proposing search. If independent people repeatedly bring unresolved passages and a human comparison helps, ask the owner whether R1 is worth testing. If the clue creates confident false matches or spoils listening, remove it and check again. Allow one planned revision to address a specific ambiguity, then review the full record with the owner before another round. No percentage from the small group certifies success.

## Proposed R0-B and later milestones

Keep listener interest and musical correctness as separate questions. Before a credible match claim, use independent musical judgments, include a no-match option and challenge the explanation with similar backing and unrelated tunes. Keep this exercise separate from the first natural listening encounter. A fan's interpretation is evidence of interest, never an automatic training label.

| Stage | Decision and document |
| --- | --- |
| R0-B | Can independent reviewers identify the core and reject deceptive alternatives? [Reference sheet and scoring](PILOT-PROTOCOL.md) |
| R1 | Is timing trustworthy and does a simple CPU search beat a cheap comparison? [Implementation plan](IMPLEMENTATION-PLAN.md) and [technical review](PREIMPLEMENTATION-REVIEW.md) |
| R2 | Does any learned representation add enough at the same false-claim risk and measured cost? The proposed larger trial is separate from the 36-passage diagnostic set |
| R3–R5 | Test roles, reviewed words and narrative evidence one at a time. [Story research](STORY.md) and [listening research](LISTENING-LAB.md) |
| R6 | Test learning and interpretation with controls after the early usefulness check. A return visit alone cannot prove learning |
| R7 | Consider a reversible impact experiment on permitted sources. [Metrics](METRICS.md) and [original research](RESEARCH.md) |

## Prompt for the next chat

> Continue the Moodify Restart research in D:/Opencode_/Moodify Restart. Read AGENTS.md, NEXT-CHAT.md and AUDIENCE-RESEARCH.md first. Preserve B4. No coding yet. Explain the proposed first listening occasion and the strongest alternative, then let me decide which to investigate. Treat public examples as research leads and all unrun experiments as proposals. Do not assume we have participants, permission to process music or evidence of repeat use.

## R0-B and R1 follow-up · listening deferred

Run `python -B check_returns.py` for the controlled development test. It synthesizes random filtered noise with a moving center frequency. A four-second query at 2 seconds has a shifted return at 8 seconds and a masked return at 14 seconds. The reversed pattern at 20 seconds shares backing. A permutation at 26 seconds shares the sound palette. The query at 32 seconds has no planted return. These are engineering controls. Independent musical labels remain pending.

Run `python -B find_returns.py recording.ogg --at 118.4 --length 5 --audit --cache features` for the extended search. The original fixed and transposed lists remain available. The additional search tests exact length plus 2, 4, 5, 8 and 16 seconds where the scale ratio is within 0.5–2. It ranks by pitch profile similarity. Smoothing, positive band changes, bounded alignment and the strongest half are diagnostics on the same shortlist. Intervals are half-open decoded frames. Marks round to the nearest analysis step of about 200 ms.

The exploratory 0.6 cutoff was chosen after seeing the first development scores. Both sample rates recovered both planted returns and withheld the empty control. They share the same pattern. All nine public candidates cleared this cutoff. Treat review ranks as suggestions only.

Moving each five-second mark by ±0.2 and ±0.4 seconds kept the baseline first candidate within one second of the expected shifted location in 12/12 trials. The multi-scale search did so in 8/12. It switched twice each on Livery Stable Blues and Vesti la giubba. Keep the original ranking as default. Stability alone cannot establish accuracy.

Pending work includes independently judged positive and negative examples, equal-budget attack and tonal retrieval comparisons, cross-recording validation, full subsequence and local alignment, and rejection calibration on separate material. No R2 training decision.
The audit now also returns three exact-length attack-only candidates. On the 44.1 kHz control the shared-backing decoy ranked first. A comparison of combined retrieval at equal budgets remains open.
R1 update — [cross-recording results](R1-POOL.md) cover transfer timing, work retrieval, equal-budget methods, local and subsequence alignment and reverse searches. Independent passage labels and rejection calibration remain open.
R1 follow-up — see [unequal durations and abstention](R1-VARIABLE.md). The optional five-second review rule withheld all six cross-arrangement probes. Keep R2 pending independent validation.
R1 [context validation](R1-CONTEXT.md) improved work identification on two new pairs. Amazing Grace and one larger-pool error remain open. Keep R2 pending.
R1 [passage verification](R1-PASSAGE.md) covers Grace, rejection and two timing datasets. Real phrase accuracy remains open. Hold R2.
R1 [performance timing audit](R1-PERFORMANCE.md) tested annotation timing, humming and Grace. Contextual boundaries remain optional. Hold R2 for real arrangement labels.
R1 [checkpoint A](R1-CHECKPOINT.md) records the controlled 36, SPAM and SALAMI, Grace and the no-go decision. Run python -B check_r1.py. No R2 without cross-arrangement evidence and listening review.
R1 [listening checkpoint](R1-LISTENING.md) covers CSV section retrieval and masked controls. Five local pairs await owner ratings. Keep R2 paused.
R1 [owner review](R1-OWNER-REVIEW.md) supersedes the pending ratings above. Five pairs complete. Preserve ambiguity, hold R2 and do not ask for the same ratings again.
R1 [decision record](R1-DECISION.md) closes the CPU baseline investigation. Continuous evaluation failed to establish reliable localization. Human endpoint validation remains unavailable. No automatic matches or R2 started. Owner listening complete.
R2 [frozen-model checkpoint](R2-RESULTS.md) supersedes the R2 pause. CPU remains default. MuQ research only. No training, R3 or deployment. Ask owner before any training or fine-tuning. Independent blind collection remains open.
R2 [external validation](R2-EXTERNAL.md) covers Citizen DJ and cross-source buried copies. CPU remains default. No training without owner approval. Natural buried passage labels still unavailable.
R2 [choir evidence](R2-CHOIRS.md) tested simultaneous lines across choir settings with annotations only. No default change, training or R3. Longer-context result exploratory. Ask owner before any training.
R2 [natural mixed performances](R2-NATURAL.md) found quiet sections but failed precise placement on Army. Keep CPU and no automatic matches. Independent line and timing labels remain open. Ask before training. R3 held.
R2 [timing audit and decision](R2-CLOCK.md) found probable Army reference offset. Preserve prior failures. Reject timing-only verifier. Keep CPU research baseline, frozen MuQ optional. Independent paired level and timing validation open. No R3. Ask owner before training.
R2 [final decision](R2-FINAL.md) closes matcher development. Reject automatic catalog confidence. Keep CPU shortlist and optional frozen MuQ for review. Resume only with independent paired passage and level evidence. R3 paused. Ask before training.
Owner advanced to R3 with R2 validation deferred. See [R3 plan](R3-PLAN.md) and [first checkpoint](R3-RESULTS.md). Real role exchange candidate dv1 beat 248. Verify idea identity and audio roles next. Ask before training.
R3 [mixed source study](R3-MIX.md) tested two frozen HDemucs checkpoints. Keep original mix for instrumental search. Level switches measured. Natural role and idea transfer labels still needed. Ask before training.
R3 [instrument and theme comparison](R3-THEME.md) includes Beethoven 9 I, measures 321 and 371. Score roles corroborated. Recording alignment and automatic instrument identity remain unverified. Ask before training.
R3 [closure](R3-CLOSURE.md) completed the comparisons including three approved Mozart-only fits. Checkpoint C failed transfer criteria. Keep weights local and require fresh approval for future training. R2 natural validation deferred.
R4 [first results](R4-RESULTS.md) and [plan](R4-PLAN.md). Review the original A and B exchange. Independent sung word marks and listener judgments pending. No training without fresh approval.
R4 first exchange review recorded in R4-RESULTS.md. Meaning contrast inconclusive. Do not repeat the same listening questions. Independent sung timing and correction cost remain pending.
R4 [delivery and solo check](R4-DELIVERY.md) covers pitch, duration, pauses and singing timing proxies. Independent sung timing and human interpretation pending. Ask before training.
R4 owner scope now focuses on measurable vocal changes. See R4-TIMELINE.md for the local analyzer, AI evidence format and limits. No further semantic editing required.
