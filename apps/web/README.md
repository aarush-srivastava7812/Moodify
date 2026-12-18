# Moodify

[Try the free web demo](https://aarush-srivastava7812.github.io/moodify-web/site/) · [Technical report](report/README.md) · [Benchmarks](report/2026-12-13.md) · [Feedback](https://github.com/aarush-srivastava7812/moodify-web/issues)

Find tracks in your own list by mood. Start with the sample and try **energetic, no rap** or **sukoon wale Hindi gaane**.

![Moodify desktop demo](report/desktop.png)

![Animated mix reveal in Chrome](report/reveal.gif)

Select a photo in the mix to jump to its song. [Photo credits](site/credits.md)

## What's available

- Paste titles or Title - Artist pairs, one per line. Upload TXT, CSV with title and artist columns, or a JSON array of titles or objects. Maximum 500 entries and 500 KB per file.
- Search 97,267 recordings with 537 Hindi labels or preview a separate 65-song editorial sample. Inspect unmatched entries. Duplicate matches count once.
- Try **calm, no title "Yellow"** or **calm, no artist "Coldplay"**. Put mood words first and restrictions last. The help dialog lists supported tags.
- Export the mix as CSV. The hosted mixer sends song titles and artists and the mood to Render. Selecting NVIDIA sends mood text to NVIDIA for interpretation. The local static build uses only the browser.

The public edition includes the browser client, a small reference matcher, an editorial fixture and a reproducible benchmark. The recommendation service code stays private. The optional NVIDIA mode combines inferred preferences with catalog restrictions. Recent results and limitations are in the [live benchmark](report/README.md). The private catalog estimates mood from stored audio features. It cannot analyze unknown songs.

## Run locally

Serve the site directory with any static HTTP server. For example, run the following from the repository root and visit http://localhost:8000.

    python -m http.server 8000 --bind 127.0.0.1 --directory site

Run correctness checks and timings with Node 22 or newer. No npm dependencies are required.

    node tests/bench.mjs
    node tests/complex.mjs

The [ten complex English and Hinglish prompts](tests/complex.json) track the current limits of the parsers. Both editions requested clarification on all ten in the [second experiment](report/2026-12-13-workspace.md). The check flags newly returned lists for review. Getting a list back alone does not establish that its exclusions, emotional arc or track order are correct.

## Report a problem

Include the mood, a short public example and the result you expected. Please leave personal playlists and credentials out of issues.
