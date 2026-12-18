# Experiment 02 · Responsive workspace and complex requests

13 December 2026 · baseline b17651f · Node v22.19.0 and headless Chrome on Windows

## What changed

The main form keeps source selection and mood entry together. The catalog now searches names, artists and tags. The results include artist credits, CSV export and an edit action. The mobile layout prioritizes the form over decorative art. Local fonts and an original illustrated sleeve avoid runtime font and image services. The longer mood field supports 1,000 characters in both editions. The longest fixture needs 550.

[Previous desktop](https://github.com/aarush-srivastava7812/moodify-web/blob/b17651f/report/desktop.png) · [Current desktop](desktop.png) · [Mobile](mobile.png) · [Mix results](results.png)

## Findings

| Engine | Full requests | Returned a mix | Requested clarification |
|---|---:|---:|---:|
| Browser tag baseline | 10 | 0 | 10 |
| Local service using offline parser | 10 | 0 | 10 |

The public matcher stopped on unsupported words including “I”, “aaj” and “gym”. The offline endpoint returned 422 for each request. The service test checks for a text explanation to distinguish clarification from a request schema error. Neither run used hosted language models. The result measures unsupported input, not accuracy or ranking quality. A successful regression run means no known unsupported request silently returned a playlist.

Run node tests/complex.mjs from the public checkout. The private suite consumes the same [fixture](../tests/complex.json) from the sibling checkout. On changes, inspect any newly returned mix against all requested conditions before updating the expectation. Prioritize preserving explicit negation, artist and year constraints, then evaluate ordering and changes in energy over time.

## Checks

Chrome at 1280×900 and 375×900 exercised help, catalog search, Escape dismissal, presets, surprise, paste, title filtering, CSV download and upload, empty mixes and all ten full prompts. Both widths retained long inputs and hid stale results on errors. Reduced motion was enabled. The private Python suite passed six tests.

The [original benchmark](2026-12-13.md) repeated with the same protocol. Median and p95 were 0.320 and 0.648 ms for 65 entries and 1.225 and 2.359 ms for 500 entries. Both fixtures contain just 65 distinct recordings. The timings exclude rendering, transport and file downloads.
