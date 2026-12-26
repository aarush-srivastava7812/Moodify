# What to measure and what to ask

[Scope](README.md) · [Why these distinctions matter](RESEARCH.md)

**Proposed measurement contract.** A machine can measure a time difference. A musician can explain its function. A listener can say whether it mattered to them. Each of those can disagree with the others.

## Start with a question

Suppose the question is *why does the second return hit harder?* The minimum useful record is one target, the first return for comparison, both lead-ins, and one possible explanation. The purpose determines which measurements we need.

| Scale | Keep | Compare |
| --- | --- | --- |
| Recording | Work, recording, performance, mix/version, credited people and their roles, album and release date with sources, language, permitted uses | Distinguish a different take or remaster from a change in composition |
| Whole performance | Time-ordered map of recurring material, sections, paths through tonal areas, narrative and changes of texture | First appearance, absence, altered return and lasting change |
| Phrase or cycle | Overlapping spans for melody, accompaniment, text, breathing, cycle, call and reply | A cadence against the next entrance, a lyric against the beat, a response against its call |
| Gesture | Attacks, releases, slides, taps, sustained notes, compound gestures and rests | How the performer moves from one event to another |
| Sound | Continuous energy, pitch and spectrum, with timestamps and uncertainty | What the audio supports before interpreting it |

Store times in seconds relative to the source. Keep sample rate and exact sample positions for edits. Add beats, cycle positions and score references as optional coordinates. An absent event needs a reference occurrence or an explicitly recorded expectation. Silence alone cannot supply that evidence.

Each observation should retain its source, time span, confidence or review status, method and version, author, alternatives and whether it refers to a mixture, verified part or estimated part. A role can have many sources and a source many roles. Link events with plain relationships such as *answers*, *returns with a change*, *continues across*, *prepares* and *was expected here*. A link is an interpretation until separately tested.

