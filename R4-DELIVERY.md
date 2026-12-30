# R4 delivery and singing protocol

Freeze before generating variants or running forced alignment. The listener reported “did” once without specifying the turn. Include did in the reply alongside I and blue, without assuming the listener meant that particular occurrence. Use original Zira word events. Test pitch up three semitones, duration multiplied by 1.35 and 180 ms silence before the word, one change at a time. Preserve surrounding samples. Match the processed interval RMS to the original. Check the pitch change, duration, preceding silence, level and greedy recognition of the negation. Event intervals include adjoining sounds. Keep listener meaning unknown. Run neutral through the same analysis. No fitted parameters.

Natural singing diagnostic. Before forced alignment inspect the first 12 seconds of the 88.109 s public-domain Navy solo via a 1200 pixel spectrogram and 20 ms RMS. Opening five word onset proxies in seconds 1.50, 2.24, 3.13, 3.80, 4.40. Approximate consonant/voicing marks from the analyst model, with prior knowledge of the opening. These are not human reference labels. Use 0–6.12 s. Compare equal slots, frozen English speech CTC, and the same CTC after a 0.8 duration compression, mapping back to original time. Compare solo, plus equal RMS instrumental accompaniment, and estimated vocal. Do not select a method from five words. Keep the singing-specific model gate pending human timings. No training.

## Results and decision

Keep machine timestamps as editable proposals. Withhold automatic interpretations of contrast. Do not promote a separation or speed setting on this excerpt. R5 awaits the owner decision. No training occurred.

### Original English exchange

Ten local variants include one neutral and three conditions per target. The original report of did could refer to either speaker. All interventions apply to the reply. Target RMS matched within 0.000001 before PCM quantization. Rubber Band processing via FFmpeg operated on padded word-to-next-start intervals. Pitches use median autocorrelation estimates. These are acoustic measurements, not contrast or naturalness judgments.

| Target | Pitch condition measured semitones | Extra duration ms | Pitch drift during duration edit | Added silence ms |
|---|---:|---:|---:|---:|
| I |3.04|68|+0.42|180|
| did |3.14|123|+0.08|180|
| blue |2.92|154|-0.06|180|

The English greedy decoder retained the negation in 10/10 and matched the full normalized exchange in 9/10. The pause before blue yielded a transcript mismatch. The added silence before I extends the gap between speakers, unlike pauses inside a turn. Edits can alter adjoining sounds. The listener's first response remains the only human review. Test clips in randomized order without revealing the key. Ask which correction the speaker appears to make, whether the denial is clear and whether the delivery sounds natural. Repeated exposure can cue expectations.

### Natural soprano opening

Source is the [US Navy Band solo](https://commons.wikimedia.org/wiki/File:%22The_Star-Spangled_Banner%22_-_Solo_vocalist_-_U.S._Navy_Band.oga). Additional backing uses the existing France Navy recording. Only the solo is an original performance condition. The added bed is unrelated and intentionally interferes. HDemucs base supplies an estimated vocal. Wav2Vec2 is the existing speech model.

| Condition | Median absolute error ms | P95 ms | Within 100 ms | Within 250 ms |
|---|---:|---:|---:|---:|
| Equal slots |682|1403|0|1|
| Solo |60|404|4|4|
| Solo compressed |75|362|3|4|
| Added band |140|300|2|4|
| Added band compressed |350|449|0|0|
| Separated |760|910|0|1|
| Separated compressed |105|742|2|4|

The solo first proposal starts at 1.98 s against the 1.50 s visual estimate. A sustained vowel can span several pitches. CTC spikes can land inside that vowel. The equal-slot baseline includes initial silence. Starting it at the first proxy instead gives 218 ms median error, using privileged information. Five starts in a single phrase do not establish generalization. No listener-marked reference, manual correction cost or independent sung sentence review is available. Checkpoint D remains open for those reasons.

### Replay

From the pilot folder use the R2 Python environment, original exchange4 inputs and existing R3/R4 checkpoints. FFmpeg must include rubberband. Run r4_delivery.py delivery4 and r4_singing.py singing4.json with fresh output names. Local key.json records manipulations. The second script retains only numerical timing estimates. Existing files remain separate. Do not tune on these examples.

## Clip audit and published evidence

The pitch clip replaces the entire 351 ms reply interval labeled did by Zira. It shifts pitch by about three semitones and matches interval RMS. The interval can include neighboring sound. The listener heard an alien sound, so exclude the clip as a natural emphasis example. The exact cause of that perception was not isolated.

The last clip contains exactly 3969 inserted zero samples at 22050 Hz, starting 2.758685 s into the exchange. Samples before and after match neutral exactly after allowing for the insertion. The reply source begins at 2.594059 s, and 1195 samples before the cut within that reply were nonzero. The cut used an engine word event with no independently checked acoustic boundary. The listener heard the pause in the wrong place. Withdraw the claim that this clip demonstrates a pause before I.

[Breen et al. 2010](https://web.mit.edu/evlab/assets/papers/Breen_et_al_2010_LCP.pdf) elicited spoken focus with different preceding questions and recorded speakers producing the same target sentences. They measured pitch, duration and intensity and tested whether listeners could identify the intended question. Some early pilots without correctness feedback yielded chance performance. The result supports context-driven recording and task-specific testing. It offers no general mapping from a pitch boost to communicative intent.

[Palmer and Kelly 1992](https://www.sciencedirect.com/science/article/pii/0749596X9290027U) asked vocalists to perform settings with linguistic stress and musical meter aligned or misaligned. Both factors independently affected sung duration. [Johnson, Huron and Collister 2014](https://d-scholarship.pitt.edu/downloads/b85eed5c-e9a1-4723-951a-62a250460a0a) tested word identification with 27 listeners and recorded phrases from six singers. Melisma and mismatches between musical rhythm and speech prosody reduced intelligibility. These results support measuring text setting and testing lyric recognition. They do not validate recovery of an intended contrast from singing.

Pause further synthetic contrast edits. A future contrast test should start with naturally spoken or sung takes elicited by distinct contexts, a verified acoustic boundary and a naturalness screen. Withhold the eliciting context from listeners during the intent test and permit an unsure answer. Measure intelligibility, perceived prominence and inferred intent separately. The first feasible Moodify scope is editable word timing and replay with measured delivery cues. Intent detection from singing remains unvalidated.
