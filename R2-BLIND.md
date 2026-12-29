# R2 controlled blind comparison

Freeze before scoring. Generate 12 new seeded filtered-noise families, five-second isolated queries. Change spectrum and independently redraw oscillators for each target. Insert at random 200 ms boundaries into 16 seconds. Compare 0, -6 and -12 dB core to foreground RMS. Each level has 12 correct tracks and 12 reversed-pattern decoys. Remove the correct track for absent trials. Blind rankers to insertion labels and identities with opaque IDs. Save predictions before scoring. Original CPU and frozen MuQ L8, top three, both endpoints within 400 ms. Use maximum dev36 absent top score per method for strict acceptance. Report accepted wrong locations and absent claims. These synthetic controls share generator assumptions with R1. They cannot certify performance on independent natural arrangements.

## Results

| Core vs foreground | CPU top 3 | MuQ top 3 | CPU accepted correct | MuQ accepted correct |
|---|---:|---:|---:|---:|
| Equal |12|12|12|0|
| -6 dB |12|12|0|0|
| -12 dB |2|12|0|0|

Each row reuses the same twelve families. MuQ ranked every true window first. CPU ranked one first and one second at -12 dB. Neither method accepted a wrong location or an absent query across the 36 paired trials per condition (present or absent). MuQ abstained everywhere at the frozen cutoff. Treat its ranking as an experimental second opinion only. This test measures level before WAV quantization and uses matching temporal envelopes. It does not measure listener audibility.

[ JazzSAMBA documentation](https://pnlong.github.io/jazzsamba-demo/about.html) describes a shared bar grid and copied annotations for asynchronous alternate takes. I could not verify independently marked corresponding passages and original part gains for unfamiliar arrangements. The real-performance test remains open.

From the pilot directory run r2_blind_cache.py blindr2 with the isolated frozen worker Python, then r2_blind.py blindr2 with the normal research Python and the original ev2.json. A repeated evaluation reads the saved predictions. Use a fresh directory to repeat inference. Only the rankers are blind. The orchestration script uses the answer key to construct absent pools and score predictions.
