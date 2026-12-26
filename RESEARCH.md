# How musicians tell a story

[Scope](README.md) · [Proposed measures and tests](METRICS.md)

## The central finding

When a person points to a moment, they might be hearing a change in sound, a relationship between players, a memory of something much earlier, a word finally making sense, or an expectation that was deliberately left hanging. A list of instruments answers just one of those questions.

**Preserve the whole performance. Describe a moment by what led to it, what happens, what overlaps it, and what it changes later.** These relationships can cross any proposed section boundary.

This desk review began with competing ways to divide music by source, notes, beat, phrase, production change, text and listener response. I pursued cases where two approaches would give different answers, looked for a musician’s account or a measured result, then asked what observation could prove the interpretation wrong. The examples are selected for diagnostic power. They do not establish how common anything is across the world.

## 1 · Marcin gives us the first design test

In [his GRAZIA interview](https://grazia.sg/celebrity/marcin-polish-guitar-player-art-of-guitar-world-tour/), Marcin describes *How Music Works* as a way to show people how he performs live after viewers questioned the authenticity of earlier performances. [The release credits](https://www.youtube.com/watch?v=t1N7gq0u6bE) name Marcin on guitar and production, Marcin and RJ Pasin as composers, and RJ Pasin for mixing and mastering. Credits answer who worked on a release. They cannot establish the origin of each sound or how many takes were recorded.

The more useful clue is in [Marcin’s Guitar.com interview](https://guitar.com/features/interviews/fretbuzz-marcin-dragon-in-harmony/). He describes using hits on the guitar body to fill gaps between the melody and harmony. That suggests four different answers to “what is this?”

| Question | Possible answer in a percussive guitar performance | Evidence needed |
| --- | --- | --- |
| What made the sound? | One guitar | Performance evidence or player testimony |
| What did the player do? | Tapped the body while a string continued ringing | Synchronized observation or a verified demonstration |
| What job did it do? | Kept time, answered the melody, or accented a gap | Timing relative to the surrounding notes and other taps |
| What did I experience? | I heard two players, or felt the rhythm keep moving during a pause | A listener’s report |

One action can do several jobs. Several sources can also form one perceived gesture. A separator that returns a drums channel has yet to establish any of those relationships. A recorded guitar tap and a ringing string may be inseparable without damaging both.

**A test worth doing.** Use an original performance with an independently editable tap. Compare a gap filled by the tap against the same tap moved under a melodic attack, preserving the number of taps and their gain. Ask where listeners hear a reply and whether momentum continues through the gap. If the moved tap becomes inaudible under the note, masking is a rival explanation. Check audibility separately. This is a proposed experiment inspired by his method. I did not analyse or reconstruct the released track.

## 2 · Where does a phrase end?

### Western classical performance

A cadence is a musical arrival. [Open Music Theory](https://openmusictheory.github.io/cadenceTypes.html) treats it as a meeting of harmony, melody, rhythm and formal position. [Research with trained violinists](https://online.ucpress.edu/mp/article/39/3/268/119730/Violinists-Employ-More-Expressive-Gesture-and) studies how expressive timing and physical gesture articulate resolutions. The score, the performance and the listener’s sense of closure can each tell a different part of the story.

Compare two performances of the same passage. Mark the end of the bass movement, the melody’s landing, the next voice’s entrance, local slowing and the decay into silence separately. A line can continue over a harmonic arrival. If listeners disagree about the end, ask which line they followed. Keep both timestamps. In a passage with several independent lines, trace when another voice imitates or interrupts the first.

A stronger experiment comes from [Bigand and Pineau’s harmonic-context study](https://pubmed.ncbi.nlm.nih.gov/9360482/). Changing earlier harmony affected expectations about the ending even when the local evidence was held constant. That gives us a rare test where the target sound can stay identical. Its scope is tonal harmony. Extending this result to a groove or a rāga is a hypothesis.

### Hip-hop, songwriting and the meaning of words

[Kyle Adams](https://mtosmt.org/issues/mto.20.26.2/mto.20.26.2.adams.php) analyses hip-hop phrases using syntax, motive and harmony. A repeating beat can restart while the sentence is still going. Mark the spoken thought, breath, repeated rhythmic shape, stressed syllables, rhyme and accompaniment loop independently. Ask which event makes the listener feel the thought is complete. Transcription alone loses much of this.

[Pat Pattison’s songwriting account](https://online.berklee.edu/takenote/prosody-in-music-and-songwriting/) asks how the elements of a song support its central idea. Also allow deliberate friction. A bright delivery can work against the words. [Thompson and Russo](https://research.bond.edu.au/en/publications/the-attribution-of-meaning-and-emotion-to-song-lyrics/) found that musical presentation shifted interpretation for some texts and that familiarity mattered to meaningfulness.

For a repeated line, record who is speaking, whom they address, what the listener learned between occurrences and how the delivery changed. A promise may sound like a regret on its return. Require verified text and someone who understands the language before making that claim. Withhold the artist’s intent unless they have stated it. A listener can still mark a breath or change in intensity without knowing the language.

**Implication.** Keep overlapping phrase, text, accompaniment and formal annotations. [McFee and colleagues’ hierarchy study](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2017.01337/full) gives a way to evaluate several valid structural readings. A single list of mutually exclusive verse and chorus labels discards evidence.

## 3 · What makes a melody itself?

### Hindustani music

[Ganguli and Rao’s discussion of Deshkar and Bhupali](https://transactions.ismir.net/articles/11/files/submission/proof/11-1-394-2-10-20190102.pdf#page=2) gives a decisive counterexample to identification by note inventory. The two rāgas share a set of notes. Which notes receive weight, where a phrase rests, and its characteristic movement matter. A pitch histogram preserves duration information but loses the order of traversal.

The [MTG Hindustani tutorial](https://mtg.github.io/IAM-tutorial-ismir22/indian_art_music/hindustani-music.html) distinguishes the unmetered ālāp from elaboration within a rhythmic cycle. [Darbar’s account](https://darbar.org/what-is-tala-beyond-just-rhythm-and-providing-a-beat/) describes how musicians maintain a sense of cycle position even through interruptions. An absence of attacks can be musically timed. In rūpak tāl even the cycle’s first beat, sam, is a khālī, marked by a wave. Picking the strongest transient would be a poor definition of sam.

Record the performer’s tonic, path relative to it, resting points and characteristic phrases. Mark whether a cycle applies. Where it does, ask a practitioner to mark the return before evaluating an automatic detector. A heavy accent and an important point in the cycle need separate fields.

### Carnatic music

The [MTG Carnatic tutorial, Figure 7](https://mtg.github.io/IAM-tutorial-ismir22/indian_art_music/carnatic-music.html) documents an Akkarai Sisters performance in which a notated note is realised by oscillation on either side of its theoretical pitch. In that situation a pitch correction tool could remove the identity of the gesture while improving agreement with a simplified score.

[Nuttall, Serra and Pearson](https://repositori.upf.edu/bitstream/10230/60674/1/nuttall_DLFM_svar.pdf#page=5) examine how the neighbouring musical context relates to the shape of a svara. Their [reproducible analysis](https://github.com/MTG/svaraforms-coarticulation) includes pitch plots. Preserve the approach, turns, extent, duration, destination and departure. Ask a musician whether two performances retain the identity of the gesture. The size of a slide alone will not answer that question.

### Arabic maqam

[MaqamWorld](https://www.maqamworld.com/en/maqam.php) describes *sayr*, the melodic course through a maqam. [Sami Abu Shumays](https://maqamlessons.com/analysis/media/MaqamAnalysisAPrimer_MTS3502_Shumays2013.pdf#page=15) discusses historically situated paths and conventions. Track which tonal region a phrase explores, how it moves and where it returns. Avoid translating it into a single Western key or treating maqam and rāga as interchangeable.

**Implication.** A continuous pitch trace is reusable. The interpretation depends on the practice, passage and musician. A recording with several simultaneous lines may have no trustworthy single pitch trace. Preserve that uncertainty.

## 4 · What makes people move together?

In [an experiment with jazz musicians](https://www.nature.com/articles/s42005-022-00995-z), slightly delaying a soloist’s downbeats relative to the rhythm section while synchronising offbeats increased rated swing under the tested conditions. A single average delay hides this distinction. Examine the timing relationship separately on different parts of the beat. Random timing variation is a poor substitute for that relationship.

[David Locke’s Agbadza edition](https://sites.tufts.edu/davidlocke/files/2012/01/Agbadza-Critical-Edition-final-DL1.pdf#page=3) describes Ewe song, bell, interacting drums, language and dance together. A useful first annotation is the relationship between a call, a response and a recurring bell pattern. Ask a dancer where the movement falls. Audio alone cannot establish the dance, the drum language or its cultural associations. This example concerns Agbadza specifically.

[Jacoby and colleagues](https://pubmed.ncbi.nlm.nih.gov/38438653/) measured reproduction biases in 39 participant groups across 15 countries. Simple ratios occurred widely, with different ratios favoured by different groups. The experiment concerns reproduced rhythms. It gives no universal meter for full performances. [Witek and colleagues](https://journals.plos.org/plosone/article?id=10.1371%2Fjournal.pone.0094446) found an intermediate level of syncopation elicited the most desire to move in their experiment. Turning that into a universal optimum for groove would exceed the evidence.

**Implication.** Record felt pulse, actual event timing, relation between parts and desire to move separately. If listeners tap at half and double speed, preserve the two plausible readings. Test which reading serves the musical task.

## 5 · A producer can write a phrase with sound colour

[An analysis of continuous processes in EDM](https://mtosmt.org/issues/mto.21.27.2/mto.21.27.2.smith.html) describes how continuous changes build toward drops. [Drew Nobile’s work on pop forms](https://mtosmt.org/issues/mto.22.28.3/mto.22.28.3.nobile.html) shows why a chorus and a textural climax can come apart. The listener might anticipate a huge chorus and encounter a sudden thinning instead.

Trace the build, the gap, the return and the aftermath. Which frequency ranges disappeared? Did the number of distinct attacks change? Did a voice move forward as the surrounding texture thinned? [Sound On Sound’s mixing guidance](https://www.soundonsound.com/techniques/creating-sense-depth-your-mix) discusses depth in the context of other parts. Stereo width and perceived distance are different quantities. Flag perceived depth as a listening judgment.

[Finneas on Song Exploder](https://songexploder.net/transcripts/billie-eilish-transcript.pdf#page=4) describes a snare through an image of metal hitting a hard surface. [Kae Tempest and Dan Carey](https://songexploder.net/wp-content/uploads/2022/08/Song-Exploder-Kae-Tempest-Transcript.pdf#page=2) describe building a beat and reacting to each other. Let musicians describe a sound in their own words before offering technical candidate explanations. An image like “metallic” might concern the attack, a pitched ring, or both. Compare them separately.

**File away a rival explanation.** A fuller return may simply be louder. Compare the original mix and a version with level controlled. When testing a deliberate volume change, preserve that change and match the unaffected surrounding audio instead.

## 6 · The whole song changes what the moment means

[Elizabeth Margulis’s *On Repeat*](https://academic.oup.com/book/9924) makes repetition central to musical experience. A useful song map links the first occurrence, later returns and what happened between them. For each return, mark what stayed, what changed, what was expected to return but did not, and how the listener’s response shifted. Let the same device serve a new purpose as the piece develops.

A practical listening routine adapted from [Dennis DeSantis’s *Making Music*](https://makingmusic.ableton.com/active-listening) is to hear the entire piece once, mark a moment without prompts, then follow one part through it, then return to the full mix. Record the first impression before repeated listening changes familiarity. A [listener’s Reddit account](https://www.reddit.com/r/musictheory/comments/i9r70x) describes the gap between writing down pitches and understanding why a solo feels powerful. That is an anecdote that suggests a question, never a measure of demand.

Separate three claims.

- **Expression** asks what the performance seems to convey.
- **Experience** asks how this particular listener felt and what they wanted to do.
- **Intent** asks what the creator meant, when that evidence exists.

[A review of felt and expressed emotion](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2013.00837/full) describes how the first two can differ. [Cowen and colleagues](https://pubmed.ncbi.nlm.nih.gov/31907316/) found at least 13 dimensions of subjective experience across US and Chinese samples. This supports asking for more than happy or sad. It does not give us a universal list of 13 emotions. Preserve free descriptions, familiarity, language knowledge and competing responses. Ask a narrower question such as “how much were you waiting for something?” only after collecting an unprompted answer.

## What this changes for Moodify

A recording can support factual credits, musical analysis and several personal readings at once. A useful explanation points to an audible comparison, tells us what evidence would weaken it, and says which parts could genuinely be edited. Predicting every instrument in a file would still leave the most interesting relationships unanswered.

The earlier B3 checkpoint provides a warning. At commit `d217817`, `docs/b3-checkpoint.md` reports boundary F1 of .239 against .320 for fixed spacing at three seconds on 103 short excerpts, 58.9% word error on one 20-excerpt singing test, and flute flags on all 50 flute and 50 veena examples with one performer per group. These describe those samples and settings only. The restart should inherit the tests and caution before trusting any output.

## Evidence limits

This is a targeted review of public text, practitioner material, book sections or summaries, papers, indexed excerpts and code documentation. Some sites offered only excerpts or abstracts. I used the indexed Marcin interviews, release credits and research extracts for the claims they directly supported. Direct Instagram results were insufficient to verify the technique. I did not infer gestures from a post, conduct interviews, listen to the commercial master, run new models or recruit participants. Jazz, Arabic maqam and Agbadza are challenges for the proposed approach, with no claim of validated coverage. The [test plan](METRICS.md) is a proposal.
