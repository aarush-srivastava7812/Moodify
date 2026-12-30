# R4 delivery timeline

The owner narrowed this feature to measuring changes and supporting replay and AI analysis. Earlier semantic experiments remain historical. Other Moodify goals are unchanged.

From a directory containing a local recording, use Python with NumPy, FFmpeg on PATH and optionally praat-parselmouth 0.4.7.

    python -B "D:/Opencode_/Moodify Restart/r4_timeline.py" usa-solo.ogg result.json --mode solo --praat

Choose solo for an exposed voice, mix for a full recording or estimated for a separated voice. The flag describes provenance. All modes measure the input directly. Omit --praat for the NumPy baseline. Use a fresh JSON destination. Standard output shows the timeline. Analysis runs locally in memory.

## Reading the JSON

All times start at the beginning of the decoded recording. The SHA256 identifies the file. The analysis uses 16 kHz mono, 50 ms windows and 10 ms steps. Intervals use frame centers, with ends exclusive.

- pitch_change compares adjacent 120 ms median frequency estimates. A positive semitone difference means a rise. The detector keeps changes of at least two semitones spaced at least 200 ms apart. since_previous_change_ms measures spacing inside a section between quiet gaps. The threshold can miss gradual movement and vibrato can trigger events.
- periodic_run spans sustained pitch tracking with interruptions shorter than 80 ms bridged. change_ms compares duration to the preceding run. Consonants, breaths, backing instruments and pitch tracking failures can split or extend a run. Word durations and tempo require other evidence.
- quiet_gap marks at least 150 ms below the reported RMS threshold inside the recording. It can reflect a vocal pause on a solo. Continuous accompaniment can hide a pause. The threshold uses the louder of -65 dBFS and 30 dB below the 90th percentile frame level.
- For AI use, cite the time and measured quantity. Prefer pitch events with tracker_check agree and octave_risk false. Treat other estimates as review candidates. Agreement means both sides differ from Praat by at most 100 cents with eight valid frames per side. Both methods use autocorrelation and can share errors. Even agreement on a mix does not identify the singer. Leave intent and listener interpretation open.

## Validation

Run check_r4_timeline.py for silence, four known frequencies, rising and falling steps, duration changes, a known 400 ms gap and two gain levels. Each step must land within 80 ms and 0.2 semitones, each gap edge within 40 ms. Run the command above on the Navy solo and repeat with --mode mix on vocal.ogg and ca-j.ogg. See R1-CONTEXT.md, R1-VARIABLE.md and R2-CONFIDENCE.md for recording provenance.

| Recording | Pitch coverage | Agreement | Disagreement | Insufficient | Quiet gaps |
|---|---:|---:|---:|---:|---:|
| Navy solo |84.27%|22|5|6|12|
| USAF jazz vocal |38.04%|25|81|0|1|
| Jarvis historical recording |67.02%|36|87|0|5|

These are tracker comparisons on reused recordings. No human event accuracy estimate. In the solo the 6.885 s apparent drop is disputed. The 3.935 s rise is corroborated. The observed quiet interval spans 9.965 to 10.725 s. No training or automated semantic inference.
