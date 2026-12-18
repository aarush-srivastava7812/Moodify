# Moodify technical report

## Experiment 12 · Learned audio scores and Hindi catalog expansion

The 17 manually selected profiles were removed. The live service now uses precomputed classifier scores for eligible candidates with a unique normalized Music4All title and artist match. It keeps existing numeric profiles and other catalog annotations. A metadata match can conflate releases. Model scores affect ordering only.

The catalog grew from 97,268 to 100,771 recordings. Gautham Vijayaraj’s multilingual track features supplied 5,740 Hindi-labeled IDs before filtering and deduplication. The resulting index has 4,274 Hindi labels versus 543 previously, plus 2,257 separate metadata IDs. These are audio descriptors, not waveforms. A language tag may describe a film album containing instrumentals. None of the 11,081 model matches has a Hindi label.

### Live replay

5/10 first pass, 6/10 repeat and 6/10 local rules returned songs. The strict exclusions request hit HTTP 502 after 12.143 seconds and returned 20 songs on repeat. Four requests that previously depended on editorial judgments now require clarification. Screamo does not measure screaming, and mood predictions cannot certify the absence of aggression, depression, gym stereotypes or repetitive sections. The phonk test split has only one positive. Unsupported requests stop before NVIDIA. This is a loss of coverage relative to Experiment 11.

Median click to ready was 2389.5 ms across outcomes, 3278 ms for nonempty first requests, 214.5 ms on repeat and 294.5 ms with rules. Five API requests per control gave 164 ms for 500 known entries and 197 ms for Hindi. These single browser passes include network variation and may overlap. [Raw measurements](../site/replay.json).

| Prompt | Rules ms | NVIDIA selected ms | Repeat ms | First count | Top picks or reason |
|---|---:|---:|---:|---:|---|
| Adrenaline and driving | 665 | 702 | 696 | 0 | Screamo scores cannot verify screaming or repeated EDM sections. |
| Emotional contradiction | 381 | 2837 | 185 | 13 | Phir Se Ud Chala, Dilliwaali Girlfriend, Levitating |
| Hinglish | 316 | 7592 | 273 | 4 | Phir Se Ud Chala, Chak De India, Zinda |
| Multiple strict exclusions | 870 | 12143 | 3515 | 0 | NVIDIA did not return a usable interpretation. |
| Cinematic excitement | 176 | 205 | 122 | 0 | Mood scores cannot verify absence of depressing content or aggression. |
| Conflicting musical preferences | 273 | 7154 | 244 | 20 | Suspirium, You're in My Head, Better Days |
| Complex Hinglish with context | 152 | 245 | 136 | 0 | Typical gym music has no reliable label. Specify an artist or genre instead. |
| Nostalgia without sadness | 145 | 1942 | 131 | 9 | Fireflies, Dilliwaali Girlfriend, The Nights |
| Playlist progression | 1973 | 3278 | 1881 | 20 | Gymnopédie No. 1, Hourglass, To Let Go |
| Ultimate stress test | 153 | 435 | 135 | 0 | Mood scores cannot verify absence of depressing content or aggression. |

### Audio classification

