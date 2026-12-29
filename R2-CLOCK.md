# R2 timing and rejection decision

Keep CPU as the manual research baseline, with frozen MuQ available for experiments only. No training, R3 or automatic placement. [Plan](R2-CLOCK-PLAN.md) and [prior measurements](R2-NATURAL.md).

## Army diagnosis

The original proxy centered a 24-second excerpt on two changes in overall volume. Another clock compares the timing of energy in eight Fourier bins centered at 20 through 160 Hz. It searches only near an existing reference, uses the same recording, and shares spectral leakage with the tonal matcher. This is sensitivity analysis, never independent truth. The target search, proposals and original failures remain frozen.

| Target | Trials | Old midpoint within 2 s | Alternative midpoint within 2 s | Both alternative edges within 400 ms |
|---|---:|---:|---:|---:|
| Marine 2017 |8|8|8|8|
| Navy |4|0|4|4|
| Marine 1999 |8|7|3|3|
| Army |12|0|10|10|

All three Army comparisons place the center at 138.35–138.625 s versus 135.90 s from volume. Ten suggestions agree with this alternative within 250 ms at the midpoint. Two abstentions remain. A volume change probably precedes the comparable musical center. Matching the same accompaniment or a repeated beat can also create agreement. The alternative loses four earlier hits on Marine 1999, all from Navy. The winning and competing correlations there differ by only 0.015. Do not apply a global shift or select the better clock per case. Edge results concern ten-second context windows, not listener-marked phrases.

## Hard negatives

Added two public-domain US Marine Band recordings by the same composer, [Sabre and Spurs](https://commons.wikimedia.org/wiki/File:Sabre_and_Spurs_-_U.S._Marine_Band.ogg) and [The Washington Post](https://commons.wikimedia.org/wiki/File:Sousa%27s_%22The_Washington_Post%22_-_United_States_Marine_Band_%282017%29.ogg). No accepted false proposals in 24 forward or 40 reverse and between-march tests. No proposals on 12 repeated masked Army trials. These are correlated searches with only two additional works. A fixed three-statement rule can reject unrelated material simply because the expected form is absent. This does not validate general rejection. The only prior code change allows an explicit source frame for reverse tests.

## Wind and brass timing evidence

[ChoraleBricks v1.0.0](https://zenodo.org/records/15081741), Balke, Berndt and Mueller. The [paper](https://www.audiolabs-erlangen.de/content/05_fau/assistant/00_balke/01_publications/2025_BalkeBM_ChoraleBricks_TISMIR_ePrint.pdf#page=8) distinguishes checked annotations from alignments awaiting verification. Used only numerical alignment tables, with each CSV checked against its archive CRC. Ten works, 193 tables, 40 part comparisons, 249 eligible paired blocks. At the supplied corresponding positions all 249 agreed within 400 ms at both ends. The parts share conducting cues. This measures synchronization, not retrieval quality or perceived prominence.

| Timing-only diagnostic | Correct | Wrong position | Abstain | False when position removed |
|---|---:|---:|---:|---:|
| Closest normalized onset pattern |188|61|0|195|
| Unique match with all relative edges within 100 ms |52|21|176|22|

The exploratory rule rescued eight and lost 144 correct positions. Seven works still had absent errors. Reject it for default use. The correct location can have rhythmically equivalent substitutes. These block comparisons use known part and presegmented targets, not mixed audio search.

## Evidence review and stopping rule

Reviewed the 33 existing Markdown records by topic and decision, tracing the R2 instructions, project plan, pilot measures, owner review and prior results. Older proposals and pauses are historical. The owner's four judgments about energy, tune, backing and phrase role remain separate. The only claim under test here is occurrence identity. Previous cost and licence results remain in R2-RESULTS.md. New scripts run offline as diagnostics, with no change to default latency.

Other sources checked include [URMP](https://labsites.rochester.edu/air/projects/URMP.html), [MedleyDB](https://medleydb.weebly.com/description.html) and [PHENICX-Anechoic](https://www.upf.edu/web/mtg/phenicx-anechoic). Individual tracks or note annotations are useful, but I could not verify linked, independently marked passages with measured part levels across naturally mixed arrangements. No recordings from these collections were used.

End this exploratory iteration. Reopen default selection when a blind collection is available. Require a work and arrangement ID, original mix, time-synchronized isolated contributions at original mix gain or documented equivalent, independent start and end marks, part identity, level relative to other parts over the same span, and separately recorded listener audibility. Preserve disagreements. Include wrong repeats and same-style absent controls. Split by work before scoring. Compare CPU and frozen MuQ with the same candidate budget and false-claim risk using PILOT-PROTOCOL.md. Do not infer a listener's emotion from a match.

## Reproduction

From the private pilot directory run Python with -B and the Restart script path. Retained outputs are read-only inputs for checks. Use fresh output names for reruns.

- r2_clock.py clock1.json uses three2.json and army1.json.
- r2_marches.py marches1.json uses sabre.ogg and post.ogg with respective SHA256 F658935E290731F763327C70ECECBD74919BEF9E0A634E7807F116A64CFA5336 and 665CFB26C89EC26AD26C013988ACA06AAFCA5CC2C9AD7C07F2D820D954F3534C.
- r2_bricks.py bricks1.json and r2_bricks_check.py bricks2.json use cbfull.bin (last 218065 bytes of 01_AudioAndAnnotations.zip) and cb-LO-HI.bin inclusive byte ranges for each alignments directory up to the next non-alignment entry. No recordings or score files are needed.
- check_r2_clock.py, check_r2_natural.py and r2_regression.py r2cache ev2.json real2.json verify the retained diagnostics. To roll back, omit the new scripts and remove the optional query_frame argument and its conditional in r2_three.candidates. Earlier calls still use the same marked start.


## Independent validation status

The R2 timing, natural passage and frozen model regressions passed on the retained local evidence. These replays do not satisfy the unfamiliar arrangement gate.

The Winterreise annotations provide human-marked boundaries across performances of voice and piano. They do not link those boundaries to calibrated part contributions across changing arrangements. ChoraleBricks provides separately performed parts and timing tables suitable for controlled mixes. Those mixes would test known gains and instrumentation under controlled conditions. They do not establish the original balance of a naturally mixed performance. No qualifying blind collection was available for the full comparison.

Keep the R2 gate open. The remaining run needs fresh arrangements with independent timing marks, documented part levels, and absent or wrong-repeat controls. Freeze labels and compare CPU and frozen MuQ under the same proposal budget. R3 and any training await their respective approvals.
