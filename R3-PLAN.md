# R3 plan and decision rules

R2 natural passage validation is deferred until independently timed arrangements with documented levels become available. CPU shortlists remain the manual reference. R3 starts with known parts. Ask the owner before any training.

## Research basis

[Symbolic Symphony Set](https://github.com/iis-mctl/mctl-symphony-dataset/tree/f845a46314fc603259bbe9bdf773a7bb2d235295) supplies separate instrumental texture intervals across four works. [Comparative orchestral texture study](https://github.com/clarelinzx/orchestral-texture-classification) evaluates track and bar labels using local context. [ChoraleBricks](https://zenodo.org/records/15081741) supports alternative instrumentation but the same written part can have different jobs. [JazzSAMBA](https://pnlong.github.io/jazzsamba-demo/about.html) marks soloists and bars. Solo status alone cannot establish all three roles.

## Sequence frozen before evaluation

1. Download only S3 orchestral texture CSVs. Verify Git blob identities. Check interval units and label vocabulary on Mozart 41. Preserve simultaneous labels. Treat gaps as unknown. Reserve Beethoven 9, Dvorak 9 and Tchaikovsky 6 as whole works. Report annotation coverage, within-part changes and overlaps. A change in melody carriers is a candidate for review. It does not prove continuity of a theme.
2. On adjacent annotated bars compare copying the previous role set to a simple fixed three-bar majority using only past labels. Score both on identical full-history cases. Report per-role precision, recall, F1, macro F1, and exact changed-set recovery. This tests temporal smoothing with an oracle history, not role extraction from sound.
3. Use original generated diagnostic signals with known sources. Track an isolated query moving from A to B, simultaneous A and B, A switching to support, and absence with a same-player decoy. Compare loudest, highest-frequency and query similarity rules with a fixed threshold. Score clean sources and sum separately, retaining ambiguous outcomes. Measure switch timing. Do not assign instrument identity from a single mixture channel.
4. Compare results with held-out role references. Require actual independent role evidence before claiming a role detector. Keep training gated. Defer separation until synchronized reference parts and a working separator are available. Record failure cases and a checkpoint decision. Push only research scripts and documents to Restart.

Before held-out scoring, correct bars to beats per S3 section 4. Sample at beat centers with half-open intervals, union overlapping roles, exclude missing history. For the generated test use 24 deterministic seeds, eight seconds each, a four-second reference cycle of random frequency bins, 0.2 s windows. A carries the idea for seconds 0–3, B for 2–6, both for 2–3, neither for 6–8. A also pulses throughout. Require normalized spectral similarity above 0.8. Use no classifier or training.
