# Project description: Amharic POS tagger with an HMM and Viterbi

## In one paragraph

We are building a program that labels every word of an Amharic sentence with
its part of speech (noun, verb, adjective, …). It learns from WIC, a corpus of
about 200,000 Amharic news words that were tagged by hand. The model is a
first-order Hidden Markov Model (HMM): the tags are hidden states and the words
are what we observe. We estimate its three tables (π, A, B) by counting, and we
find the best tag sequence for a new sentence with the Viterbi algorithm, which
we wrote ourselves in log space. We measure the tagger on held-out WIC
articles, compare it with a simple baseline, run it on the untagged GPAC
corpus, and explain the errors it makes.

## How it works, step by step

| Step | What we do | Main file |
|---|---|---|
| 1. Preprocess WIC | Read the vertical-format file (one token per line). Rebuild sentences: WIC has no sentence tags, so a sentence ends at ።, ! or ?, or at a title or article boundary. Fix or drop malformed lines, keep the original 31 tags, and log every change with its count. Split **by article** 80 / 10 / 10 (seed 42). | `src/preprocess.py` |
| 2. Estimate the HMM | π = how sentences start; A = which tag follows which (only inside a sentence); B = which words each tag produces. Add-α smoothing so that nothing has probability 0. Rare words (seen ≤ k times) become `<UNK>` classes based on the word's form or its first and last letter. | `src/hmm.py` |
| 3. Choose settings | α ∈ {1, 0.1, 0.01, 0.001}, k ∈ {1, 2}, one `<UNK>` or `<UNK>` classes, spelling folding on or off. All 32 combinations are scored on the **validation** set only. Chosen: α = 0.001, k = 1, `<UNK>` classes, folding. | `src/tune.py` |
| 4. Viterbi | Initialisation, recursion with backpointers, termination and backtracking, each in its own function and all in log space. Includes a worked example checked by hand and a demonstration of underflow. | `src/viterbi.py`, `src/worked_example.py` |
| 5. Tagger tool | Loads the saved model (no retraining). Command line, interactive mode, or GUI. Unknown words are marked. | `src/tagger.py` |
| 6. Evaluate | On the WIC test set (used once): accuracy (overall, known and unknown words), per-tag P/R/F1, macro and weighted F1, confusion matrix, and a most-frequent-tag baseline. | `src/evaluate.py` |
| 7. GPAC | Tag 600 sentences sampled from GPAC (application). Manually tag 25 sentences and score the model on them (evaluation). | `src/gpac.py` |
| 8. Error analysis | Group the errors by cause and explain at least five examples. | `docs/error_analysis.md` |

Run everything with `python run_all.py` (about 20 seconds).

## Main results

| | Value |
|---|---|
| WIC | 1,065 articles, 8,087 sentences, 200,524 tokens, 31 tags |
| Test accuracy: HMM / baseline | **84.85%** / 81.60% |
| Macro F1: HMM / baseline | 0.603 / 0.566 (weighted F1 of the HMM: 0.848) |
| Known words / unknown words (HMM) | 90.0% / 62.1% (baseline on unseen words: 25.6%) |
| GPAC | 600 sentences, 9,968 tokens, 36.3% unknown to the model (WIC test: 18.5%) |

The HMM matches the baseline on known words. Its whole gain comes from unknown
words, where the transitions and the `<UNK>` classes supply context. Most
errors come from Amharic morphology: unknown word forms, and tags that differ
only by an attached prefix, such as N vs NP and VP vs VREL.

## Presentation website

`outputs/demo_site.html` is a single file that works offline in any browser.
It is built for the presentation:

- 13 slides, one for each part of the story. Move between them with ← / →. Press **N** to show presenter notes (talking points) under each slide.
- A **live tagger**. It runs the same model as Python in the browser, and has been checked to give identical results on every WIC test and GPAC token. Type any sentence, use the example buttons, or load a random WIC test sentence with its gold tags.
- A **step-by-step Viterbi trellis** for whatever sentence is in the tagger. Use Next / Play. Click any cell to see the max over the previous tags.
- Live charts for π, A, the α tuning, results against the baseline, per-tag F1, the confusion matrix, underflow, GPAC and the error causes.

Rebuild it with `python -m src.demo_site` (`run_all.py` also does this).
Check it against Python with `node tests/check_demo_site.js`.

## Status against the specification

| Requirement | Status |
|---|---|
| Task 1: preprocessing, tag inventory, article split, decision log | Done |
| Task 2: π table, A as CSV and heatmap, B top words and full B, smoothing, α and k on validation | Done |
| Task 3: from-scratch log-space Viterbi, worked example matching the code, underflow demonstration, 3 tagged sentences with an unknown word | Done |
| Task 4: tagger tool (CLI + GUI), 6 demo sentences not in WIC | Done |
| Task 5: test evaluation, baseline, confusion matrix, top 5 confusions | Done |
| Task 6.1–6.4: GPAC application (600 sentences), unknown-word share and examples | Done |
| Task 6.5: **manual GPAC evaluation (≥ 20 sentences)** | **To do:** annotate `data/gpac/gpac_manual_annotation_template.tsv` following `data/gpac/ANNOTATION_GUIDE.md`, save it as `gpac_manual_gold.tsv`, then rerun `python -m src.gpac`. State who annotated it, and do an agreement check if a second person annotates part of it. |
| Task 7: error analysis with 5+ examples and suggestions | Done. Once the manual GPAC sample exists, one GPAC error from it could replace the demo-sentence example. |
| Reproducibility: one command, fixed seed, saved model | Done |
| Deliverable 8: **technical report** (6 chapters, including a literature review) | **To do** |
| Deliverable 10: presentation with a live demo and the worked example | The website is ready. Slides are optional, because the site covers the whole story. |
| Check the worked example and demo sentences | **To do:** the expected tags are our own judgement. A group member who speaks Amharic should confirm them. |

For the report's honesty statement: the test evaluation was run more than once
during development, and two changes made afterwards were motivated by the GPAC
output, not by test scores (see the end of `README.md`).
