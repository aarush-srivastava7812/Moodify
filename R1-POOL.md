# R1 cross-recording development check

Use the [original three recordings](PUBLIC-DOMAIN-PILOT.md) with these additional public-domain transfers and performances.

- [Navy Band](https://commons.wikimedia.org/wiki/File:The_Stars_and_Stripes_Forever_-_U.S._Navy_Band.ogg) as navy.ogg
- [Marine Band](https://commons.wikimedia.org/wiki/File:USMC_stars_stripes_forever.ogg) as marine1999.ogg
- [Adam Cuerden’s filtered transfer](https://commons.wikimedia.org/wiki/File:Original_Dixieland_Jass_Band_-_Livery_Stable_Blues_%281917%29_with_hiss_reduction.ogg) as restored.ogg

Run from the recording folder with the Restart scripts on the indicated path. Choose a fresh report filename.

```powershell
$restart = 'D:/Opencode_/Moodify Restart'
python -B "$restart/search_pool.py" stars-and-stripes-forever-2017.ogg navy.ogg marine1999.ogg --at 90 --length 5
python -B "$restart/check_pool.py" stars-and-stripes-forever-2017.ogg navy.ogg marine1999.ogg livery-stable-blues-1917.ogg restored.ogg vesti-la-giubba-1907.ogg --cache features --out evaluation.json
```

Nine five-second windows per condition start every 20 seconds from 10 through 170 seconds. All methods get three proposals. Fixed compares pitch classes directly. Tonal tries twelve circular shifts. Attack correlates changes in three frequency bands. Combined averages tonal and attack similarity. The verifier uses a quarter-window margin, bounded time warping with free target endpoints and a second local pass for fragments. Its exploratory reward offset is 0.65 and stretch penalty is 0.05. These paths describe the proposed locations. Ranking uses the original rigid scores. Coordinates are half-open decoded sample frames at the respective rates.

| Top result | Fixed | Tonal | Attack | Combined |
| --- | ---: | ---: | ---: | ---: |
| Restored jazz within 0.4 seconds | 9 | 9 | 9 | 9 |
| Either alternate band for the march | 9 | 9 | 7 | 8 |
| Reverse search within 0.4 seconds, regardless of work | 6 | 6 | 4 | 8 |

The restoration is a same-source timing control. A separate amplitude-envelope correlation within one second of each expected mark found zero offset on the envelope grid. The band test measures work identity. No independent passage annotations were available. The nine windows per condition share recordings.

At 90 seconds the combined search selected Caruso at 36.6 seconds and mapped back to 90 seconds. Reciprocal agreement can mislead. When both band alternatives were excluded the highest fixed scores ranged from 0.635 to 0.797. Every query would clear 0.6 even in that pool. Treat these as different-work challenges with unknown musical overlap. Keep the fixed baseline and defer match declarations until independent labels are available.

The three conditions are development data. Testing more works with independent time labels, evaluating varying lengths across files and calibrating rejection on separate examples remain open.

The additional march-only length sweep produced these top-one work counts out of nine, in fixed, tonal, attack and combined order.

| Length | Fixed | Tonal | Attack | Combined |
| --- | ---: | ---: | ---: | ---: |
| 2 s | 9 | 9 | 8 | 8 |
| 4 s | 9 | 9 | 8 | 9 |
| 8 s | 9 | 9 | 9 | 9 |
| 16 s | 9 | 9 | 9 | 9 |

Use --length on check_pool.py to rerun all conditions at a selected length. These runs compare equal durations across files. Unequal-duration retrieval remains open.
