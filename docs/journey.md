# Song Journey

POST /v1/journey accepts raw WAV, Ogg, FLAC or MP3 audio supported by the decoder. GET /v1/journey/{code} reads an already prepared local track. Both run synchronously. The local service shares one inference slot with Song DNA and returns 429 when busy. Inputs are limited to 128 MiB, one to 600 seconds and 30 million frames.

```sh
curl --data-binary "@song.wav" -H "Content-Type: application/octet-stream" http://127.0.0.1:8011/v1/journey
```

See the [B3 checkpoint](b3-checkpoint.md) for measured accuracy and integration limits.

## Interpreting the timeline

- Sections partition the recording in seconds. The engine compares the average spectrum on either side of each second, adds the loudness change and selects peaks relative to the track's median and median absolute deviation.
- Hook candidates are pairs of similar six-second passages. The detector ignores sustained tones. The loudest passage uses mean one-second levels. No verse or chorus labels are assumed.
- With local models, three-second windows provide experimental valence, arousal and instrument activity. The instrument encoder reads just over two seconds per window. The last short or silent window can have no predictions. The window-level outputs have not been independently rated.
- Missing model families are listed under unavailable. The catalog audit found four sitar credits, two bansuri, two tambura, one sarod and no tabla credits. This is insufficient to evaluate recognition. Publisher metadata stays separate. Raga and tala have no labeled validation set here and are explicitly unavailable.

## Optional models and lyrics

Set MOODIFY_MODELS to your local weights directory before starting the server. See the [B2 protocols](b2-dna.md) for training the DNA and OpenMIC heads. The base structure analysis works without these models.

Install the lyrics extra with python -m pip install -e ".[lyrics]". Place config.json, model.bin, vocabulary.txt and tokenizer.json from [faster-whisper-tiny](https://huggingface.co/Systran/faster-whisper-tiny) in the whisper-tiny subdirectory of MOODIFY_MODELS. The service prefers [faster-whisper-small](https://huggingface.co/Systran/faster-whisper-small) in the adjacent whisper-small directory when installed. Append ?lyrics=true to either endpoint. Inference is local and disabled by default.

The multilingual recognizer estimates a language and word boundaries. Low-scoring words and likely silence are filtered. The output is a partial transcript. Singing and accompaniment can produce incorrect words. English, Hindi and Spanish keyword lists flag possible affection, loss and hope cues. A loss cue with valence at least 6 or a positive cue with valence at most 4 flags a possible contrast. This heuristic misses negation, irony and context. The service does not align external lyric sheets.

## Checks and limits

The synthetic A-B-A fixture produced transitions at 12 and 24 seconds. On seven full recordings the detector produced five to eleven sections each. The Karissa Hobbs recording yielded 45 windows and an English transcript with 60 retained words. These are smoke checks.
