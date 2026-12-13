# Team plan: deliverables, who owns what, and how to push to GitHub

Team:
 **Blen**, **Hayat**, **Eleni**, **Sinisini**, **Feven**

## 1. Final deliverables: where we are

| # | Deliverable | Status | Where |
|---|---|---|---|
| 1 | Preprocessed corpus | Done | `data/processed/{train,val,test}.tsv` |
| 2 | HMM parameters | Done | `models/` (π, A, B smoothed + vocabulary) |
| 3 | Viterbi implementation + worked example | Done | `src/viterbi.py`, `outputs/viterbi_worked_example.md` |
| 4 | POS tagger (CLI + GUI) | Done | `python -m src.tagger --gui` |
| 5 | Evaluation results | Done | `outputs/test_results.md`, confusion matrix, baseline |
| 6 | GPAC output | **Half done.** Auto-tagged output is done; the **manual sample is not annotated yet** | `data/gpac/` |
| 7 | Error analysis | Done (one GPAC example can be added after the annotation) | `docs/error_analysis.md` |
| 8 | Technical report | **Not started** | to write, see section 4 |
| 9 | Source code + README | Done | `src/`, `README.md` |
| 10 | Presentation | **Website ready, rehearsal needed** | `outputs/demo_site.html` |

About **80%** is done. Three things are left: the manual GPAC annotation, the
technical report, and rehearsing the presentation.

## 2. Who owns what

Each person pushes the files of the part they own and presents that part.
`python tools/team_files.py list <name>` prints the exact file list.

| Person | Part | Files |
|---|---|---|
| **Blen**  | Project setup, Task 3 Viterbi, Task 4 tagger, presentation website | `README.md`, `PROJECT_DESCRIPTION.md`, `TEAM_PLAN.md`, `.gitignore`, `requirements.txt`, `run_all.py`, `tools/team_files.py`, `src/__init__.py`, `src/config.py`, `src/viterbi.py`, `src/worked_example.py`, `src/tagger.py`, `src/demo.py`, `src/demo_site.py`, `src/demo_site_template.html`, `tests/check_demo_site.js`, `data/demo_sentences.txt`, `outputs/viterbi_worked_example.md`, `outputs/tagger_demo.md`, `outputs/demo_site.html` |
| **Hayat** | Task 1: WIC preprocessing and article split | `src/download.py`, `src/text_utils.py`, `src/preprocess.py`, `docs/wic_format.md`, `data/raw/WIC_LICENSE.txt`, `data/processed/*.tsv`, `outputs/corpus_summary.csv`, `outputs/tag_inventory.csv`, `outputs/preprocessing_log.*` |
| **Eleni** | Task 2: HMM estimation, smoothing, tuning α and k | `src/hmm.py`, `src/tune.py`, `models/*`, `outputs/validation_grid.*`, `outputs/figures/A_heatmap.png`, `docs/task_explanations.md` |
| **Sinisini** | Task 5: evaluation, baseline, results page | `src/evaluate.py`, `src/baseline.py`, `src/metrics.py`, `src/report_utils.py`, `src/report_page.py`, `src/page_template.html`, `outputs/results_page.html`, `outputs/test_*`, `outputs/figures/test_confusion_matrix.png` |
| **Feven** | Task 6: GPAC, Task 7: error analysis, video | `src/gpac.py`, `data/gpac/*`, `outputs/gpac_report.md`, `src/error_analysis.py`, `outputs/error_candidates.md`, `docs/error_analysis.md`, `src/make_video.py`, `outputs/video/*` |

The raw corpora (`data/raw/wic.vert.gz`, `data/raw/gpac_chunks/`) are **not**
pushed. `python run_all.py` downloads them again.

## 3. How to push (everyone)

You need Git, Python 3.10+, and a GitHub account. Unzip the project zip
somewhere, for example `Desktop\NLP_zip`. Below, `<ZIP>` means that folder
(the one that contains `run_all.py`) and `<REPO_URL>` is the link Blen sends.

### Step 0: Blen goes first

1. On GitHub, create a new **empty** repository, `amharic-pos-tagger`, with no
   README. Then go to **Settings → Collaborators** and invite Hayat, Eleni,
   Sinisini and Feven.
2. In PowerShell:
   ```powershell
   cd $HOME\Desktop
   git clone <REPO_URL> amharic-pos-tagger
   cd amharic-pos-tagger
   git config user.name "Blen"
   git config user.email "<your GitHub email>"
   python "<ZIP>\tools\team_files.py" copy blen "<ZIP>" .
   git add .
   git commit -m "Project setup, Viterbi decoder, tagger tool and presentation site"
   git push
   ```
3. Send the zip and the `<REPO_URL>` to everyone.

### Steps for Hayat, Eleni, Sinisini and Feven (after Blen has pushed)

