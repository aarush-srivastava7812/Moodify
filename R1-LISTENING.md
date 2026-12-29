# R1 listening checkpoint

Listen before reading scripts. In the local pilot folder, R1-listen/five-pairs.wav contains five reference/candidate pairs at 0, 13.8, 21.6, 32.4 and 40.2 seconds. One second separates the sounds and two seconds separate pairs. Give a first impression of same core, backing/rhythm only, different or unsure. Say if only part matches or either edge sounds cut off. No technical vocabulary needed. Two pairs use filtered-noise controls, three use local public-domain performances. This is one listener reviewing selected suggestions. It cannot establish recall or accurate boundaries across a repertoire.

## External review

[Cover Song Variation dataset](https://www.projects.science.uu.nl/COGITCH/CSV/) by Bountouridis and Van Balen. [Paper](https://research-portal.uu.nl/ws/files/6425814/TheCSVdataset.pdf) describes manual grouping after automated segmentation. The readme describes vocal onset alignment. The authors supply corresponding section identities independently of Moodify. No second independent end-boundary adjudication was verified. This is an already-cut section retrieval test. No audio or MIDI imported.

Use Data.zip ranges 158562–3398633 and 20789533–21089532 as csv-features.bin and csv-tail.bin. check_covers.py verifies both hashes. 243 distinct pooled matrices across 60 section groups. Two empty entries skipped (25A-3 and 25B-1). The benchmark groups by numeric filename family, not inferred artist. Families divisible by three form development (86 clips, 15 IDs), others evaluation (157 clips, 32 IDs). Other sections in the same family excluded, including from absence tests. Absolute times are normalized into 32 bins. Use maximum cosine over twelve consistent shifts. Each method uses the highest unrelated development score as its own strict review threshold. Test queries share candidate pools, so counts are dependent.

| Method | Top one | Top three | Correct reviews | Wrong reviews with mate present | False reviews with family removed |
| --- | ---: | ---: | ---: | ---: | ---: |
| Uncentered | 83 | 97 | 13 | 1 | 5 |
| Time-centered pitch profiles | 110 | 121 | 38 | 0 | 0 |

119 withheld with centered features. This is a tradeoff, not a validated rejection probability. No claim of independent full-track localization.

[Krause et al., ISMIR 2020](https://www.audiolabs-erlangen.de/resources/MIR/2020-ISMIR-LeitmotifClassification) provides timed motif instances across 16 performances. The downloaded annotation archive contained 38448 positive-length instances across ten motifs. Performance variation of a shared score does not establish different arrangements or independently judged endpoints. No audio retrieval score claimed.

## Quiet returns

The optional test inspects an unshifted, equal-duration candidate already shortlisted by check_diagnostic.py. Require its strongest or separated second spectral peak to follow the query peak within 20 Hz on at least 70% of frames in each half. A secondary peak must reach 20% of the largest magnitude. Retain the earlier 0.75 tonal route. Do not apply this experimental rule to the main matcher.

Old six families recovered all buried controls. Four new seed batches, six families each, recovered 21/24 buried returns versus zero previously. Two misses occurred before verification and one at the gate. All 48 other positives remained accepted. No false reviews over 24 empty and 24 deliberately stripped pools containing same-backing decoys. These are controlled signals with a shared generator and frame grid. Shared spectral peaks in natural audio remain a risk.

## Reproduce

From the local pilot directory, with the files described above and the checkpoint fixtures present, use fresh output names and a nonexistent R1-listen directory for regeneration. All scripts are additive and can be omitted to restore previous behavior.

    $r = 'D:/Opencode_/Moodify Restart'
    python -B "$r/check_covers.py" covers1.json
    python -B "$r/check_masked.py" masked1.json
    python -B "$r/make_r1_listen.py"

R2 remains paused. Keep any owner ratings distinct from the generator key. If a proposed core is inaudible, record that failure even if the signal is mathematically present. For full independent validation, obtain separate human start and end labels in both arrangements before viewing system predictions.
