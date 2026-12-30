# R3 mixed recording protocol

Freeze before inference. TorchAudio 2.6 HDemucs MUSDB and MUSDB Plus, evaluation mode only. Decode mono at 44100 Hz, duplicate channels, standardize each input and use 6 s chunks centered in 10 s zero padding. Preserve only numerical measurements.

1. Original mixes. First clip from each of 22 Citizen DJ IDs in r2-sources.json. First six seconds, or available duration. Report median vocal share of summed stem powers by contributor credit, a weak track label. Missing vocalist credit is unknown. For separate instrumental controls take six seconds at 10 s from five military band tracks and piano. Count vocal foreground errors. Report each model independently.
2. Known balance switches. Six 6 s windows starting at 5, 12, 19, 26, 33 and 40 s from Navy solo and USAF band. Match RMS then alternate lead at 3 s by reducing one component 12 dB, both directions. Compare each 250 ms frame with the louder actual input. Compare vocal versus combined accompaniment estimate with an always-band baseline. Report macro F1 and first switch within one frame of the programmed change, count early or absent switches as misses. These are constructed level switches between recordings of the same work, without phrase alignment.
3. Real theme test. Compare five-second exposed trio marks against the quieter trio crops in three Sousa recordings using existing R2 anchors. Evaluate mixture and each model's other stem with the same tonal search. Report approximate midpoint within two seconds and distractor wins. An instrumental stem cannot distinguish clarinet and piccolo. No training or default promotion.
Use 200 ms pitch class spectra on 165–1800 Hz bins, mean cosine across shifts and R2 durations. Compare against the break and Rossini. No audio exported.

## Decision

Keep the original mix for instrumental return search. Retain HDemucs as an experimental voice and accompaniment balance measurement. A louder part can be accompaniment. Checkpoint C still requires independently timed role and idea links in real mixes. No role classifier training took place.

## Measurements

| Test | MUSDB | MUSDB Plus |
|---|---:|---:|
| Vocal share above half, 12 credited clips |10|7|
| Vocal share above half, 10 clips without explicit vocal credits |5|1|
| Vocal share above half, six instrumental controls |0|0|
| Louder input frames correct out of 288 |280|275|
| Macro F1 on louder input |.972|.954|
| First switch on schedule out of 12 |6|6|
| Actual changes matched / proposed / reference |25 / 30 / 31|23 / 29 / 31|

The always-band baseline got 163 frames correct, macro F1 .361. The first switch in the actual input power followed the programmed time in only five of twelve cases. Pauses and natural dynamics can outweigh the gain change. The last row is a follow-up comparison matching the direction of each observed level change once within 250 ms. Twelve mixes reuse six pairs from one composition. These results describe balance, without a listener judgment about melodic leadership.

Archive medians of estimated vocal share were .9996 with explicit credits and .4795 without for MUSDB, .8128 and .0026 for Plus. Credits apply to whole recordings, and missing credits cannot certify an instrumental passage. The 22 excerpts cover blues, classical, folk, jazz and opera. See R2-EXTERNAL.md for Citizen DJ provenance and R1-CONTEXT.md for the vocal and band inputs.

For 20 dependent Sousa trials, the mix and both other stems beat the break and Rossini in 19 cases each. Local timing hits were 16 mix, 17 MUSDB, 16 Plus. All three achieved both criteria in 16. This direct spectrum baseline differs from the previous R2 search. Approximate timing and known anchor errors remain as documented in R2-CLOCK.md. Six-second joins can add boundary artifacts. Broad stems cannot establish which wind player carries the line.

## Replay

Use the existing R2 environment with TorchAudio 2.6.0 and FFmpeg. The [official tutorial](https://docs.pytorch.org/audio/2.6.0/tutorials/hybrid_demucs_tutorial.html) describes the four stems. Obtain [MUSDB](https://download.pytorch.org/torchaudio/models/hdemucs_high_musdbhq_only.pt) as r3-base.pt and [Plus](https://download.pytorch.org/torchaudio/models/hdemucs_high_trained.pt) as r3-plus.pt. The script checks the observed SHA256 hashes and loads weights only. Run r3_mix.py mix3 in the pilot folder and r3_mix_score.py mix3 with ordinary research Python. Use a fresh prefix to recompute. Decode lengths within 10 ms of requested duration are trimmed or padded at the end, including 222 surplus samples on one break. No stem audio, model weights or input recordings are committed.
