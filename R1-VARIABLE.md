# R1 variable-duration search

Run from the local audio folder. The [initial pilot](PUBLIC-DOMAIN-PILOT.md) and [pool check](R1-POOL.md) list the earlier files. New recordings follow.

- piano.ogg — Xuan He, [Chopin Nocturne Op. 55 No. 2, Musopen CC0](https://commons.wikimedia.org/wiki/File:Chopin_-_Nocturne-op-55-no-2.ogg)
- vocal.ogg — [Amazing Grace, USAF jazz vocal](https://commons.wikimedia.org/wiki/File:Amazing_Grace_%28USAFB_jazz_vocal%29.ogg)
- strings.wav — [Amazing Grace, USAF Strolling Strings](https://commons.wikimedia.org/wiki/File:Amazing_Grace_%282004%29_-_Strolling_Strings_-_United_States_Air_Force_Band.mp3). FFmpeg reported a missing header on the MP3. This exploratory case uses its recoverable 125.02 seconds via `ffmpeg -i strings.mp3 -map 0:a:0 -c:a pcm_s16le strings.wav`. Exclude from timing conclusions.
- rag.ogg — [The Entertainer, IE](https://commons.wikimedia.org/wiki/File:The_Entertainer_-_Scott_Joplin.ogg)
- rossini.ogg — [William Tell Overture, Edison](https://commons.wikimedia.org/wiki/File:William_Tell_Overture_-_Edison.ogg)

```powershell
$restart = 'D:/Opencode_/Moodify Restart'
python -B "$restart/variable_returns.py" rag.ogg piano.ogg vocal.ogg --at 10 --length 5 --cutoff 0.75 --cache features
python -B "$restart/check_variable.py" . --cache features --out development.json
python -B "$restart/check_variable.py" . --cache features --fresh --out replication.json
python -B "$restart/check_variable.py" . --cache features --fresh --between --out intermediate.json
```

Search compares 0.5, 0.67, 0.8, 1, 1.25, 1.5 and 2 times the rounded query length, plus finer steps from 0.8 to 1.25 at 0.2-second resolution. At least 70% of frames need shared activity. Each candidate uses one pitch rotation. Equal weights combine pitch similarity and correlation of changes around each window’s mean profile. The top three nonoverlapping spans retain rigid scores and separate aligned frame estimates. The optional cutoff applies only to the top score. Without it results are unrated.

## Development evidence

In the initial coarse search a five-second cutoff just above the strongest of 27 different-work development queries was 0.662032. It still passed 1/9 piano, 4/9 vocal and 3/6 strings challenges against the original three works. The old 0.6 fixed baseline passed all 24. After examining these cases I chose 0.75 for the next two works. This stricter rule also withheld all six strings-to-vocal arrangement queries. The vocal recording ranked first twice. Passage correspondence remains unknown.

## Separate checks

At 0.75 the search withheld all 18 different-work queries from Joplin and Rossini against the original three works. The earlier fixed method at 0.6 passed all 18. These measure different-work suggestions, with possible incidental musical overlap. The two works share distractors and each contributes nine correlated windows.

FFmpeg changed the tempo of each complete recording. Five marked passages per recording and speed were compared against the changed version plus three distractors. Success requires the correct recording and interval intersection over union of at least 0.5 against the nominal tempo map. These are transformations of the same audio. They test timing and retrieval mechanics. The fixed baseline uses the same pool. Scores and cutoffs differ across methods.

At 0.8× and 1.25× the baseline located 10/20 first, variable search 19/20 first and 20/20 in three. At 50 seconds in slowed Joplin, 154.2 seconds outranked 62.6 seconds by about 0.002. The expected location was 62.5 seconds. After observing this error I flagged gaps up to 0.005 as ambiguous. The flag identified that single case on replay. Keep it exploratory.

## Final revision and limits

The first duration grid located 13/20 intermediate-speed queries at 0.9× and 1.1× versus 15/20 for the fixed method. I added finer steps near the original tempo after this failure. All figures below reuse development examples. The final revision needs new data before making any general accuracy claim.

| Speed factors | Fixed first | Variable first | Variable top three | Ambiguous |
| --- | ---: | ---: | ---: | ---: |
| 0.8 and 1.25 | 10/20 | 19/20 | 20/20 | 2 |
| 0.9 and 1.1 | 15/20 | 20/20 | 20/20 | 0 |

Two slowed Joplin queries triggered the ambiguity flag. It caught the miss and withheld one correct first result. With 0.75, all 18 different-work queries were withheld in both reruns. Count those 18 once. The fine grid withheld all six strings-to-vocal comparisons as well. Keep this setting optional for five-second queries. The score is a similarity measure, and the raw list stays visible even on abstention.

The development command derives a cutoff of 0.662032 from 27 older different-work queries. Its printed review counts exclude ambiguous results. The fresh command applies 0.75. Neither threshold has independent general-purpose validation. The new files began as evaluation material and became development material during the revisions.