[MTG’s Saraga repository](https://github.com/MTG/saraga) offers practical examples of distinct annotations for tonic, cycle, tempo, sections and melodic phrases. [JAMS](https://github.com/marl/jams) is a useful precedent for several annotations with provenance. Check the actual coverage and permission for each recording and use. These references do not commit us to their datasets or file formats.

## Measurement shortlist

**First** means capture if the question requires it, manually if necessary. **Later** requires a reliable reference, an appropriate recording and a reason to collect it. These are design decisions. Numerical evaluation windows are conventions, not perceptual thresholds.

| Priority and family | Capture | How to check it | A failure to watch for |
| --- | --- | --- | --- |
| First · time and silence | Attack and release times, duration, gap or overlap, attacks per second, inter-attack intervals | One-to-one onset F1 within 50 ms and median absolute error in ms. For groove also report signed offsets and errors at finer resolution against hand marks | A detector can pass a broad onset test and miss the timing that creates swing |
| First · reference rhythm | Pulse candidates, local tempo curve, subdivision, marked cycle start and phase, or no stable pulse | Beat F1 within 70 ms and continuity with strict and alternate metrical levels. Score cycle starts separately. Report false grids on free passages | Half-time, double-time and offset grids can all yield plausible BPM |
| First · pitch movement | Fundamental frequency in Hz when traceable, cents from a marked reference, direction, turns, extent, dwell and settling time | Voicing recall and false alarm rate, raw pitch accuracy within 50 cents, median absolute cents error on jointly voiced frames, timing of turns and musician judgment | Rounding to piano keys or measuring only the endpoint erases slides and oscillations |
| First · level and accent | Momentary and short-term loudness, peak, attack rise, local contrast to nearby events and level before a return | Compare measurements on controlled gain changes. Check local peaks and listen for clipping. Record the comparison window | A three-second average hides a short accent. Full-track normalisation can conceal the question |
| First · timbre and space | Relative low, middle and high band energy, spectral centroid, change of spectrum, decay and stereo side-to-mid energy where meaningful | Declare band edges and windows. Compare identical material with known filtering or pan changes. Ask listeners separately about brightness, depth and prominence | A higher note can raise the centroid. Stereo side energy alone cannot tell how far away a source sounds |
| First · texture and interaction | Audible entries and exits, verified part count if available, role changes, overlapping activity, lead or lag by beat position, gaps filled by another voice | Compare against musician marks or original multitracks. Report errors by role, including missed and invented entries | A separator can split one source or leak it into several channels |
| First · repetition and form | Similar passages, omissions, changed orchestration, overlapping phrase and section marks at several scales | Rank the first three suggested matches against human choices. Score boundary F1 within 0.5 and 3 seconds, bidirectional median deviations and hierarchical L-measure with multiple readings | Right time and wrong function. Beat repetition can obscure a new vocal thought |
| First · listener | Free words, prior familiarity, what was expected, perceived expression, personal feeling and urge to move | Compare paired responses before and after a single change. Keep individual differences and an unclear option | Hearing an edit can leave the stated experience unchanged |
| Later · harmony and musical vocabulary | Independent lines, bass motion, chord or drone, dissonance and resolution, melodic pathway, ornament or cycle name as appropriate | Review within each practice. Ask another musician for alternatives. Test recognition on unfamiliar performers | Forcing a chord, key or rāga onto every passage |
| Later · voice and language | Breath, stress, articulation, rhyme, syntax, vocal technique, speaker, addressee, narrative turn, text versus delivery | Human-verified text and alignment, error rates by language, independent review of interpretation and stated intent | A transcription error can reverse the story. A sad narrator says little about the artist’s private life |
| Later · editing reliability | What can be independently changed, leakage, timing drift, gain change, processing delay and audible damage | Compare against clean parts where available. Include unchanged processing passes, alignment checks and blind listening in context | A mathematically close sum can contain individually unusable parts |

Technical anchors for these choices include [onset](https://mir-eval.readthedocs.io/stable/api/onset.html), [beat](https://mir-eval.readthedocs.io/latest/api/beat.html) and [melody](https://mir-eval.readthedocs.io/stable/api/melody.html) evaluation conventions, the [EBU’s 400 ms and 3 s loudness windows](https://tech.ebu.ch/files/live/sites/tech/files/shared/tech/tech3343v4_0.pdf#page=44), [MIREX structure measures](https://www.music-ir.org/mirex/wiki/2019%3AStructural_Segmentation) and [hierarchical annotation research](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2017.01337/full). F1 balances how many proposed events are right with how many reference events are found. Always report each component, the sample count and how often the method declined to answer.

## First experiment · keep the arrival identical

**Question.** Does the return feel bigger because the low part went away beforehand?

**Source.** One original or permission-cleared multitrack with a repeating low part that can be muted independently. Choose a natural phrase boundary. Keep a full-length reference. If no clean parts exist, compare two naturally occurring returns as an observation only. Do not claim to have isolated a cause.

1. **Before editing**, mark the lead-in, target and aftermath. Record the predicted direction of change and a plausible rival such as a volume increase or a new voice. Have a musician check that both versions make musical sense.
2. **Make two versions.** In one, the low part continues until the arrival. In the other, remove it from the final part of the lead-in. Keep the target and aftermath sample-identical. Check the difference signal there, including any reverb, compressor or limiter tails. If they differ, correct the render or report the confound. Keep playback gain fixed.
3. **Add controls.** Include an unchanged pass through the same processing, plus a comparably audible unrelated edit in the lead-in. Check audibility with a separate trial. Also try the arrival alone to establish how much context is required. The isolated identical target offers no real A/B difference.
4. **Listen blind.** Randomise labels and counterbalance order. Collect an unprompted description before naming the proposed effect. Ask how strong the arrival felt on a 1–7 scale with anchors from barely noticeable to extremely strong. Separately ask whether the listener heard a difference, where, and whether anything sounded damaged. Allow ties and uncertainty.
5. **Challenge the explanation.** If removing the low part also lowers overall lead-in level, compare against reducing the full lead-in to a similar loudness without removing the low part. If both strengthen the return equally, general level contrast remains sufficient. Do not credit the bass specifically.
6. **Test learning.** On genuinely different material, compare ordinary replay against a guided explanation with a reversible edit. Give equal listening time and balance the order and example assignment. Ask the listener to predict and recreate an effect without being shown the answer. Have a second listener judge the result blind.

### How to decide

| Result | Decision |
| --- | --- |
| Listeners detect the edit but the predicted effect does not change | Keep the observation. Withdraw the proposed explanation for this example |
| An unchanged pass is reliably audible or a version sounds broken | Fix processing before interpreting the ratings |
| A different audible edit produces the same effect | Narrow or replace the explanation and retest |
| The effect appears only for familiar listeners or only in context | State those conditions and keep disagreement visible |
| Listeners can recreate it just as often after ordinary replay | The added explanation has yet to show instructional value |
| Predicted effects repeat on held-out material, controls fare worse, and guided listeners transfer the idea more often | Expand that use case and repeat with a new performer |

Report paired rating differences, medians and distributions, counts in each direction, artifact reports, and the share who transfer the idea under each condition. For forced-choice detection use a balanced test such as ABX, where X matches A or B and chance is 50%. Do not confuse that with an effect rating. Track repeated trials by listener and recording. Small exploratory counts deserve raw results and uncertainty, not a marketing accuracy number.

## Second experiment · can the method travel?

If the first test works, aim for **25 passages across five groups**, five each. Proposed groups are Western tonal performance, contemporary produced songs, Hindustani, Carnatic, and a fifth practice chosen with a practitioner, preferably jazz for the timing question. This is a feasibility set. Five examples cannot validate a tradition.

- Use three for exploration and reserve two per group before tuning. Keep related takes, works and performers together on one side of the split. If this is impossible, report the overlap.
- Have someone familiar with each practice choose a question, mark a moment and predict a result. Preserve disagreement. Where no practitioner is available, leave that interpretation unvalidated.
- Include a free-pulse example, overlapping phrases, a changed return, an unchanged return, a changed feeling without an obvious production change, and a case where one instrument does several jobs.
- Test an entrance shift, accent change or altered pitch gesture only when it fits that passage. Use existing editable sources first. A new performance can provide a useful comparison while changing several things at once.
- Compare automatic proposals against manual listening, fixed spacings or simple recurrence as appropriate. Report each group separately, including abstentions and failures. Decide practical improvement thresholds after the feasibility set and before a larger untouched evaluation.

**Do not combine these results into one Song DNA percentage.** A precise timing estimate, a plausible reading of a phrase, an audible difference and a worthwhile learning experience answer four different questions.