We compared logistic models on 50 MusicNN features with models adding 100 i-vector dimensions from [Music4All-Onion](https://zenodo.org/records/15394646). Artist-name hashes separated validation and test groups. We chose inputs per tag using validation average precision (AP) and refit on the 87,942 development tracks. The 20,420 test tracks are the same as Experiment 11. Repeated use makes this a development benchmark. Missing tags count as negative.

| Tag | Held-out positives | Previous AP | Selected AP | Inputs |
|---|---:|---:|---:|---:|
| chill | 88 | 0.013126 | 0.020419 | 150 |
| electronic | 2042 | 0.414192 | 0.440386 | 150 |
| happy | 31 | 0.004982 | 0.005297 | 150 |
| instrumental | 452 | 0.220937 | 0.220686 | 150 |
| phonk | 1 | 0.000377 | 0.000412 | 150 |
| rap | 768 | 0.556161 | 0.599071 | 150 |
| rock | 4726 | 0.483143 | 0.523113 | 150 |
| sad | 85 | 0.022916 | 0.022916 | 50 |
| screamo | 92 | 0.027859 | 0.025805 | 150 |
| soundtrack | 348 | 0.161059 | 0.165612 | 150 |

Happy and chill improved from low baselines. Sad was unchanged. Instrumental and screamo slipped. No song-level negative guarantee follows from these measurements.

### Does the model change the mix?

We ran eight local queries with learned scores enabled and disabled. We count changed positions among the top 20. This measures influence, not listener preference. Discovery suppresses sleep-tagged recordings and deduplicates shared artist credits. User-supplied lists retain sleep tracks.

| Query | Picks | Linked | Changed positions | First song |
|---|---:|---:|---:|---|
| calm | 20 | 0 | 0 | Clair de Lune, L. 32 |
| happy | 20 | 8 | 13 | Super Freaky Girl |
| sad | 20 | 4 | 15 | Clair de Lune, L. 32 |
| dreamy | 20 | 1 | 6 | Itsy bitsy spider |
| cinematic | 20 | 7 | 17 | Experience |
| rock | 20 | 20 | 19 | Sex, Drugs, Etc. |
| electronic | 20 | 17 | 20 | Glue |
| instrumental | 20 | 13 | 18 | Cornfield Chase |

18 private tests passed locally. Listener Precision@10 and NDCG@10 remain unknown.

## Experiment 11 · Editorial restrictions and audio embeddings

The first live NVIDIA pass returned songs for 9/10 requests. Playlist progression failed with HTTP 502 after 12.143 seconds and succeeded on repeat. Both the full repeat and rules-only passes returned 10/10. These counts measure nonempty responses. The ten development prompts have informed the rules, so they cannot measure generalization.

Median click to ready was 2,709.5 ms overall, 2,123 ms for first-pass mixes, 185.5 ms on repeat and 178.5 ms with rules. First-pass latency increased from 1,793.5 ms in Experiment 10. Concurrent downloads and other benchmarks may affect these single runs. Five rules-only API requests per control gave 119 ms median for 500 known entries and 206 ms for Hindi search. Both returned 20 songs.

| Prompt | Rules ms | NVIDIA ms | Repeat ms | First count | Picks or error |
|---|---:|---:|---:|---:|---|
| Adrenaline and driving | 515 | 2014 | 529 | 1 | Counting Stars |
| Emotional contradiction | 562 | 4414 | 230 | 13 | Phir Se Ud Chala, Dilliwaali Girlfriend, Levitating |
| Hinglish | 160 | 6516 | 142 | 4 | Phir Se Ud Chala, Chak De India, Zinda |
| Multiple strict exclusions | 708 | 7601 | 689 | 20 | I Ain't Worried, Everybody Talks, SOUVENIR |
| Cinematic excitement | 146 | 1723 | 127 | 2 | Cornfield Chase, Experience |
| Conflicting musical preferences | 193 | 3296 | 226 | 20 | Suspirium, You're in My Head, Better Days |
| Complex Hinglish with context | 143 | 1875 | 145 | 4 | Phir Se Ud Chala, bad guy, Param Sundari |
| Nostalgia without sadness | 164 | 1522 | 129 | 9 | Fireflies, The Nights, Senorita |
| Playlist progression | 1035 | 12143 | 7175 | 0 | 502. Repeat returned Herinneringen, Tiniebla, Blanket of White |
| Ultimate stress test | 146 | 2123 | 141 | 3 | Luminous, Zinda, Natural Light |

### Limits of the four recovered requests

The engine restricts candidates by exact recording ID using 17 hand-assigned editorial profiles. These are judgments based on known songs, without independent audio verification. Unlisted IDs fail these checks. The local parser handles restrictions and sends selected mood words to NVIDIA for these requests. Driving omits all EDM and requires melodic vocal selections. The cinematic request uses gentle, hopeful scores. Gym uses an editorial definition of conventional workout anthems, a loudness cap and a broader rap ban. The study sequence uses two instrumentals around one motivational film track with release, credit and title checks. The middle candidate pool is extremely narrow. These definitions may differ from a listener's. Neither successful retrieval nor 16 passing tests establish perfect exclusion accuracy.

### Private research indexes

[Music4All-Onion](https://zenodo.org/records/15394646) linked to [enriched Music4All](https://huggingface.co/datasets/seungheondoh/enrich-music4all) by source ID. We indexed 108,362 normalized MusicNN tag profiles and 108,363 audio i-vectors. The source file named id_ivec256 contains 100 numeric dimensions per row. We verified cosine search on both indexes. The metadata tags Laila Main Laila by Pawni Pandey as Hindi. No general language coverage claim follows from this example. These are offline indexes separate from the 97,268 live recordings.

The following logistic classifiers predict supplied tags from 50 MusicNN outputs. Training used 87,942 profiles and testing used 20,420, split deterministically by normalized artist name. Name variants and collaborations can overlap. Missing tags count as negative. AP is average precision.

| Tag | Test positives | Prevalence | AP |
|---|---:|---:|---:|
| rap | 768 | 0.03761 | 0.55616 |
| instrumental | 452 | 0.02214 | 0.22094 |
| electronic | 2042 | 0.1 | 0.41419 |
| soundtrack | 348 | 0.01704 | 0.16106 |
| rock | 4726 | 0.23144 | 0.48314 |
| happy | 31 | 0.00152 | 0.00498 |
| sad | 85 | 0.00416 | 0.02292 |
| chill | 88 | 0.00431 | 0.01313 |

[MusicCaps](https://huggingface.co/datasets/google/MusicCaps) matched 2,858 [CLAP vectors](https://huggingface.co/datasets/seungheondoh/eval-music-language-embeddings). Twenty annotations mention Hindi, including contextual references. [Jamendo CLAP](https://huggingface.co/datasets/atom-in-the-universe/Jamendo_CLAP_embeddings) yielded 4,586 unique IDs. Of these, 1,634 matched MTG artist annotations. On 383 held-out recordings, tag-only versus audio AP was 0.022 vs 0.042 for happy, 0.062 vs 0.190 for relaxing and 0.222 vs 0.057 for energetic. Only 5, 10 and 6 positives respectively make these estimates uncertain. None of these models drives live exclusions.

[Replay and evaluation data](../site/replay.json)

## Experiment 10 · P0 on Render Free

The live website returned six mixes and four clarification requests. All six successful responses identified NVIDIA as the parser. The other prompts stopped at unsupported constraints. No listener has scored the recommendations. The 60% response rate measures availability of results.

Median click to ready was 1793.5 ms across all ten, 2083 ms among nonempty first requests, 206.5 ms on the second pass and 238.5 ms with local rules. Experiment 09 recorded 1,944.5 ms overall and 3,347.5 ms for nonempty requests. These are single passes on a shared warm service with overlapping rules and API checks. Network conditions and caches vary. No cold-start or sustained throughput claim.

| Prompt | Rules ms | NVIDIA selected ms | Repeat ms | Tracks | First three or reason |
| --- | ---: | ---: | ---: | --- | --- |
| Adrenaline and driving | 768 | 385 | 730 | Clarify | The index has no verified screaming, repetition or aggression labels. |
| Emotional contradiction | 256 | 1944 | 187 | 13 | Phir Se Ud Chala, Dilliwaali Girlfriend, Levitating |
| Hinglish | 221 | 1868 | 226 | 4 | Phir Se Ud Chala, Chak De India, Zinda |
| Multiple strict exclusions | 822 | 3337 | 1037 | 20 | Everybody Talks, Beggin', Out of My League |
| Cinematic excitement | 133 | 159 | 128 | Clarify | The index has no verified screaming, repetition or aggression labels. |
| Conflicting musical preferences | 193 | 2222 | 307 | 20 | You're in My Head, Suspirium, Better Days |
| Complex Hinglish with context | 418 | 145 | 129 | Clarify | A gym stereotype is not a verifiable exclusion. Name a genre or artist to omit. |
| Nostalgia without sadness | 144 | 1719 | 156 | 9 | Fireflies, The Nights, Senorita |
| Playlist progression | 1693 | 3628 | 1185 | 20 | Herinneringen, Tiniebla, Blanket of White |
| Ultimate stress test | 138 | 150 | 134 | Clarify | Aggressive rap is not reliably distinguished from other rap. Try excluding all rap. |

The separate API replay identified all 500 distinct, preselected catalog entries and returned 20 songs in a median 190 ms. Hindi search returned 20 in 200 ms. Both used five requests without NVIDIA. This tests known titles and artists and says little about arbitrary playlists. See [raw timing rows](../site/replay.json) and [prompt fixture](../tests/complex.json).

### What changed in production

97,268 recordings have numeric features. 543 have Hindi labels, up from 537. The importer also checks normalized titles, main artist and a 1.5-second duration tolerance, which can misidentify versions. An additional 2,402 Hindi source IDs are searchable via the metadata API only and may include alternate releases. They do not increase the ranking pool.

Genres come from metadata. Vocal hints use instrumentalness and speechiness thresholds. Thirteen mood scores use descriptors. For staged requests, the ranker now compares seven numeric features with the last accepted song inside a 32-candidate window after SQL filtering. This favors smoother transitions. Whether listeners prefer them is unmeasured.

### Offline evaluation

[MTG-Jamendo](https://github.com/MTG/mtg-jamendo-dataset) artist tags supply reference labels for 55,609 tracks. A deterministic artist split keeps 43,227 tracks for fitting and 12,382 for evaluation. Logistic models use genre and instrument tags only. Average precision (AP) summarizes retrieval of each annotated mood across thresholds. Missing tags are counted as negative and may be incomplete.

| Mood | Tagged test tracks | Prevalence | AP |
| --- | ---: | ---: | ---: |
| happy | 162 | 0.01308 | 0.03645 |
| sad | 178 | 0.01438 | 0.09353 |
| relaxing | 359 | 0.02899 | 0.11368 |
| party | 57 | 0.0046 | 0.05338 |

All four models beat prevalence. Absolute AP is weak, so these models remain offline. Three [librosa audio examples](https://librosa.org/doc/latest/generated/librosa.util.example.html) exercised 200-dimensional [MusicNN](https://essentia.upf.edu/models.html) embeddings, cosine retrieval, voice and mood heads, loudness and tempo. Three examples validate execution only. Catalog-wide neural coverage, detailed vocal classes, listener Precision@10 and NDCG@10 remain unmeasured.

The private test suite passed 15 tests locally. It recomputes AP from grouped held-out labels, checks model and dataset hashes, and tests constraints. Private GitHub Actions runs on pull requests or manual dispatch. Research dependencies stay off the free web instance.

## Experiment 09 · Private catalog on Render Free

6 of ten returned tracks. Median click-to-result across all outcomes was 1944.5 ms with NVIDIA selected, 173.5 ms on repeat and 224.5 ms with rules alone. The median for the 6 nonempty first requests was 3347.5 ms. The first catalog implementation took 6439 ms across all prompts. The old 65-track sample returned five mixes. Catalog size, filtering and ranking all changed, so these are descriptive comparisons.

| Prompt | Rules ms | NVIDIA selected ms | Repeat ms | Tracks | First three or reason |
| --- | ---: | ---: | ---: | --- | --- |
| Adrenaline and driving | 727 | 771 | 558 | Clarify | The index has no verified screaming, repetition or aggression labels. |
| Emotional contradiction | 174 | 5025 | 167 | 13 | Phir Se Ud Chala, Dilliwaali Girlfriend, Levitating |
| Hinglish | 275 | 2366 | 233 | 4 | Phir Se Ud Chala, Chak De India, Zinda |
| Multiple strict exclusions | 981 | 3156 | 971 | 20 | Everybody Talks, Beggin', Out of My League |
| Cinematic excitement | 127 | 147 | 159 | Clarify | The index has no verified screaming, repetition or aggression labels. |
| Conflicting musical preferences | 281 | 4454 | 180 | 20 | You're in My Head, Suspirium, Better Days |
| Complex Hinglish with context | 135 | 133 | 125 | Clarify | A gym stereotype is not a verifiable exclusion. Name a genre or artist to omit. |
| Nostalgia without sadness | 142 | 1523 | 130 | 9 | Fireflies, The Nights, Senorita |
| Playlist progression | 1098 | 3539 | 1179 | 20 | Herinneringen, Gymnopédie No. 1, Blanket of White |
| Ultimate stress test | 161 | 127 | 136 | Clarify | Aggressive rap is not reliably distinguished from other rap. Try excluding all rap. |

Chrome ran the ten original prompts sequentially in Catalog mode on the live website. Each column is one pass with the service awake. Unsupported filters can trigger clarification before a model call. Repeats can reuse cached parses. Timing ends when the submit button is enabled. The sample is too small for general latency claims. Counts do not measure relevance. [Raw runs](../site/replay.json) include the initial catalog revision.

The private SQLite index is 23.9 MB with 97,267 distinct track IDs. Duplicate releases may remain. Of these, 537 have Hindi language metadata and 33,670 have album dates. Sources include the track datasets by Maharshi Pandya and Rodolfo Figueroa and a local popular_tracks metadata file joined by ID. The original publisher of the metadata file was not confirmed.

Thirteen heuristic mood scores combine energy, valence, tempo, acousticness, speechiness, instrumentalness and danceability. Exact editorial matches can raise corresponding scores. Genre labels come from source metadata where available. Instrumental filtering uses a 0.85 threshold. The breakup filter uses a small reviewed subset. Unknown release dates cannot satisfy a hard range. No new waveform model was trained.

Five direct API requests per control used no NVIDIA inference. All 500 distinct playlist entries resolved with no outside recommendations. Median 121 ms for 20 picks. Hindi-only search returned 20 Hindi-labeled tracks at a median of 196 ms.

## Experiment 08 · Production mixer with NVIDIA

Median response time across all ten prompts went from 10.63 s to 3.05 s. The repeat median was 0.20 s. 5 requests returned songs. These are response times across a mix of outcomes. They do not measure musical relevance.

Chrome submitted the ten original English and Hinglish prompts sequentially through GitHub Pages with NVIDIA checked. The baseline used the default model configuration after restoring NVIDIA access. The first optimized pass followed a fresh deployment. One additional diagnostic call checked the empty focus result before the repeat. The ten statuses, counts and displayed titles matched on replay. Each column is one pass on the 65-song sample. Timings run from click to the re-enabled submit button, including network and rendering setup. The server was already awake. Repeats can reuse in-memory interpretations. Provider errors are not cached.

| Request | Before ms | After ms | Repeat ms | Songs or outcome | First three or explanation |
| --- | ---: | ---: | ---: | --- | --- |
| Adrenaline and driving | 17436 | 3209 | 994 | Clarify | This collection cannot verify every vocal, lyrical or intensity restriction. Keep your filters or edit the request. |
| Emotional contradiction | 6452 | 3269 | 245 | 17 | Fireflies, Phir Se Ud Chala, Senorita |
| Hinglish | 8080 | 5227 | 205 | 4 | Phir Se Ud Chala, Chak De India, Zinda |
| Multiple strict exclusions | 10424 | 8825 | 142 | 3 | Zinda, Levitating, Unstoppable |
| Cinematic excitement | 10827 | 2506 | 186 | Clarify | This collection cannot verify every vocal, lyrical or intensity restriction. Keep your filters or edit the request. |
| Conflicting musical preferences | 4989 | 1831 | 197 | 0 | No eligible tracks |
| Complex Hinglish with context | 25410 | 2652 | 195 | Clarify | Please specify each exclusion separately so it can be verified. |
| Nostalgia without sadness | 6089 | 1807 | 204 | 12 | Fireflies, The Nights, Phir Se Ud Chala |
| Playlist progression | 11697 | 3808 | 187 | 11 | Sunflower, Ocean Eyes, Clair de Lune |
| Ultimate stress test | 25601 | 2898 | 182 | Clarify | Use a date range such as between 2010 and 2020. |

The service uses 49 matched loudness and tempo records, 26 selected album dates and a conservative editorial list for breakup exclusions. Dates describe matched albums and can differ from original single dates. A quiet request uses a −7 dB cutoff. Avoiding slow tracks uses 100 BPM as a lower bound. Sequences approximate changes in energy through tags. These are heuristics, not listener judgments.

Run node tests/production.cjs results.json with playwright-core and Chrome installed. Each invocation submits ten public prompts and may use NVIDIA quota. [Raw timings](../site/replay.json)

## Experiment 07 · Live NVIDIA inference

Local FastAPI TestClient, two concurrent workers, 65 editorial songs, one timed call per original prompt. The private service requested JSON from thinkingmachines/inkling-2-mini via NVIDIA. No cached responses. Eight requests needed clarification, including two with missing date evidence. Two provider responses failed or timed out. None produced a playlist. Unresolved restrictions and sequence requests trigger a conservative rejection in the API even when the model returns valid JSON. These measurements exclude the browser and Render network path.

| Prompt | HTTP | Seconds |
| --- | ---: | ---: |
| Adrenaline and driving | 422 | 24.104 |
| Emotional contradiction | 422 | 7.064 |
| Hinglish | 422 | 8.308 |
| Multiple strict exclusions | 422 | 11.872 |
| Cinematic excitement | 422 | 10.751 |
| Conflicting musical preferences | 422 | 6.159 |
| Complex Hinglish with context | 502 | 16.593 |
| Nostalgia without sadness | 422 | 6.229 |
| Playlist progression | 422 | 16.342 |
| Ultimate stress test | 502 | 25.579 |

## Experiment 06 · Private ranker over local HTTP

Run node tests/api.mjs with the companion server on port 8765. The harness uses the same 65 editorial titles for every request, discards one warm-up round and records five client round trips including JSON decoding. [Raw samples](../site/replay.json) include the first three recommendations for each successful query. These timings exclude rendering and external providers. No NVIDIA calls were made.

All ten [original prompts](../tests/complex.json) required clarification. No complex prompt produced a playlist. Five simpler controls returned matches. Neither response status nor latency measures musical relevance.

| Request | Outcome | Tracks | Median ms |
| --- | --- | ---: | ---: |
| Adrenaline and driving | Clarify | 0 | 3.15 |
| Emotional contradiction | Clarify | 0 | 2.94 |
| Hinglish | Clarify | 0 | 3.18 |
| Multiple strict exclusions | Clarify | 0 | 2.39 |
| Cinematic excitement | Clarify | 0 | 2.8 |
| Conflicting musical preferences | Clarify | 0 | 2.79 |
| Complex Hinglish with context | Clarify | 0 | 3.09 |
| Nostalgia without sadness | Clarify | 0 | 3.16 |
| Playlist progression | Clarify | 0 | 2.96 |
| Ultimate stress test | Clarify | 0 | 3 |
| Energetic and uplifting | Ranked | 30 | 4.13 |
| Calm, no rap | Ranked | 19 | 4.62 |
| Sukoon wale Hindi gaane | Ranked | 12 | 3.42 |
| Happy, no artist "Coldplay" | Ranked | 12 | 4.19 |
| Calm, no title "Yellow" | Ranked | 19 | 3.66 |

## Experiment 05 · Mixer and public demo dashboard

The mixer combines photo presets, source selection and an editable request. Motion follows the system preference and stops offscreen. This revision removes the pause control and roadmap from Experiment 04.

Overview counts catalog tags directly. Architecture runs three sample requests through the browser matcher. Benchmarks displays Experiment 02 timings, four targeted filter checks and ten complex requests. All ten still needed clarification on replay. These results describe the public demo only.

In site/app.js, update the snapshot precision and ndcg fields after collecting listener judgments. Publish the labeled sample size, relevance threshold, graded gains and handling of short results with the scores. Null means unmeasured.

### Visual review

The first pass had cramped mobile headers and a text-only architecture panel. The second exposed a clipped track title in the interactive trace. The third fixed that title and added segmented test counts. Chrome checks covered widths of 320, 375, 768 and 1280 pixels with no horizontal page overflow. Motion and interaction tests ran at 375 and 1280 pixels.

Subjective design scores out of ten for hierarchy, readability and consistency across the page were 9.3 for the hero, 9.1 for the mixer, 9.2 for overview, 9.0 for architecture, 9.0 for benchmarks and 9.1 overall. These are self-review scores. Listener evaluation is pending.

## Experiment 04 · Homepage orbit and performance panel

The homepage streams 16 photographs around a record on wide screens and nine on narrow phones. The loop stops when the scene leaves the viewport, the tab is hidden or the visitor pauses it. Reduced motion starts the page paused. The performance panel uses the measurements and duplicate handling caveat from Experiment 02. Roadmap entries describe future work.

The motion test now verifies changes in tile position, pause and resume at 1280 and 375 pixels. A fixed 350 ms initial check failed on one run. The retained test waits for an actual transform change with a timeout. This checks movement without claiming a guaranteed frame rate.

[Experiment 01 · Browser baseline and title lookup](2026-12-13.md)

[Experiment 02 · Responsive workspace and complex requests](2026-12-13-workspace.md)

## Experiment 03 · Mix reveal

![Frame sequence captured from the working browser demo](reveal.gif)

Up to eight matching songs enter along curved paths. The longest animation lasts 1,226 ms including stagger. Links are immediately available. Selecting a photo jumps to the corresponding track. The 65 illustrative [photographs](../site/credits.md) total about 2.1 MB. They have no effect on ranking.

Chrome checks at 1280 and 375 pixels covered catalog scrolling, multiple and single matches, selecting the sixth card, and reduced motion. The first run left a previous animation active after a quick change of mood. Reset now cancels running animations. To repeat the checks, install playwright-core in a development checkout with Chrome available and run node tests/motion.cjs. Pass the hosted site URL as the first argument to test production. The GIF samples browser animations every 50 ms and pauses on the last frame.

## System boundary

The static edition reads files with the browser File API. It normalizes case, punctuation and Unicode, builds a title index, checks optional artist credits and drops ambiguous matches. Ranking operates on the intersection of the imported list and the sample catalog. The browser keeps no saved account or upload history.

The service edition uses the same interface. It sends recognized titles and the prompt to a same-origin ranking endpoint. Server-side parsing and scoring remain private. The service is tested locally and is not required by the hosted demo.

## Reference method

The public baseline counts matching positive tags. It keeps tied recordings in input order. Explicit restrictions run before scoring. Excluding a tag needs an editorial absence annotation. Missing evidence can therefore produce an empty mix. Quoted artist and title exclusions operate on the matched recording. Mood descriptions use a small vocabulary and are not general language understanding.

## Evidence and limits

The fixture contains 35 Hindi film songs from project editorial annotations and 30 manually tagged additions. The tags reflect editorial judgement. It contains no audio or album artwork. Album art in the interface is original SVG. The fixture does not establish generalization, exclusion accuracy on new audio, or listener satisfaction.

## Maintenance

Append a dated experiment for every material ranking, data or latency change. Record the revision, environment, fixture provenance, baseline, change, repetitions, median, p95, failures and limitations. Retain unfavorable comparisons. Keep imports, private weights and tokens out of reports. Run the correctness suite before publishing. Next evaluation should use distinct recordings and independent listener judgments before reporting relevance metrics.
