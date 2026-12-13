# Task-by-task explanation: Amharic POS tagger (HMM + Viterbi)

This note explains what each task asks for, what the code does and why, what
came out, and where the files are. Each task ends with **Comments**: things to
check, fix or say in the report. A list of all open items is at the end.

The full pipeline runs with `python run_all.py` in about 20 seconds. The order
is: download → Task 1 → Task 2 → Task 5 → Task 3 → Task 4 → Task 6 → Task 7 →
results page. Task 5 runs before Task 3 because the worked example uses the
trained model and test sentences.

---

## The big picture

**Part-of-speech (POS) tagging** gives every word in a sentence a grammatical
category: noun (N), verb (V), adjective (ADJ) and so on. Example:

```
ተማሪዎቹ/N  ትምህርት/N  ጀመሩ/V  ።/PUNC      "The students started school."
```

The project uses a **Hidden Markov Model (HMM)**. The tags are the hidden
states and the words are what we observe. The model has three tables:

| Symbol | Name | Question it answers | Example |
|---|---|---|---|
| π (pi) | initial probabilities | How likely is a sentence to *start* with tag t? | π(NP) = 0.45: many sentences start with a noun + preposition |
| A | transition matrix | Given the previous tag t′, how likely is tag t next? | A(ADJ→N) = 0.70: adjectives are usually followed by nouns |
| B | emission matrix | Given tag t, how likely is word w? | B(PUNC, ።) = 0.58 |

To tag a sentence, the **Viterbi algorithm** finds the tag sequence with the
highest combined probability π × A × B. It does this efficiently with
dynamic programming instead of trying every possible sequence.

Two data sets are used:

- **WIC** (Walta Information Center corpus): about 200,000 Amharic news words
  that already have correct tags. It is used to train and test the model.
- **GPAC**: a large *untagged* Amharic corpus. The trained model is applied to
  it to see how well it works on text from outside WIC.

---

## Task 1: Preprocessing the WIC corpus

**Goal:** turn the raw corpus file into clean train, validation and test sets.

**What the code does** ([src/preprocess.py](../src/preprocess.py)):

1. **Reads the "vertical" format.** Each line is
   `WORD <TAB> TAG <TAB> TRANSLITERATION`. Lines that start with `<` are markup
   (`<doc>`, `<title>`, `<dateline>`). The format was inspected first and is
   described in [docs/wic_format.md](wic_format.md).
2. **Finds sentence boundaries.** WIC has no sentence markers, so a sentence
   ends at `።`, `!` or `?`, and at the end of a headline or article. This
   matters because an HMM must not learn a "transition" from the last word of
   one sentence to the first word of the next.
3. **Cleans the data. Every change is counted and logged:**
   - 8 broken UTF-8 bytes were replaced, and control characters were removed
     from 8 words.
   - 31 empty tokens and 6 Ethiopic wordspace tokens (`፡`) were dropped.
   - 16 lines with a missing tag were fixed where the tag is certain:
     numbers → NUMCR, `።` → PUNC.
   - 17 tags that are impossible for the word form were corrected, e.g. `።`
     tagged V → PUNC.
   - Questionable but possible gold tags were **kept** and only counted (58
     non-punctuation words tagged PUNC, 5,439 multi-word tokens). The rule is
     that gold annotation is not second-guessed.
4. **Splits by article, not by sentence**: 80 / 10 / 10 % with random seed 42.
   Sentences from one article share names and topics. Splitting by article
   keeps them all on one side, so the test set is genuinely unseen text.

**Results:** 200,524 tokens, 8,087 sentences, 1,065 articles, 31 tags.
N (35.6 %) and NP (16.7 %) together are more than half of all tokens. Eight
tags have fewer than 300 examples.

**Files:** `data/processed/{train,val,test}.tsv`,
`outputs/preprocessing_log.md`, `outputs/corpus_summary.csv`,
`outputs/tag_inventory.csv`.

**Comments**
- The article-level split is a strong point. Say explicitly in the report why
  it was chosen (to prevent leakage between train and test).
- The preprocessing log has a count for every decision. Copy its table into
  the report rather than describing the cleaning in general terms.

---

## Task 2: Training the HMM (estimating π, A, B)

**Goal:** estimate π, A and B from the training data, with smoothing and a way
to handle unknown words.

**How the probabilities are estimated** ([src/hmm.py](../src/hmm.py)). This is
supervised training, so it is counting. **Maximum likelihood estimation**
means relative frequency:

