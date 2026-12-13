# Amharic POS Tagger: supervised HMM + Viterbi (NLP Assignment 2)

This is a first-order HMM part-of-speech tagger for Amharic. It is trained on
the WIC corpus by relative-frequency counting with add-α smoothing, decodes
with a Viterbi algorithm written from scratch in log space, and is applied to
GPAC. No HMM or tagging library is used. NumPy and pandas handle arrays and
tables, Matplotlib and Seaborn draw the plots, and scikit-learn is used only
for metrics.

## Setup

```bash
python -m pip install -r requirements.txt      # Python 3.10+; tkinter for the GUI (bundled with Windows Python)
```

## Reproduce everything (one command)

```bash
python run_all.py
```

This downloads the raw data if it is missing, preprocesses WIC, tunes
settings on validation, trains, evaluates on test, runs the worked example,
tags GPAC and collects error examples. It takes about 20 seconds. All seeds
are fixed (`SEED = 42` in `src/config.py`). Each step can also be run on its
own: `python -m src.preprocess`, `src.tune`, `src.evaluate`,
`src.worked_example`, `src.demo`, `src.gpac`, `src.error_analysis`.

## Results page, presentation site and video

- `outputs/demo_site.html` is the presentation website: 13 slides (← / →,
  **N** for presenter notes), a live tagger that runs the saved model in the
  browser, and a step-by-step Viterbi trellis. It works offline. Rebuild it with
  `python -m src.demo_site`. Check that it matches Python with
  `node tests/check_demo_site.js`. See also `PROJECT_DESCRIPTION.md`.
- `outputs/results_page.html` is a self-contained page with every result:
  scoreboard, data, tuning, an interactive Viterbi trellis, the underflow
  chart, per-tag F1, the confusion matrix, GPAC, errors and the demo. Open it
  in any browser. `run_all.py` rebuilds it, or run `python -m src.report_page`.
- `outputs/video/amharic_pos_tagger.mp4` is a 60-second walkthrough for the
  presentation, including an animated Viterbi decoding. Rebuild it with
  `python -m pip install imageio-ffmpeg` (this bundles ffmpeg), then
  `python -m src.make_video`. Without ffmpeg the script writes a GIF instead.
  Still frames are saved beside the video.

## Use the tagger (Task 4)

The tagger loads `models/` and does not retrain.

```bash
python -m src.tagger "ተማሪዎቹ ትምህርት ጀመሩ።"     # tag text given on the command line
python -m src.tagger --file my_sentences.txt   # tag a UTF-8 file
python -m src.tagger                           # interactive: type a sentence, empty line quits
python -m src.tagger --gui                     # window: type text, press Tag (Ctrl+Enter)
```

Output shows one word per line with its tag. Words that are not in the
vocabulary are marked `<- unknown, mapped to <UNK-...>`; in the GUI they are
highlighted.

## Results

| | Value |
|---|---|
| WIC tokens / sentences / articles | 200,524 / 8,087 / 1,065 (31 tags) |
| Split by article, seed 42 | train 852 articles (159,343 tokens), validation 106 (19,940), test 107 (21,241) |
| Settings chosen on validation | α = 0.001, k = 1, `<UNK>` classes, homophone folding (validation accuracy 0.8508) |
| **Test accuracy: HMM / baseline** | **0.8485 / 0.8160** |
| Test macro F1: HMM / baseline | 0.6031 / 0.5655 |
| Test weighted F1 (HMM) | 0.8479 |
| HMM accuracy on known / unknown words | 0.9001 / 0.6209 (18.5% of test tokens are `<UNK>`) |
| GPAC application | 600 sentences, 9,968 tokens, 36.3% `<UNK>` |
| Underflow demonstration | longest test sentence (65 tokens): raw product 2.3e-213; one whole test article decoded as one sequence (620 tokens): raw product 0.0 from token 98, log score −4907.67 |

## Where each deliverable is

