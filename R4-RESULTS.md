# R4 initial decision

Retain editable speech proposals only. Checkpoint D awaits human review. No training. [Protocol](R4-PLAN.md). The annotation audit supersedes the preliminary assumption of sparse ends. All 21580 rows in 79 pinned files had finite nonnegative starts and finite ends at or after the start. No descending starts. Median positive inter-onset gap 328 ms. These are timing statistics. No song audio was obtained from Jamendo.

## Frozen comparison

Six speakers, two occurrences of each of three digits per speaker. Errors in milliseconds from trimmed clip edges. The second speaker has the same transcript with independently timed clips. Score the first voice. Report a wrong repeat if a proposed start is closer to the other occurrence. All complete controls returned 36 proposals. No independent human speech boundary marks were available.

| Condition | Median | P95 | Within 100 ms | Within 250 ms | Wrong repeat |
|---|---:|---:|---:|---:|---:|
| Uniform slots |150|231|7|35|0|
| Clean |44|232|25|35|0|
| Equal RMS band |77|294|21|30|0|
| Estimated vocal |130|857|17|22|2|
| Competing speaker |112|354|18|31|0|

Forced alignment placed all six deliberately deleted words. Of the other 30 words in those trials, 19 landed within 100 ms and 27 within 250 ms. Forced placement alone cannot certify that a crucial word was heard. In a post hoc check, greedy decoding found fewer than two occurrences of the target in all six deletions and in one intact control. These tiny paired controls give no production threshold. The real Navy solo opening smoke check found two of four expected word types among 11 decoded words in 12 seconds. There is no singing timing score. Retain the raw mixture for review. Separation increased timing errors on these short clips.

## Exchange

Run the listening questions before reading the manipulation key. Listen once each to A and B. What did the second person deny? What did they seem to be correcting? Which word stood out? Rate naturalness 1 to 5 or say unsure. Record disagreements and review time. Both roles use one synthetic English voice at different rates. Level is the only experimental change. No beat grid is defined. The original plan's sender and color readings are hypotheses. The denial can leave both the sender and color uncertain.

A raises blue by 5.90 dB and B raises I by 5.67 dB relative to neutral. The not interval stays at -27.98 dBFS. Approximate pitch movement and inter-onset duration stay fixed for these three intervals. The speech decoder returned 13 words including the negation on all three renders. Presence of a negation does not establish the listener's interpretation. Exact word ends are left null in review.json. Zira reports starts only. Measurements use start to next start, including any pause, with first 50 ms level as attack evidence. The pitch statistic is a simple autocorrelation estimate and can contain octave errors.

## Reproduce

Use the private pilot working directory. Save the recursive GitHub indexes for the two revisions in r4_data.py as digits4.json and timings4.json. Run r4_data.py. Credit the [FSDD contributors](https://github.com/Jakobovski/free-spoken-digit-dataset) and [JamendoLyrics authors](https://github.com/f90/jamendolyrics). The clips are local only. Use Windows PowerShell with Microsoft Zira Desktop for r4_speech.ps1 in a fresh folder, then Python r4_exchange.py. The script creates exchange4 by default. Use the R2 environment and [official speech weights](https://download.pytorch.org/torchaudio/models/wav2vec2_fairseq_base_ls960_asr_ls960.pth) as r4-speech.pth, plus R3 base weights, france-navy.ogg and usa-solo.ogg. Run r4_align.py r4digits1.json then r4_check.py evidence4.json. Use r4_report.py r4digits1.json to replay scores. Use fresh output paths for new runs. Wav2Vec2 uses a 20 ms frame step. The debug check expects r4digits1.json. Reference times and predicted spans stay separate.

Await independent singer timing, listener answers and correction cost before testing a singing-specific aligner. No second language evaluation, natural sung original exchange or human adjudication yet. R5 remains pending.

## First exchange review

One listener thought the intended message might differ but could not identify the difference. The listener singled out “did” once, without specifying a recording or speaker, and reported that neither response felt unnatural. The actual prompt asked a yes/no naturalness question. No numeric rating or review time was collected.

The start-to-next-start level for “did” was identical across A, B and neutral within each speaker role (question −24.19 dBFS, reply −24.11 dBFS). The word occurred in both turns. Its salience cannot be attributed to the gain edits. The intended contrast between color and sender was not established for this listener. Preserve this as a failed meaning contrast. A future independent trial should collect a separate interpretation for each recording before revealing the target words. Human singing boundaries and correction cost remain open.