```
A(t′→t) = C(t′, t) / C(t′)       how often t follows t′, divided by how often t′ occurs
B(t, w) = C(t, w)  / C(t)        how often word w has tag t, divided by how often t occurs
```

**Why smoothing is needed (add-α).** Any pair never seen in training would get
probability 0, and a single 0 makes the whole sentence's probability 0. Add-α
smoothing adds a small pseudo-count α to every cell:

```
B(t, w) = (C(t, w) + α) / (C(t) + α(|V| + U))
```

|V| is the vocabulary size and U is the number of `<UNK>` symbols.

**Unknown words.** A word in the test data that never occurred in training has
no column in B. The fix: training words with frequency ≤ k are replaced by
`<UNK>`, so the model learns what rare words look like. Two refinements were
tried:

- **`<UNK>` classes:** instead of a single `<UNK>`, several are used, based on
  the word's form: punctuation, number, Latin letters, multi-word, and Ethiopic
  first and last letter (e.g. `<UNK-Pየ-Sን>`). This suits Amharic because
  prefixes such as የ- ("of"), በ- ("in") and suffixes such as -ው ("the") fuse
  into the first and last syllable of the word.
- **Homophone folding:** Amharic has several letters that sound the same
  (ሀ/ሐ/ኀ, ሰ/ሠ, አ/ዐ, ጸ/ፀ). Writers use them inconsistently, so they are
  mapped to one form.

**Hyper-parameter tuning** ([src/tune.py](../src/tune.py)): every combination
of α ∈ {1, 0.1, 0.01, 0.001}, k ∈ {1, 2}, single or class `<UNK>`, and with or
without folding was trained on *train* and scored on *validation*. That is 32
models. The test set was not used for this.

**Selected:** α = 0.001, k = 1, `<UNK>` classes, homophone folding.
Validation accuracy 0.8508.

The largest gain comes from `<UNK>` classes: about +0.047 accuracy over a
single `<UNK>`. Smaller α helps up to 0.01, after which it hardly matters.

**Files:** `models/hmm_params.npz`, `models/hmm_meta.json`, readable CSVs
(`pi.csv`, `A_transition.csv`, `B_top_words.csv`),
`outputs/figures/A_heatmap.png`, `outputs/validation_grid.md`.

**Comments**
- **The winning settings are effectively a tie.** Three configurations score
  0.8508, and the difference to the next ones is about 0.0004, which is 8
  tokens out of 19,940. Folding gives **no measurable gain on WIC**. Its real
  justification is GPAC, where 4.4 % of tokens use spellings that WIC does not.
  Say this honestly instead of presenting folding as a validated improvement.
- **A side effect of a very small α** is visible in the worked example. For a
  word *never* seen with a tag, rare tags get a *higher* B than frequent tags.
  For example, B(INT, ጀመሩ) = 6.9·10⁻⁵ but B(N, ጀመሩ) = 1.8·10⁻⁸, because the
  pseudo-count is divided by a much smaller C(t). π and A usually correct this,
  but it is worth one sentence in the discussion. It is the mirror image of the
  α = 1 problem described in error analysis, Error 7.
- The smoothing denominator uses |V| + U. With a single `<UNK>`, U = 1, which
  matches the specification's |V| + 1 exactly. Mention this so the marker sees
  the formula was followed.

---

## Task 3: The Viterbi algorithm

**Goal:** implement Viterbi from scratch, show a worked example, and deal with
numerical underflow.

**How it works** ([src/viterbi.py](../src/viterbi.py)). The algorithm fills a
table V[i][t]: the score of the best tag path that ends with tag t at word i.

1. **Initialisation:** V₁(t) = log π(t) + log B(t, w₁)
2. **Recursion:** for each next word, for each tag t, take the best previous
   tag t′:
   Vᵢ(t) = maxₜ′ [Vᵢ₋₁(t′) + log A(t′→t)] + log B(t, wᵢ).
   Remember which t′ won; this is the **backpointer**.
3. **Termination:** the best last tag is the one with the highest Vₙ(t).
4. **Backtracking:** follow the backpointers from the end to the start to
   read off the full tag sequence.

Cost: O(n·|T|²). For a 25-word sentence with 31 tags that is about 24,000
operations, compared with 31²⁵ possible tag sequences.