| # | Deliverable | Files |
|---|---|---|
| 1 | Preprocessed corpus | `data/processed/{train,val,test}.tsv` (sent_id, doc_id, word, tag); `outputs/corpus_summary.csv`; `outputs/tag_inventory.csv`; `outputs/preprocessing_log.md` (every decision with its count); `docs/wic_format.md` (file inspection) |
| 2 | HMM parameters | `models/hmm_params.npz` (smoothed π, A, B and the raw counts), `models/hmm_meta.json` (tags, vocabulary, settings); readable copies `models/pi.csv`, `models/A_transition.csv`, `outputs/figures/A_heatmap.png`, `models/B_top_words.csv`, `models/B_emission_full.csv.gz`, `models/vocabulary.txt`; α / k results in `outputs/validation_grid.md` |
| 3 | Viterbi | `src/viterbi.py` (initialisation, recursion, backpointers, termination and backtracking are separate functions); `outputs/viterbi_worked_example.md` (every table, a pure-Python check that matches exactly, the underflow demonstration, three tagged test sentences including unknown words) |
| 4 | Tagger | `src/tagger.py`; demonstration on 6 sentences not in WIC in `outputs/tagger_demo.md` (sentences listed in `data/demo_sentences.txt`) |
| 5 | Evaluation | `outputs/test_results.md` (baseline comparison, per-tag P/R/F1, top confusions), `outputs/test_per_tag.csv`, `outputs/figures/test_confusion_matrix.png`, `outputs/test_confusion_*.csv`, `outputs/test_predictions.tsv` |
| 6 | GPAC | Application: `data/gpac/gpac_auto_tagged.tsv` (Sentence ID, Word, Predicted tag, UNK symbol) and `data/gpac/gpac_sentences.tsv`. Evaluation: `data/gpac/gpac_manual_annotation_template.tsv` and `data/gpac/ANNOTATION_GUIDE.md`. Report: `outputs/gpac_report.md` |
| 7 | Error analysis | `docs/error_analysis.md` (written analysis with improvement suggestions); `outputs/error_candidates.md` (generated examples) |
| 9 | Source code | `src/`, `run_all.py`, this README |

## Project layout

```
src/config.py          paths, seed, hyper-parameter grid
src/text_utils.py      shared tokeniser, character cleaning, homophone folding
src/preprocess.py      Task 1: WIC parsing, cleaning, sentence segmentation, article split
src/hmm.py             Task 2: counting, add-α smoothing, <UNK> handling, save/load
src/viterbi.py         Task 3: log-space Viterbi
src/tune.py            Task 2: validation grid (α, k, <UNK> model, normalisation); final training and exports
src/evaluate.py        Task 5: test evaluation and baseline (src/baseline.py), metrics (src/metrics.py)
src/worked_example.py  Task 3: worked example, hand-trace check, underflow, tagged sentences
src/tagger.py          Task 4: command line and GUI;  src/demo.py: demonstration
src/gpac.py            Task 6: GPAC sampling, tagging, manual evaluation, agreement
src/error_analysis.py  Task 7: categorised error examples
src/download.py        fetches WIC and five 2 MB slices of GPAC.txt (1 GB)
```

## Main design decisions (details in `docs/wic_format.md` and `outputs/preprocessing_log.md`)

- **Sentences.** WIC has no sentence tags, so a sentence ends at `።`, `!` or
  `?`, or at the end of a headline or article. No transition is counted
  across two sentences.
- **Tagset.** The original 31 WIC tags are kept. Only tags that are
  impossible for the word form are fixed: 16 pure punctuation tokens with a
  non-PUNC tag, and one number tagged PUNC.
- **Multi-word tokens.** WIC tokens that contain spaces (5,439) are kept as
  single units.
- **Unknown words.** Training words with frequency ≤ k become `<UNK>`. The
  `classes` option, chosen on validation, uses several `<UNK-...>` symbols
  instead: surface classes (punctuation, number, number with affix, Latin,
  multi-word) and Ethiopic first-letter / last-letter classes with at least 20
  training examples, backing off to plain `<UNK>`. B is smoothed with
  denominator C(t) + α(|V| + U), where U is the number of `<UNK>` symbols.
  With a single `<UNK>`, U = 1, which gives exactly the |V| + 1 of the
  specification.
- **Homophone folding.** ሐ/ኀ → ሀ, ሠ → ሰ, ዐ → አ and ፀ → ጸ, plus ሃ/ሓ/ኃ → ሀ and
  ኣ/ዓ → አ. Whether to use it was decided on validation.
- **GPAC tokenisation.** `፡፡` is normalised to `።`, and punctuation is split
  off as in WIC.

## Still to do by the group

1. **Manual GPAC annotation** (Task 6.5). Follow
   `data/gpac/ANNOTATION_GUIDE.md`, save `data/gpac/gpac_manual_gold.tsv`
   (and the second annotator's file for agreement), then rerun
   `python -m src.gpac`. This annotation must be done by the group, so it has
   not been filled in.
2. **Check the demo sentences and the worked example.** The expected tags of
   the worked-example sentence and the demo sentences are our own judgement;
   replace or adjust them if you wish.
3. **Technical report** (chapters as in section 7 of the specification) and
   the **presentation**. The literature review is not covered here.

## Development note (for the report's honesty statement)

All settings were selected on the validation set. During development the test
evaluation was run more than once. Two changes were made after that, both
motivated by the GPAC application output and not by test scores:
- unknown punctuation such as `?` and `(` was being tagged N, so surface
  `<UNK>` classes were allowed with a single training example;
- ዓ was folded to ኣ instead of WIC's አ.

The validation grid was rerun after both changes.
