# Manual annotation of the GPAC sample (Task 6, evaluation)

## What to do

1. Open `gpac_manual_annotation_template.tsv`. It holds 25 sentences and 278
   tokens, one token per row. A spreadsheet works if you import it as
   tab-separated, UTF-8 text with no text qualifier, or you can use a text
   editor.
2. Fill in the `gold_tag` column using only the WIC tags below. Do not change
   the `sent_id`, `token_idx` or `word` columns.
3. Save the result as **`gpac_manual_gold.tsv`** in this folder.
4. **Agreement check (recommended):** a second group member tags the same
   template independently and saves it as
   **`gpac_manual_gold_annotator2.tsv`**. Agree on a final version and save
   that as `gpac_manual_gold.tsv`.
5. Run `python -m src.gpac`, or `python run_all.py`. The report
   `outputs/gpac_report.md` then includes accuracy, macro F1, per-tag scores
   and, if the second file exists, raw agreement and Cohen's kappa.

The template deliberately does not show the model's predictions, so that
they cannot bias the annotators. Record in the report who annotated, how
disagreements were resolved, and the kappa.

## WIC tagset

The tagset follows Demeke & Getachew (2006). A suffix **P** on a tag means
the word carries a preposition (በ-, ለ-, ከ-, የ-, …). A suffix **C** means it
carries a conjunction (-ና, -ም, …). **PC** means both.

| Tag | Meaning | WIC examples |
|---|---|---|
| N | noun | ማእከል, ብር, ከተማ |
| NP | noun + preposition | የኢትዮጵያ, ለዋልታ, በክልሉ |
| NC | noun + conjunction | ልማትና, ምርትና |
| NPC | noun + preposition + conjunction | ከመንግስትና, በመሆኑም |
| V | verb (main clause, finite) | አስታወቀ, ገልጸዋል, ዘግቧል |
| VP | verb + preposition / subordinate verb | እንደገለጹት, ሲሆን, እንደሆነ |
| VC | verb + conjunction | አያይዘውም, ሆኖም |
| VPC | verb + preposition + conjunction | እንደሚሰጥና |
| VREL | relative verb | የተለያዩ, ያለው, የሚገኙ |
| VN | verbal noun | መሆኑን, መስጠት |
| AUX | auxiliary | ነው, ናቸው, ነበር |
| ADJ | adjective | ከፍተኛ, ብሄራዊ, አቶ (title) |
| ADJP / ADJC / ADJPC | adjective + preposition / conjunction / both | በከፍተኛ / መንግስታዊና / በጥቃቅንና |
| NUMCR | cardinal number | 12, አንድ, ሚሊየን |
| NUMOR | ordinal number | 2ኛ, ሁለተኛ |
| NUMP / NUMC / NUMPC | number + preposition / conjunction / both | በመቶ, ለአንድ / ሁለቱም / በሁለቱም |
| PRON | pronoun | ይህ, ሌሎች |
| PRONP / PRONC / PRONPC | pronoun + preposition / conjunction / both | ከዚህ / ይህም / በዚህም |
| PREP | preposition / postposition | ላይ, ወደ, ጋር, ውስጥ |
| PREPC | preposition + conjunction | ውስጥና, በኋላም |
| CONJ | conjunction | እና, ግን, ደግሞ |
| ADV | adverb | ዛሬ, ትናንት, ብቻ |
| INT | interjection | (rare) |
| PUNC | punctuation | ። ፣ ፤ " ? ( ) |
| UNC | unclassified | ያህል |

More examples per tag are in `models/B_top_words.csv`.