**Why log space?** Multiplying many probabilities below 1 quickly gives a
number too small for the computer to store; it becomes 0.0. This is
**underflow**. The demo shows this. For the longest test sentence (65 tokens)
the raw product is 2.3·10⁻²¹³. For a whole 620-token article it becomes
exactly 0.0 from token 98 onwards. Adding logarithms instead of multiplying
probabilities avoids this: the log score is −4907.67, which is no problem to
store.

**Worked example:** "ተማሪዎቹ ትምህርት ጀመሩ ።" with every table printed. A
separate pure-Python version gives exactly the same result, which checks the
NumPy implementation.

**Files:** `src/viterbi.py` (each step is its own function),
`outputs/viterbi_worked_example.md`.

**Comments**
- In the presentation, show one recursion step by hand: one cell, its max over
  t′, and its backpointer. This is what markers usually check for
  understanding. The tables are already in the worked-example file.
- The expected tags for the example sentence (N N V PUNC) are the group's own
  judgement. One group member should confirm them.

---

## Task 4: The tagger program

**Goal:** a usable tool that tags new Amharic text with the saved model.

**What it does** ([src/tagger.py](../src/tagger.py)): it loads `models/`
without retraining, tokenises the input with the same rules as Task 1, splits
it into sentences, runs Viterbi, and prints each word with its tag. Words
unknown to the model are marked with their `<UNK>` class. There are four
modes: command line, file, interactive, and a GUI window (`--gui`) in which
unknown words are highlighted.

**Demonstration:** 6 new sentences that are not in WIC, in
`outputs/tagger_demo.md`.

**Comments**
Before presenting, check the demo output with a native speaker. Some tags look
wrong to me, and the report is stronger if you point them out yourselves:
- Sentence 1: **ናት** ("is", feminine) → V. WIC tags ነው/ናቸው as **AUX**, so
  AUX is probably correct. **የምትገኝ** ("which is located") → VP. A relative
  verb form is probably **VREL**.
- Sentence 4: **ጠዋት** ("morning") → VP, and **ዘነበ** ("it rained") → N. Both
  are wrong; this is already discussed in error analysis, Error 5.
- Showing a few wrong outputs and explaining them is better than showing only
  sentences where everything is correct.

---

## Task 5: Evaluation on the WIC test set

**Goal:** measure performance on unseen test data and compare it with a
simple baseline.

**Baseline** ([src/baseline.py](../src/baseline.py)): "most frequent tag".
Each known word gets the tag it had most often in training, and every unknown
word gets N. It uses no context. Any useful model must beat it.

**Metrics:**
- **Accuracy:** share of tokens tagged correctly.
- **Precision / recall / F1 per tag:** how reliable each tag is.
- **Macro F1:** the average of F1 over tags, each tag counting equally. It is
  sensitive to rare tags.
- **Weighted F1:** the average weighted by tag frequency. It is close to
  accuracy.
- **Confusion matrix:** which tag is mistaken for which.

**Results:**

| | Accuracy | Macro F1 | Known words | Unknown words |
|---|---|---|---|---|
| Baseline | 0.8160 | 0.5655 | 0.9026 | 0.2556 |
| **HMM** | **0.8485** | **0.6031** | 0.9001 | **0.6209** |

Most confusions are between N/NP, VP/NP and VP/VREL. These tags differ only in
a prefix fused into the word. Four very rare tags get F1 = 0.

**Files:** `outputs/test_results.md`, `outputs/test_per_tag.csv`,
`outputs/figures/test_confusion_matrix.png`, `outputs/test_predictions.tsv`.

**Comments**
- **Report the known/unknown split carefully.** The HMM is *slightly worse*
  than the baseline on known words (0.9001 vs 0.9026). **The whole gain comes
  from unknown words** (0.62 vs 0.26). Also, "known" means something
  different for the two systems: for the HMM a word must occur at least twice
  (k = 1), for the baseline once. The two columns are therefore not exactly
  comparable. Say that in a footnote. It is an interesting finding:
  transitions sometimes override a correct emission (see Error 3).
- Macro F1 is averaged over the **29** tags that occur in the test set. INT
  and PREPC do not occur in it. State this next to the number.
- The README notes that the test evaluation was run more than once during
  development. Keep that sentence in the report's honesty statement.

---

## Task 6: Applying the model to GPAC

**Goal:** apply the model to text outside WIC, and evaluate it on a
hand-tagged sample.

