# How we decide what to build in Moodify

**Proposal for owner review. Research only.** No listener session, benchmark, installation or recovery drill has been run for this review. Follow the [pilot protocol](PILOT-PROTOCOL.md) for musical labels and scoring, and the [implementation plan](IMPLEMENTATION-PLAN.md) for R0–R7.

## Decision 001 · Test a hand-picked comparison before automating search

**Status — proposed.** Keep R0's one-family listening sheet. Add a short check with listeners during R0, before R1. Keep R6 for a controlled study. The owner chooses the audience, the job and whether to proceed.

**Why now?** A professional might happily mark a phrase to locate its returns. A curious listener may start with “Why did that moment hit me so hard?” and have no idea what to select. A benchmark that supplies the perfect query removes the hardest part of that second person's experience. Even perfect retrieval cannot settle which product they want.

**Options.** Starting with automatic search tells us about feasibility sooner. A hand-picked comparison tests the value of a best-case answer cheaply, with a risk that the curator picks unusually good material. Starting with the earlier impact experiment answers a different question about a controlled edit and needs clean parts. My pick is the hand-picked trial, with a second independent example to challenge the first.

This applies [Google PAIR's guidance on simulating an AI service with a human](https://pair.withgoogle.com/chapter/user-needs/) and [Google's advice on simple first systems and independent infrastructure tests](https://developers.google.com/machine-learning/guides/rules-of-ml/). The [MIREX user experience study](https://archives.ismir.net/ismir2015/paper/000051.pdf) collected qualitative responses to working music systems. These are precedents for asking listeners directly. None proves our idea works.

### A first session the owner can observe

**Proposed first audience** — someone who replays a game or film score for pleasure and has little formal training. Separately interview a musician who wants to compare arrangements. Keep their results separate. Do not treat friends' compliments as evidence of repeat use.

1. **Start with a real occasion.** Ask when they last went back to hear a moment again, what they tried and where it got annoying. Offer an authorised recording in context. Give no music vocabulary. Can they point to the moment by pausing or replaying? Note their own question verbatim with permission. If they ask about impact, lyrics or emotion, preserve that observation.
2. **Prepare the answer privately.** With the [R0 sheet](PILOT-PROTOCOL.md), a musician marks a query, two independent returns, same-backing and same-player decoys, and an unrelated query with no return in the reviewed pool. A second person reviews without titles or hints where available. Keep disputed material out of scored positives. Tell participants the examples were prepared by hand.
3. **Separate three benefits.** A gets ordinary replay. B gets a jump to the related passage and a neutral cue to compare. C gets the same jump plus one specific audible clue, for example “Follow the short pause before the line comes back.” Use an actual verified clue. Give equal listening time and comparable prompt length. Collect an unprompted answer first. B versus A tests navigation. C versus B tests the added explanation.
4. **Avoid teaching the answer twice.** Rotate conditions across people so each family appears in each condition across sessions. Each person hears any given family in only one condition. With one family, use different people per condition or describe a single walkthrough. Never count repeated plays as independent listeners.
5. **Test the next decision.** On a fresh take, ask which passage shares the musical idea, where it occurs and why. Offer an attractive wrong answer and “neither / unsure”. Include a separate all-wrong trial. Ask for confidence before revealing the answer. To test whether the skill transfers to a new idea, use another family with its own reference and no clue. Keep all material heard here in development.
6. **Then stop talking.** Offer the option to finish or try another example. Record the choice, any voluntary replay and what the person wanted next. Ask which step they would remove. A second example in a session measures curiosity. Repeat use needs a later return.

**Record one row per attempt** — anonymous session ID, audience, family, order, condition, familiarity, self-selected or supplied query, actual plays, response, timestamp, reason, confidence, decoy chosen, independent follow-up and voluntary next action. Keep participation optional. Agree what to save, who can read it and when to remove it. Keep identities and raw notes outside Git.

**Proposed decision rules for this exploratory check**

| What we see | What to do |
| --- | --- |
| They cannot select a phrase but enjoy a prepared comparison | Try starting from two curated moments or a single pause. Keep query marking as a research aid |
| They select moments but keep asking about impact | Revisit the [impact experiment](METRICS.md) before funding a larger search collection |
| B helps, C adds nothing or induces confident mistakes | Keep the jump. Drop or rewrite the explanation and retest on fresh material |
| C helps on new takes, people reject decoys and ask for more | Show the owner the successful and failed cases. Propose a limited R1 search experiment |
| Hand-picked examples help, automatic results later fail | Keep a human-curated listening experience available. Localise the search failure before adding a model |
| Search later scores well, people gain nothing | Pause feature expansion. Recheck the actual job with the intended audience |

One walkthrough checks whether the task makes sense. Look for recurrence across independent people and musical families before spending heavily. Report counts, disagreements and counterexamples. Tiny samples cannot establish a treatment effect. In [a study of AI-assisted decisions](https://arxiv.org/abs/2102.09692), explanations alone offered poor protection against misplaced trust. That study concerned another task. Here, confident false recognitions are the risk to measure.

## Three failures we have already seen

Source — local B4 checkout at `d217817`, `docs/b3-checkpoint.md`. These are recorded B3 results, with their original limitations. No tests were rerun.

| Evidence | What could have sounded convincing | Rule for the restart |
| --- | --- | --- |
| OpenMIC flagged all 50 flute and all 50 veena excerpts as flute. One artist per instrument | “We caught every flute.” On these examples the false-positive rate on veena was also 100% | Pair every success with the most similar wrong case. Require artist diversity before claiming transfer |
| On 103 excerpts the detector scored .239 F1 within three seconds against .320 for fixed spacing. On 68 fresh excerpts another candidate scored .260 against .316 | Playing a few good boundaries could hide a loss to a clock | Keep the cheap baseline on the identical pool and report which cases changed |
| Small transcription model had 58.9% word error across 20 excerpts. Selection and reporting reused the sample | “The smaller error means this is ready.” | Record selection separately from confirmation. Keep lyrics reviewable, with uncertain words marked |

[Sturm's research on misleading music classification scores](https://link.springer.com/article/10.1007/s10844-013-0250-y) motivates testing what evidence actually drives a result. For a return, ask whether the match survives removal of the very tune the explanation names.

## Before each commitment

| When | Minimum evidence | Who decides |
| --- | --- | --- |
| Before listening | Target listener and job, permission for analysis and any playback to others, exact takes, blind review sheet, consent and retention choices | Owner picks the use case. Source provider confirms permitted uses. Reviewer marks relationships |
| Before writing a search engine | R0 observations including a failure, chosen task, simple baseline, agreed time or compute limit, examples reserved outside the coding context | Owner decides whether the benefit merits R1. Developer identifies the next falsifiable change |
| Before quoting accuracy | Frozen code and environment, versioned references, independent groups, untouched pool, baseline, negative cases, denominators and uncertainty | Reviewer checks the split and the claims. Owner decides what can be shared |
| Before an optional model or release | Evidence of the failure it fixes, weight and data permissions, measured cost, fallback and a successful restore rehearsal | Owner accepts the trade-off and scope separately |

One person can play several roles during exploration. A second AI reading the same answer key cannot provide independent musical judgment. If no independent reviewer is available, label the result exploratory.

### Keep the evidence small

- **One source inventory** stores a local ID, parent take and idea, performer, revision, file integrity check, duration, allowed actions, exclusions, annotation history and split. Verify expected files before a run. [mirdata](https://mirdata.readthedocs.io/en/latest/source/mirdata.html) is a working example of versioned dataset validation. Borrow that practice for our small collection. No need for the dependency yet.
- **One experiment record per decision** stores the question, change, baseline, pool revision, blind status, metric and tolerances chosen beforehand, cost cap, result by family, exceptions, and next action. Link the revision and command when code exists. [Microsoft's ML engineering study](https://www.microsoft.com/en-us/research/publication/software-engineering-for-machine-learning-a-case-study/) highlights the difficulty of managing data and dependencies. A Git revision alone cannot reproduce a listening result.
- **One decision entry for consequential choices** records status, alternatives, reasons, drawbacks, owner and what would reverse it. Supersede old decisions explicitly. Follow [Nygard's short decision records](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions). Routine local implementation details can stay in a change description.

**Reusable experiment brief**

> We think ___ helps ___ do ___. The strongest alternative explanation is ___. Change only ___. Compare against ___ on ___ with ___ held back. Before seeing results, choose the smallest useful gain ___, unacceptable harm ___ and budget ___. Record wins ___, losses ___, unknowns ___ and cost ___. Decide to keep, revise or stop because ___. Owner ___, date ___, next review ___.

For the diagnostic set, use named cases rescued or damaged. Reserve the [larger numerical gates](PILOT-PROTOCOL.md) for their specified collection. [mir_eval.pattern](https://mir-eval.readthedocs.io/stable/api/pattern.html) distinguishes detecting a pattern and recovering its occurrences, but expects onset and MIDI note pairs. Our first reference contains audio spans. Use the pilot's one-to-one span scoring and disclose that difference.

## How to stop a bad result early

These are **future tests and responses**. No automated safeguards exist yet. Use development fixtures for deliberate failures. Pick the smallest one that could invalidate the current claim. This adapts [Google's ML test rubric](https://research.google/pubs/the-ml-test-score-a-rubric-for-ml-production-readiness-and-technical-debt-reduction/) and [review guidance on testing broken behavior](https://google.github.io/eng-practices/review/reviewer/looking-for.html).

| Deliberate challenge or observed incident | Required response | Evidence needed to resume |
| --- | --- | --- |
| Permission missing, withdrawn or private material accidentally shared | Stop affected processing and sharing. Restrict access, identify copies and derived files, inform the owner and follow the agreed removal process | Affected outputs accounted for, permitted scope confirmed, new results regenerated from allowed material |
| A sibling take, a stem or an edit crosses the split. The coding agent saw reserved answers | Discard the affected claim. Move exposed examples to development. Group related items before splitting again | Fresh unseen set and audit of overlap by take, family and any claimed unseen performer |
| Change a file under the same name, interrupt a write or exhaust storage | Reject stale or partial results. Leave originals and prior verified run intact | Restore the previous revision and compatible data, then rerun a known query and negative control from clean and warm caches |
| A known sound shifts at a chunk boundary or disappears after channel mixing | Halt scoring on affected inputs. Compare decoded frames and channel policy before tuning similarity | Pass [R1.1 timing checks](IMPLEMENTATION-PLAN.md) including silence, cancellation and the last frame |
| Shuffle titles, remove the melody with backing intact, or supply an empty pool | Titles should have no effect. Withdraw melody claims that depend on backing alone. An empty pool is an unavailable search, distinct from a reviewed pool with no return | Show original, independent return, decoy and the reason each got its verdict |
| Ranking improves overall but damages buried returns, short ideas or one tradition | Keep the prior supported scope. Compare per-group wins, losses and uncertainty at matched cost and false claims | Demonstrate repair on independent examples or narrow the stated claim with owner review |
| A model times out, exceeds budget or produces invalid numbers | End that run, mark missing output and preserve partial diagnostics. Use the CPU baseline only under its own name | Repeat within budget, record failures in the denominator and compare on the same pool |
| A plausible narrative lacks sources or a transcript is uncertain | Suppress the unsupported claim. Preserve verified timing and competing interpretations | A reviewed transcript or source for intent. Repetition alone cannot establish a character, emotion or composer's intention |

**Worked paper exercise.** Suppose R01 is correct and D01, a different tune with the same backing, also ranks highly. Hit in the first three can still look perfect. In an authorised multitrack, compare the full mix, isolated intended part, backing alone and an unchanged render passed through the same processing. If the score follows the backing, withdraw the tune explanation. Report a possible shared accompaniment. If the clean part was never shortlisted, investigate extraction or candidate generation. If it reached the list and then fell, replay that fixed list through the verifier. A changed rendering can itself introduce artefacts, so a single removal is a warning, not proof.

**For an unanticipated failure**, stop the affected claim, keep unrelated work usable, preserve a minimal permitted reproduction and identify the last trusted result. If no verified fallback exists, return “unavailable”. Record impact, detection gap, contributing causes, containment, who owns the fix and a repeatable check. Reopen only with evidence that the check catches the original fault and a known-good case still works. Use this short [incident review](https://sre.google/sre-book/postmortem-culture/) for lost data, exposed answers or a published invalid result. Ordinary bugs need a regression test.

## Working with a coding assistant

Use [AGENTS.md](AGENTS.md) as the short map. [OpenAI's engineering account](https://openai.com/index/harness-engineering/) explains the value of routing agents to focused documents. [GitHub's guidance](https://docs.github.com/en/copilot/tutorials/coding-agent/get-the-best-results) emphasises clear scope, files and acceptance criteria.

**One task at a time.** State the failure in plain language and what the agent may change. Ask for a counterexample before a patch. Inspect the evidence without giving the reviewer the author's conclusion. A separate review can catch mistakes but cannot create new ground truth. Keep scoring changes apart from model changes. If the same failure survives a second attempt, bring the competing diagnoses to the owner before expanding scope.

**Example brief for later, once R1 is approved**

> Work only on source-frame conversion. Show a failing example near the final frame at 44.1 and 48 kHz. Check the start-inclusive, end-exclusive convention. Preserve the original recording. Change no search logic, labels, tolerances or dependencies. Show the smallest diff, before and after results, a remaining limitation and how to undo the change.

**Independent review prompt**

> Review only. Which claim could still be false with every test passing? Find the smallest counterexample. Check whether the answer key, grouping, denominator, baseline, missing results or tolerances changed. Identify evidence by file and command. Separate observed failures from suspicions and say which result would change your verdict.

Judge assistance by time to a verified result, follow-up fixes and regressions. [METR's follow-up on AI coding productivity](https://metr.org/blog/2026-02-24-uplift-update/) describes selection and time-measurement problems in its own experiment. We cannot infer a speedup from another team's percentage.

### Which tools earn a place?

| Tool | When it helps | Limit |
| --- | --- | --- |
| Context7 MCP, available in the research session | Check the proposed version of a library and its API before relying on it. Follow the [Codex setup guide](https://context7.com/docs/clients/codex) if absent in a different environment | Documentation can drift. Compare against the release source and later a local test. Send public API questions only, following [MCP data-sharing guidance](https://developers.openai.com/api/docs/guides/tools-connectors-mcp/) |
| Installed skills | `architecture-decision-records` for consequential choices, `systematic-debugging` for unexplained failures, `test-driven-development` for a reproducible bug, `verification-before-completion` for delivery | Select the needed skill per task. A checklist cannot verify a musical judgment |
| Git locally, GitHub connector when reviewing changes | Keep each review to one falsifiable change. Later run cheap deterministic checks on every change and keep private listening runs separate | Do not upload source audio, personal records or hidden labels into issue threads, CI logs or public artefacts |
| Larger tooling | Consider experiment tracking when two runs cannot be reconstructed from the record. Consider a [custom Codex skill](https://developers.openai.com/codex/skills/) after the manual review stabilises | No extra MCP server, model service, remote data store or paid compute required for the proposed first session |

### Context7 check from this review

- The lookup for librosa 0.11.0 returned current documentation with an explicit version caveat. The [release reference](https://librosa.org/doc/0.11.0/generated/librosa.feature.chroma_cens.html) confirms `win_len_smooth=41` and `hop_length=512`. At 22,050 Hz that window is about 0.95 seconds. Copying 41 frames to a ten-frame-per-second representation gives 4.1 seconds, enough to blur a short idea. Record units and processing order.
- The scikit-learn lookup and [GroupKFold documentation](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.GroupKFold.html) agree about keeping each supplied group together. A fold splitter has no idea that two files came from the same take. Build those connections first. If every example has one performer, there is no independent performer test. Keep fitted transformations away from the test set as described in [common pitfalls](https://scikit-learn.org/stable/common_pitfalls.html).

Both are documentation checks. Neither library was installed or benchmarked during this review.
