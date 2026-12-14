# GPAC

## Part A - Application (automatic tagging, no gold standard)

Selection: five 2 MB byte-range slices of GPAC.txt (at 10/30/50/70/90% of the file); Task 1 tokenisation; '፡፡' normalised to '።'; segmentation at ። ! ? ፧. Filtering counts:

| step | count |
|---|---|
| eligible | 42504 |
| rejected_duplicate | 499 |
| rejected_length | 4716 |
| rejected_non_ethiopic | 444 |
| segmented | 48163 |

Tagged: 600 sentences, 9968 tokens -> `data\gpac\gpac_auto_tagged.tsv`

- Tokens mapped to <UNK> by the model: **3618 (36.30%)**
- Tokens whose exact form never occurs in WIC training: 3311 (33.22%)
- Sentences with at least one <UNK>: 596 of 600

### Most frequent unknown words

| word | count | <UNK> symbol | predicted tag |
|---|---|---|---|
| ? | 30 | <UNK-PUNCT> | PUNC |
| ) | 23 | <UNK-PUNCT> | PUNC |
| ( | 18 | <UNK-PUNCT> | PUNC |
| ዓ | 14 | <UNK-Pአ> | N |
| ም | 14 | <UNK-Sም> | N |
| እኔ | 8 | <UNK-Sኔ> | N |
| ፥ | 7 | <UNK-PUNCT> | PUNC |
| ኢሳት | 7 | <UNK-Pኢ-Sት> | VP |
| ተብሏል | 6 | <UNK-Pተ-Sል> | V |
| ቢሊዮን | 6 | <UNK-Sን> | N |
| የሰብዓዊ | 6 | <UNK-Sዊ> | ADJ |
| ፦ | 6 | <UNK-PUNCT> | PUNC |
| እንዲህ | 6 | <UNK-Sህ> | N |
| አስተዋጽኦ | 5 | <UNK-Pአ> | N |
| ብዬ | 5 | <UNK-Pብ> | N |
| አገራት | 5 | <UNK-Pአ-Sት> | N |
| 2007 | 5 | <UNK-NUM> | NUMCR |
| ሃገራት | 5 | <UNK-Sት> | N |
| ወይ | 4 | <UNK-Sይ> | N |
| ግብር | 4 | <UNK-Sር> | N |
| ምክንያቱም | 4 | <UNK-Sም> | N |
| ይሄ | 4 | <UNK-Pይ> | PRON |
| ለምን | 4 | <UNK-Pለ-Sን> | NP |
| ይሄን | 4 | <UNK-Sን> | N |
| እናት | 4 | <UNK-Pእ-Sት> | VP |

### Most used <UNK> symbols

| symbol | count |
|---|---|
| <UNK-Sን> | 184 |
| <UNK-Pየ-Sን> | 92 |
| <UNK-Sት> | 91 |
| <UNK-Sም> | 86 |
| <UNK-PUNCT> | 84 |
| <UNK-Pየ-Sት> | 69 |
| <UNK-Pየ-Sው> | 69 |
| <UNK-Sል> | 64 |
| <UNK-Sች> | 63 |
| <UNK-Sና> | 61 |
| <UNK-Sው> | 60 |
| <UNK-Sር> | 59 |
| <UNK-Pአ-Sም> | 57 |
| <UNK-Pአ> | 51 |
| <UNK-Sስ> | 49 |

### Predicted tag distribution vs WIC training distribution

| index | WIC train % | GPAC predicted % |
|---|---|---|
| N | 35.59 | 32.47 |
| NP | 16.61 | 14.64 |
| VP | 7.70 | 9.24 |
| PUNC | 6.87 | 9.19 |
| V | 6.24 | 7.78 |
| ADJ | 4.50 | 3.14 |
| VREL | 3.73 | 4.70 |
| NUMCR | 2.92 | 2.21 |
| PREP | 2.78 | 3.52 |
| VN | 2.60 | 2.39 |
| NC | 2.27 | 1.47 |
| NUMP | 1.24 | 0.96 |
| NPC | 1.19 | 0.75 |
| ADV | 1.17 | 0.81 |
| ADJP | 1.15 | 0.50 |
| PRONP | 0.77 | 0.96 |
| CONJ | 0.66 | 1.42 |
| PRON | 0.51 | 1.36 |
| AUX | 0.49 | 1.81 |
| VPC | 0.43 | 0.32 |
| NUMOR | 0.12 | 0.05 |
| ADJC | 0.11 | 0.09 |
| VC | 0.09 | 0.03 |
| UNC | 0.08 | 0.11 |
| ADJPC | 0.05 | 0.01 |
| PRONPC | 0.04 | 0.01 |
| PRONC | 0.03 | 0.02 |
| NUMPC | 0.02 | 0.00 |
| NUMC | 0.01 | 0.01 |
| PREPC | 0.00 | 0.01 |
| INT | 0.00 | 0.00 |

## Part B - Evaluation (manual sample)

Template: `data\gpac\gpac_manual_annotation_template.tsv` (25 sentences, 278 tokens, drawn at random with seed 43 from the application sentences of 5-20 tokens; predictions are not shown in it).

## Evaluation on the manual sample

**Not run yet:** fill in `data\gpac\gpac_manual_annotation_template.tsv` and save it as `data\gpac\gpac_manual_gold.tsv`, then rerun.