**Part A, application** ([src/gpac.py](../src/gpac.py)): GPAC.txt is 1 GB, so
five 2 MB slices are taken from across the file. The text is tokenised as in
Task 1 (`፡፡` is normalised to `።`), split into sentences, and filtered: too
short or too long, duplicates, and non-Ethiopic text are removed. 600 sentences
(9,968 tokens) are then tagged.

- **36.3 % of GPAC tokens are unknown**, against 18.5 % in the WIC test set.
  GPAC contains fiction, religious text and opinion pieces, while WIC is only
  news. This is called **domain shift**.
- The predicted tag distribution is similar to WIC's, which is a basic sanity
  check. More AUX, PRON and CONJ are predicted, which fits the more
  conversational text.

**Part B, evaluation:** a template with 25 random sentences (278 tokens) is
prepared *without* the model's predictions, so the annotators are not biased.

**Files:** `data/gpac/gpac_auto_tagged.tsv`,
`data/gpac/gpac_manual_annotation_template.tsv`,
`data/gpac/ANNOTATION_GUIDE.md`, `outputs/gpac_report.md`.

**Comments: not finished yet.** The manual annotation must be done by the
group:
1. Two members each tag the template independently, using
   `ANNOTATION_GUIDE.md`. Save the files as `gpac_manual_gold.tsv` and
   `gpac_manual_gold_annotator2.tsv`.
2. Discuss the disagreements, agree on one version, and save it as
   `gpac_manual_gold.tsv`.
3. Run `python -m src.gpac`. The report then adds accuracy, F1 and
   **Cohen's kappa**, which measures agreement between annotators with chance
   agreement removed.
4. Write down who annotated and how disagreements were resolved.

Expect GPAC accuracy to be noticeably below 84.8 %, because of the 36 % unknown
words. That is a finding to explain, not a failure.

---

## Task 7: Error analysis

**Goal:** explain *why* the model makes errors and suggest improvements.

**What was done** ([docs/error_analysis.md](error_analysis.md), generated
examples in `outputs/error_candidates.md`). The 3,219 test errors were put
into overlapping categories:

| Cause | Share of errors |
|---|---|
| Ambiguous known word (seen with ≥ 2 tags) | 46.9 % |
| Unknown word | 46.3 % |
| First-order limit (only the previous tag is visible) | 41.4 % |
| Tokenisation (multi-word / glued punctuation) | 8.2 % |
| Rare gold tag | 2.8 % |

Seven worked examples follow, each with the actual π/A/B numbers that explain
the decision, and six improvement suggestions: suffix models as in the TnT
tagger, morphological segmentation, a trigram HMM, CRF/neural taggers, domain
adaptation and tokenisation.

**Comments**
- **One factual error to fix.** Error 5 says ዘነበ has "3 training
  occurrences". The training file actually has **5** occurrences, all tagged
  N, in 5 sentences from 4 articles (`grep` on `data/processed/train.tsv`).
  The argument does not change; only the number is wrong.
- The analysis is strong because each example is explained with the model's
  real probabilities, not only described in words. Keep that style in the
  presentation.
- Error 7 (the effect of α) pairs well with the small-α comment under Task 2.
  Together they show that α trades off rare-tag versus frequent-tag bias.

---

## Results page and video (presentation material)

- `outputs/results_page.html` is a single page with every result, including
  an interactive Viterbi trellis. Open it in a browser.
- `outputs/video/amharic_pos_tagger.mp4` is a 60-second walkthrough with an
  animated Viterbi.

**Comment:** the README's deliverables table goes 1–7 and then 9. Check the
assignment specification for what deliverable 8 is (probably the presentation
or video) and add it to the table.

---

## Summary: what is left to do

| # | Item | Who | Effort |
|---|---|---|---|
| 1 | Manual GPAC annotation by 2 annotators, then rerun `python -m src.gpac` | group | ~1–2 h per person (278 tokens) |
| 2 | Fix "3 training occurrences" → 5 for ዘነበ in `docs/error_analysis.md` | anyone | 1 min |
| 3 | Check the expected tags of the worked example and demo sentences (ናት, የምትገኝ, …) | native speaker | 15 min |
| 4 | In the report, explain the known-word comparison and the effective tie in the validation results | report writer | — |
| 5 | Technical report and literature review | group | main remaining work |
| 6 | Presentation: use the results page, the video and one hand-worked Viterbi step | group | — |
| 7 | Check what deliverable 8 is and add it to the README table | anyone | 5 min |
