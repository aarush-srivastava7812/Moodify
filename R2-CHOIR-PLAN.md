# R2 choir protocol

This is an annotation-based R2 diagnostic. Do not render notes or feed numeric labels to MuQ. No weights or optimization. Record silence, unavailable examples, same-piece false reviews and different-piece false reviews separately. No claim of measured audibility or real mix level.

Dagstuhl ChoirSet v1.2.1. Use the DYN pYIN estimates for one singer per section. Query each isolated quartet line at the nearest active six seconds to 25, 50 and 75 percent of the piece. Require 70 percent active frames and three pitch bins. Pair take 1 with full choir take 2, then reverse the take numbers. Use only the published beat grids for evaluation, never to select the search interval. Compare both bounds within 400 ms and interval IoU at least half. Development Locus Iste, evaluation Tebe Poem. Include a negative with that section removed from the same performance. Calibrate each method strictly above the largest development omission score. Independently compare real full ensemble against the other composition.

Compare register-free pitch classes to absolute semitone bins with the same bounded subsequence matcher. Both allow a different tempo but assume the same key. Compare the actual four-part feature stack and a three-part stack after deleting the queried section. Stack means combined annotation evidence, not waveform audio. The missing part may still be doubled. Withhold low confidence. No labels from the evaluation set used for selection.

ESMUC Haydn Der Greis. Query the middle active six seconds of each available first and second isolated SATB section (singer 1). Target full takes one and two, each reduced to the same four singers. Repeat part removal, and compare with Dagstuhl Locus Iste full take 1 as unrelated reference. Transfer thresholds unchanged. No timing credit without independent annotations. Report how many isolated queries are too short or sparse. Treat repeated queries as dependent.
## Follow-up after initial results

The normalized score favors exposed lines. Probe a target representation capped separately per pitch, so other voices cannot dilute a present pitch by increasing the denominator. Add two seconds of context on each side where available. Keep the same 6-second marks. Require the proposed order to beat 15 block permutations of the entire search, and use the difference from the strongest shuffle as the review statistic. Freeze above both zero and the largest omission statistic on original Locus Iste. Test on additional takes before any tuning. Compare to register baseline with unchanged original cutoff. Additional LI quartet B takes 3 and 4 versus full 1 and 2. Additional TP quartet A takes 1 and 2 versus full 3 and 4. Additional Haydn singer index 2 sections 1 and 2 versus full 3 and 4. These are performance-level checks reusing works. No independent new work or audio model claim.

## Final diagnostic on unused Locus Iste takes

After seeing the omission errors, test whether pooled matches jump across voices. At the existing best path, require some single unlabeled singer to support at least 70 percent of the active query pitch weight in each half, same singer in both halves. Keep the frozen shuffled threshold. Never give this verifier the identity of the desired voice. Check quartet A takes 5,6 and quartet B take 5 against full take 3. Three queries per voice per quartet take. Report exact, missed, false omission and unrelated outcomes. These new takes share a work and target, with singer overlap in quartet B. Individual stems are privileged information unavailable to a mix-only model.

## Post hoc ambiguity analysis

Five confirmed timing errors clustered about 83 seconds early. Test an optional abstention rule on the same final 36 cases. Accept a single-voice-confirmed location only if an 18-second window (six extra seconds either side) agrees to within 400 ms at both core edges. Keep all failures in the original record. Post hoc counts only.