1. Accept the GitHub invitation from your email.
2. In PowerShell, replacing `<name>` with `hayat`, `eleni`, `sinisini` or `feven`:
   ```powershell
   cd $HOME\Desktop
   git clone <REPO_URL> amharic-pos-tagger
   cd amharic-pos-tagger
   git config user.name "<Your Name>"
   git config user.email "<your GitHub email>"
   python "<ZIP>\tools\team_files.py" copy <name> "<ZIP>" .
   git status
   git add .
   git commit -m "<your message, see below>"
   git pull --rebase
   git push
   ```
   `git status` should list only your own files. Nobody shares a file, so
   there are no merge conflicts. If `git push` is rejected, run
   `git pull --rebase` and then `git push` again.

Commit messages:
- Hayat: `Task 1: WIC preprocessing, sentence segmentation and article split`
- Eleni: `Task 2: HMM parameter estimation, smoothing and validation tuning`
- Sinisini: `Task 5: test evaluation, baseline, metrics and results page`
- Feven: `Task 6-7: GPAC application, error analysis and video`

### Final check (Blen, after all five have pushed)

```powershell
cd $HOME\Desktop
git clone <REPO_URL> check-repo
cd check-repo
python -m pip install -r requirements.txt
python tools/team_files.py check     # every file has an owner
python run_all.py                    # downloads data and reproduces every number
node tests/check_demo_site.js        # optional: the website matches Python
```

## 4. Remaining work: each person's tasks

### Blen
- Write report **Chapter 1** (introduction: background, problem, objectives,
  scope) and **Chapter 6** (conclusion: findings, limitations,
  recommendations).
- Write the **Viterbi part of Chapter 4**: the algorithm, complexity, log space
  and the worked example. Copy the tables from
  `outputs/viterbi_worked_example.md`.
- **Assemble the final report** and check that its numbers match `README.md`.
- In the presentation: the introduction, the live tagger and the Viterbi
  step-through. Open `outputs/demo_site.html`, press ← / → to move between
  slides and **N** for speaker notes.

### Hayat
- Write report **Chapter 3** (data and preprocessing). Use
  `docs/wic_format.md`, `outputs/preprocessing_log.md`,
  `outputs/corpus_summary.csv` and `outputs/tag_inventory.csv`.
- **Second annotator for the agreement check.** Tag the same GPAC sentences as
  Feven, independently, in a copy of
  `data/gpac/gpac_manual_annotation_template.tsv`, and save it as
  `data/gpac/gpac_manual_gold_annotator2.tsv`. Read
  `data/gpac/ANNOTATION_GUIDE.md` first.
- Check the expected tags of the worked example and the demo sentences
  (`data/demo_sentences.txt`), because you are a fluent reader of the corpus
  conventions.
- Present: the "Data" slide.

### Eleni
- Write report **Chapter 2** (literature review: POS tagging, HMMs, Viterbi,
  prior Amharic tagging work such as Getachew 2001, Gambäck et al. 2009 and
  Tachbelie et al.).
- Write the **estimation part of Chapter 4**: π, A and B, add-α smoothing,
  `<UNK>` classes and the choice of α and k. Use `outputs/validation_grid.md`
  and `models/pi.csv`, and include the A heatmap figure.
- Present: the "HMM", "Parameters" and "Tuning" slides.

### Sinisini
- Write the **WIC evaluation part of Chapter 5**: the baseline comparison
  table, per-tag P/R/F1, macro and weighted F1, the confusion matrix and the
  top 5 confusions, with a short interpretation of the best and worst tags.
  Use `outputs/test_results.md` and `outputs/figures/test_confusion_matrix.png`.
- Present: the "Results" slide.

### Feven
- **Main annotator for the manual GPAC sample.** Fill in the `gold_tag` column
  of `data/gpac/gpac_manual_annotation_template.tsv` (25 sentences, 278
  tokens) using only WIC tags. Compare it with Hayat's file, agree on a final
  version, save it as `data/gpac/gpac_manual_gold.tsv`, then run
  `python -m src.gpac`. This prints the accuracy, macro F1 and Cohen's kappa.
  Commit and push the two gold files and the updated `outputs/gpac_report.md`.
- Write the **GPAC and error-analysis parts of Chapter 5**, from
  `outputs/gpac_report.md` and `docs/error_analysis.md`. State who annotated
  the sample and what the agreement was. Add one GPAC error from the manual
  sample.
- Present: the "GPAC" and "Errors" slides.

After the annotation is pushed, Blen runs `python run_all.py` once more, so the
website and the results page show the manual-sample accuracy, and then pushes
the updated outputs.

## 5. Report outline (section 7 of the specification)

| Chapter | Content | Written by |
|---|---|---|
| 1 | Introduction: background, problem statement, objectives, scope | Blen |
| 2 | Literature review: POS tagging, HMMs, Viterbi, prior Amharic tagging work | Eleni |
| 3 | Data and preprocessing: WIC format, decisions, corpus statistics, split | Hayat |
| 4 | Method: parameter estimation, smoothing, unknown words *(Eleni)*; Viterbi and the worked example *(Blen)* | Eleni, Blen |
| 5 | Results: WIC evaluation and baseline *(Sinisini)*; GPAC application and evaluation, error analysis *(Feven)* | Sinisini, Feven |
| 6 | Conclusion: findings, limitations, recommendations | Blen |

Before the presentation, everyone should be able to explain their own part
and run `python -m src.tagger --gui` on their own laptop.
