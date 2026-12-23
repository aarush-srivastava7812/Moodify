# B3 backend checkpoint

The versioned journey-1 API is ready for integration testing. This checkpoint freezes the interface and benchmarks. It does not certify automatic section names, accurate lyrics or regional recognition.

## Use in the next design

| Output | Recommended use | Failure state |
| --- | --- | --- |
| Playback, seek and recording duration | Use decoded seconds for every view | Show the original recording if separation is missing |
| Sections and repeats | Let listeners audition candidate timestamps | Do not assign verse or chorus labels |
| Emotion and instrument windows | Show estimates alongside the audio | Leave unavailable windows blank |
| Transcription | Opt-in, editable research preview only | Honor requires_review and insufficient_speech. Never publish automatic lyrics |
| Regional labels | Attribute publisher credits explicitly | Keep raga, tala and regional acoustic predictions unavailable |

The endpoint returns schema_version, reliability and unavailable. [API and setup](journey.md). The studio is unchanged at this checkpoint.

## Boundary detection

Using the [SALAMI excerpts](https://huggingface.co/datasets/taufiqsyed/salami_data_cleaned_full) and [human annotations](https://github.com/DDMAL/salami-data-public), the evaluation uses the first annotator's uppercase boundaries. It matches each prediction once, ignores the first and last four seconds, and groups excerpts by song ID. Processed audio offsets were taken from the dataset and have not been independently audited.

| Held-out set | Detector | F1 within 0.5 s | F1 within 3 s |
| --- | --- | ---: | ---: |
| 103 excerpts, 53 songs | Fixed 10 and 20 seconds | .036 | .320 |
| Same | Current novelty detector | .023 | .239 |
| 68 fresh excerpts, 39 songs | Fixed 10 and 20 seconds | .042 | .316 |
| Same | Multiscale candidate | .054 | .260 |

The first evaluation used 320 excerpts from 151 songs. The follow-up used 700 total, including the initial songs for development. The candidate failed to beat fixed spacing at three seconds and remains outside production inference. These scores concern candidate boundaries on 30-second excerpts. They do not measure section semantics or full-track hook accuracy.

## Singing transcription

Five [Jam-ALT](https://huggingface.co/datasets/jamendolyrics/jam-alt) songs per language, up to one minute from one second before the first labeled line. We casefold and tokenize Unicode words. All words of a reference line starting inside the interval count, including words crossing its end. Abstentions count as deletions. Model selection and reporting used this same sample. No timing accuracy claim is made.

| Model | English errors | Spanish | French | German | Total word error rate | Correct language |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Tiny | 408/456 | 365/410 | 367/520 | 351/459 | 80.8% | 13/20 |
| Small | 313/456 | 234/410 | 227/520 | 312/459 | 58.9% | 14/20 |

## Regional music

The [Carnatic sample](https://huggingface.co/datasets/DevPanda004/saraga) contained 100 distinct 15-second excerpts, with one artist per instrument. OpenMIC flagged flute on all 50 flute and all 50 veena examples. The output cannot distinguish these groups at the current threshold. No new classifier was fitted to the two performers.

The [Hindustani sample](https://huggingface.co/datasets/neerajaabhyankar/hindustani-raag-small) used one 20-second excerpt per source across six ragas. Five-fold stratified cross-validation gave 15/70 for the training majority, 22/70 for nearest pitch distribution and 28/70 for three-neighbor similarity. Source recordings are distinct, singers may overlap. No paired audio and tala annotations were verified for this test. Tala remains unscored.

## Reproduction

Install the api, training, models and lyrics extras, set PYTHONPATH=src and prepare the local weights described in the [model notes](b2-dna.md). Run from the root. The fetch scripts download research material under the original providers' terms. No benchmark recordings or lyric references are committed.

```sh
python benchmarks/fetch_b3.py
python benchmarks/boundaries.py
python benchmarks/score_boundaries.py
python benchmarks/boundaries.py --changes
python benchmarks/select_changes.py
python benchmarks/fetch_lyrics.py
python benchmarks/lyrics_eval.py tiny
python benchmarks/lyrics_eval.py small
python benchmarks/regional_eval.py
python benchmarks/fetch_ragas.py
python benchmarks/raga_eval.py
```

CI verifies the API, scoring primitives, mixer and synthetic demo. It does not download these corpora or enforce research accuracy thresholds.
