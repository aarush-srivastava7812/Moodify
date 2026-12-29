# R2 confidence protocol

Before new scoring, freeze a second rule for each method. Accept only if the top minus second nonoverlapping proposal score exceeds the largest such difference on dev36 absent trials. Compare to the original absolute threshold on the same predictions. Treat ties and missing runners as abstentions. No updates on evaluation data. Replay blindr2 with both endpoints within 400 ms. Test work identity separately on three new O Canada recordings. Four isolated five-second queries per recording centered at 20, 40, 60, 80 percent. Search each other performance separately with USA band, France Navy, Syne Army, Sabre and Post as distractors. Search those five alone once per query. Top three budget, existing CPU and MuQ L8. Count wrong accepted works, correct accepted works, absent errors and abstentions. Single work, correlated trials. No inference about exact timing or part levels.

## Decision and results

Keep the MuQ margin as an optional review experiment. Its dev36 limit was 0.047326 versus an absolute cutoff of 0.539419. The strongest positive control scored only 0.524433. A margin measures competition inside a search and changes with the pool. Repeated valid passages can shrink it. It is not a probability.

| Pool and method | Top correct | Accepted correct | Accepted wrong | False on absent |
|---|---:|---:|---:|---:|
| Controls CPU absolute |25|12|0|0|
| Controls CPU margin |25|24|1|1|
| Controls MuQ absolute |36|0|0|0|
| Controls MuQ margin |36|35|0|0|
| New CPU absolute |9|9|15|12|
| New CPU margin |9|7|0|0|
| New MuQ absolute |15|0|0|0|
| New MuQ margin |15|8|0|0|
| Earlier CPU absolute |6|6|12|18|
| Earlier CPU margin |6|1|1|1|
| Earlier MuQ absolute |6|0|0|0|
| Earlier MuQ margin |6|2|0|0|

Controls 36 present and 36 absent. New performances 24 present and 12 absent. Earlier real2 post hoc replay 18 each. CPU absolute threshold transferred poorly. Keep automatic claims disabled. O Canada targets received 4 Navy, 3 Marine and 1 Jarvis accepted correct MuQ suggestions. Work labels come from independent catalog descriptions. These recordings lack independent passage and isolated part level annotations. R2 natural passage validation remains open.

## Sources and replay

- ca-n.ogg [Navy Band](https://commons.wikimedia.org/wiki/File:United_States_Navy_Band_-_O_Canada.ogg)
- ca-m.oga [Third Marine Aircraft Wing Band](https://commons.wikimedia.org/wiki/File%3A%22O_Canada%22%2C_performed_by_the_United_States_Third_Marine_Aircraft_Wing_Band.oga)
- ca-j.ogg [Harold Jarvis 1908](https://commons.wikimedia.org/wiki/File:O_Canada_%28Harold_Jarvis%29.ogg)

From the pilot directory run r2_confidence_cache.py confidence1 with the isolated worker then r2_confidence.py confidence1 with research Python. The latter replays saved ranks when present. Dependencies include ev2.json, real2.json and blindr2. The original files and frozen thresholds remain available. No default integration.
