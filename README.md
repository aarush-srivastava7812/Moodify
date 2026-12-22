# Moodify

**Can a model that recognizes instruments in ten seconds of audio explain a whole song?** On 800 clips from 502 held-out artists, Moodify recovered **79.7%** of annotated instruments in its first five guesses, up from **62.7%**. On 40 complete recordings by one composer, the previous model won. Moodify keeps both models available so listeners can compare what each one hears.

[Run locally](#run-locally) · [Experiments](#experiments) · [Song Journey API](docs/journey.md) · [Engineering notes](docs/b2-dna.md)

![Moodify listening studio with a full-length recording and solo controls for vocals, drums and bass](docs/listening-studio.png)

## Run locally

From the repository root with Python 3.11–3.13, create a virtual environment and activate it. Then run

```sh
python -m pip install -e ".[api]"
python examples/journey_demo.py
python -m uvicorn api.analysis:app --host 127.0.0.1 --port 8011
```

The demo synthesizes a phrase, inserts a contrasting bridge and repeats the phrase. It checks that the engine finds the two transitions at 12 and 24 seconds. It runs offline without model weights.

Open the [studio](http://127.0.0.1:8011/) with your own recording or try the [interactive API](http://127.0.0.1:8011/docs). The screenshot shows a prepared library and optional source separation. A fresh checkout starts without recordings. To populate the publisher catalog, run the following before starting the server.

```sh
python -c "from pathlib import Path; from moodify.library import refresh; refresh(Path('.cache/library'))"
```

## Experiments

| Question | Result | Evidence |
| --- | --- | --- |
| Does the instrument model generalize to new artists? | 436 of 547 annotated positives recovered in the top five across 15 shared classes. With all 20 classes, 515 of 700. | [Artist split and evaluation](benchmarks/train_openmic.py) |
| What happens on full recordings? | The clip model recovered 33 of 46 credits. The publisher-adjusted baseline recovered 37. | [Transfer check](benchmarks/full_song_transfer.py) |
| Can it identify vocal technique on new singers? | 73.0% accuracy on 441 isolated excerpts. Per-singer accuracy ranged from 50.6% to 89.7%. | [Singer-disjoint protocol](benchmarks/singer_train.py) |
| Can it follow emotional changes? | On 64 listener-rated excerpts, mean absolute error was 0.61 for valence and 0.55 for arousal on a 1–9 scale. One underlying model trained on DEAM. | [Calibration limits](docs/b2-dna.md) |

The artist-level bootstrap interval for the top-five gain was 12.4 to 21.6 percentage points. Performance varied by genre. Classical recall fell from 25/28 to 22/28. [Reproduce the comparison](benchmarks/check_openmic.py).

## How it works

1. [Audio analysis](src/moodify/) decodes recordings, measures rhythm and harmony, and optionally separates stems.
2. [Song DNA](src/moodify/dna.py) compares trained tag classifiers, instrument scores and emotion estimates. [Song Journey](src/moodify/journey.py) locates changes and recurring passages on the recording timeline.
3. [FastAPI](api/analysis.py) serves local jobs, seekable mixes, analysis and corrections. The [browser studio](apps/web/explorer/) handles listening and remixing. DNA and Journey are currently API features.

## Verification and data

```sh
python -m unittest discover -s tests
node apps/web/tests/mix.mjs
```

Model-dependent tests skip when the corresponding assets are absent. [Model sources and hashes](benchmarks/dna-models.json) · [Separation setup](docs/isolation.md) · [Research protocols](docs/b2-dna.md) · [Full recordings](docs/full-recordings.md)

The [code license](LICENSE) does not grant rights to the datasets, recordings or model weights. Those assets have separate terms and are excluded from the repository. The earlier [catalog service](services/catalog/) and [web project](apps/web/) remain available for reference.
