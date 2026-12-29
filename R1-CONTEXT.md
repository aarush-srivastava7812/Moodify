# R1 · Context across arrangements

The separate CPU search uses a five-second mark with twenty seconds of surrounding material in total. Run from the pilot audio folder. Save the original public-domain files under these local names. The solo file uses its original Ogg container with a local .ogg extension.

- [usa-band.ogg](https://commons.wikimedia.org/wiki/File:The_Star-Spangled_Banner_%28USAF_Band%29.ogg)
- [usa-solo.ogg](https://commons.wikimedia.org/wiki/File:%22The_Star-Spangled_Banner%22_-_Solo_vocalist_-_U.S._Navy_Band.oga)
- [syne-army.ogg](https://commons.wikimedia.org/wiki/File:Auld_Lang_Syne_-_U.S._Army_Band.ogg)
- [syne-navy.ogg](https://commons.wikimedia.org/wiki/File:Auld_Lang_Syne_-_U.S._Navy_Band.ogg)
- [france-navy.ogg](https://commons.wikimedia.org/wiki/File:La_Marseillaise.ogg)

The [pool](R1-POOL.md) and [variable-duration](R1-VARIABLE.md) reports list older recordings used for development and the larger distractor pool.

```powershell
$restart = 'D:/Opencode_/Moodify Restart'
python -B "$restart/context_returns.py" usa-band.ogg usa-solo.ogg france-navy.ogg --at 25 --cache features
python -B "$restart/check_context.py" . --cache features --out independent-check.json
python -B "$restart/check_context.py" . --cache features --development --out development-check.json
python -B "$restart/check_context.py" . --cache features --distractors --out distractor-check.json
```

## Rule fixed before new-work evaluation

Pool adjacent profile frames at 0.4 seconds and remove the recording mean. Align a continuous query under one pitch rotation with steps of 1:1, 1:2 or 2:1. Compare each target with 39 deterministic shuffles of the same two-second query blocks. Standardize against its own shuffle scores, using a 0.01 spread floor. Require evidence above both 3 and the largest standardized shuffle score across all targets. Require marked-region similarity of at least 0.35. A lead under 0.5 over another target yields ambiguity. The evidence score has no calibrated probability interpretation.

## Results

On development material, neither method recommended any of six Amazing Grace strings-to-jazz comparisons. Context ranked the vocal recording first once, versus twice for the baseline. The damaged strings transfer remains exploratory.

The frozen check searched each of two new works in both directions at 10, 25 and 40 seconds. Each pool included the other work’s two performances and La Marseillaise. The positive condition added the alternate performance. Track identity comes from source metadata. Each pair contributes six dependent queries with overlapping contexts. No independent phrase judgments were available.

| Result | Five-second baseline at 0.75 | Context |
| --- | ---: | ---: |
| Correct work ranked first | 6/12 | 12/12 |
| Correct work sent to review | 5/12 | 11/12 |
| Incorrect work sent to review with alternate absent | 0/12 | 0/12 |

The band-to-solo query at 40 seconds missed the local similarity floor at 0.342. A separate stress check searched all five new recordings at the same three times against seven older works. Context withheld 14/15. The Army Band at 40 seconds pointed to Caruso. Retain this failure for diagnosis. Different works can still contain genuinely similar fragments.

Keep the mode optional. The wider context can overlook brief quotations, and a correct work title cannot validate a timestamp. Further evaluation needs independent phrase labels, additional work families and untouched rejection trials. No model training was performed.
