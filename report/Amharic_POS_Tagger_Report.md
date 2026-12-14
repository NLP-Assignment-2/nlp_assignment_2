NLP Assignment 2 (Group Project)

**Amharic Part-of-Speech Tagging with a Hidden Markov Model and the Viterbi Algorithm**

Technical Report

**PREPARED BY:**

Blen Nigussie  
Eleni Abebe  
Feven Muluken  
Hayat Ahmedjara  
Sinsine Wono

Course: Natural Language Processing    ·    Instructor: Dr. Fantahun

December 2026

# Abstract

This report describes a supervised part-of-speech (POS) tagger for Amharic built as a first-order Hidden Markov Model (HMM). The model is trained on the manually annotated Walta Information Center (WIC) news corpus, which in our copy contains 200,524 tokens in 8,087 sentences from 1,065 articles, annotated with 31 tags. Initial, transition and emission probabilities are estimated by maximum likelihood with add-α smoothing. Rare and unseen words are handled by a set of 273 `<UNK>` classes defined by surface form and by the first and last letter of the word. Tags are decoded with a Viterbi algorithm implemented from scratch in log space. All settings were chosen on a validation set; the corpus was split by article (80/10/10, seed 42).

On the held-out WIC test set (21,241 tokens) the tagger reaches **84.85% accuracy**, a macro F1 of 0.603 and a weighted F1 of 0.848, against 81.60% accuracy and a macro F1 of 0.566 for a most-frequent-tag baseline. The two systems are equally good on known words (90.0% vs 90.3%); the HMM's advantage comes entirely from unknown words (62.1% vs 25.6%). Applied to 600 sentences of the out-of-domain General-Purpose Amharic Corpus (GPAC), 36.3% of tokens are unknown to the model, twice the rate on WIC. Error analysis shows that most errors come from Amharic morphology: unseen inflected forms and tags that differ only in an attached preposition or conjunction.

**Keywords:** Amharic, part-of-speech tagging, hidden Markov model, Viterbi algorithm, add-α smoothing, unknown words, low-resource languages.

# Table of Contents

[Table of contents: insert an automatic table of contents here, headings level 1–2]


# 1. Introduction

## 1.1 Background

Part-of-speech tagging assigns each word in a sentence one grammatical category, such as noun, verb or adjective, using both the word itself and its context. It is one of the first steps in most natural language processing pipelines: syntactic parsing, named-entity recognition, information extraction, machine translation, text-to-speech and search all use POS tags as input features or as a way to reduce ambiguity.

Amharic is a Semitic language written in the Ge'ez (Ethiopic) script and is the working language of the Ethiopian federal government. It is morphologically rich: prepositions, conjunctions, relative markers, possessive and object suffixes attach to the stem, so that one orthographic word often corresponds to a whole English phrase. For example, በሚመረጡ combines በ- "in", የሚ- "that which", the root መረጥ "select" and a plural ending, and means roughly "in [those] that will be selected". This has two consequences for tagging. First, a large share of the word forms in new text has never been seen during training. Second, the WIC tagset encodes attached prepositions and conjunctions in the tag itself (for example NP, noun with preposition, and VPC, verb with preposition and conjunction), so that tags often differ only in a prefix fused into the first syllable.

Hidden Markov Models are the classic statistical approach to POS tagging. They are simple, fast, need only a tagged corpus, and their parameters can be read and explained directly, which makes them a natural baseline for a language with limited annotated resources such as Amharic.

## 1.2 Problem statement

Annotated Amharic text is scarce, and the rich morphology produces many unseen word forms. The task of this project is to build, from first principles, a supervised POS tagger for Amharic: estimate an HMM from the manually tagged WIC corpus, decode with a Viterbi algorithm written without any tagging library, evaluate it fairly on held-out WIC articles, and test how well it transfers to the different, unannotated text of GPAC.

## 1.3 Objectives

**General objective:** to design, implement and evaluate a first-order HMM POS tagger for Amharic trained on WIC and applied to GPAC.

**Specific objectives:**

1. Convert the vertical-format WIC corpus into sentence-level word and tag sequences and document every preprocessing decision.
2. Estimate the initial (π), transition (A) and emission (B) probabilities by maximum likelihood, with add-α smoothing and an unknown-word model.
3. Implement the Viterbi algorithm in log space with backpointers, and verify it against a hand-traced worked example.
4. Build a command-line and graphical tagger that loads the saved model and tags new sentences.
5. Evaluate the tagger on the WIC test set with accuracy, per-tag precision, recall and F1, macro and weighted F1 and a confusion matrix, and compare it with a most-frequent-tag baseline.
6. Apply the tagger to GPAC, measure its unknown-word rate, evaluate it on a manually tagged sample, and analyse its errors.
## 1.4 Scope and limitations

The project is limited to a supervised, first-order HMM. All parameters are estimated by relative-frequency counting; unsupervised training with Forward–Backward or Baum–Welch is out of scope. The original WIC tagset of 31 tags is kept without merging. The implementation uses Python 3 with NumPy and pandas for data handling, Matplotlib and Seaborn for plots and scikit-learn only for computing metrics; no HMM or tagging library is used. GPAC has no gold annotation, so its evaluation is limited to a small manually tagged sample.

## 1.5 Organisation of the report

Chapter 2 reviews POS tagging, HMMs, the Viterbi algorithm and earlier work on Amharic. Chapter 3 describes the WIC and GPAC data, the preprocessing decisions and the data split. Chapter 4 presents the method: parameter estimation, smoothing, unknown words, the Viterbi algorithm with a worked example, the tagger tool and the evaluation protocol. Chapter 5 reports the results on WIC and GPAC and analyses errors. Chapter 6 concludes with findings, limitations and recommendations.

# 2. Literature Review

## 2.1 Part-of-speech tagging

POS tagging is a sequence-labelling problem: given words w₁ … wₙ, find tags t₁ … tₙ. The difficulty is ambiguity (the same form can take different tags in different contexts) and unknown words. Approaches range from hand-written rules, through statistical generative models such as HMMs, to discriminative models: maximum entropy taggers (Ratnaparkhi, 1996), the averaged perceptron (Collins, 2002), conditional random fields (Lafferty et al., 2001) and, more recently, neural sequence models. A standard textbook treatment is given by Jurafsky and Martin (2025).

## 2.2 Hidden Markov Models for tagging

An HMM models a sentence as generated by a hidden Markov chain of tags, each of which emits one word. Rabiner (1989) gives the classic tutorial on HMMs, including the three problems of evaluation, decoding and learning. Church (1988) and Cutting et al. (1992) showed that statistical taggers based on tag-sequence and word-given-tag probabilities reach high accuracy on English. The TnT tagger of Brants (2000) remains a strong HMM reference: it uses a second-order (trigram) model with linear interpolation smoothing and a suffix-based model for unknown words, and showed that a well-engineered HMM is competitive with more complex models. Our model is the first-order version of this family; TnT's suffix model and trigram transitions are the most direct extensions.

## 2.3 The Viterbi algorithm

Viterbi (1967) introduced a dynamic-programming algorithm for decoding convolutional codes that finds the single most probable state sequence of a Markov source. For tagging, it finds the tag sequence that maximises P(W, T) in O(n·|T|²) time instead of enumerating |T|ⁿ sequences. Because the product of many probabilities underflows floating-point arithmetic, practical implementations work with sums of log probabilities (Rabiner, 1989; Jurafsky and Martin, 2025).

## 2.4 Previous work on Amharic POS tagging

Getachew (2001) built one of the first Amharic POS taggers, a stochastic HMM tagger trained on a small manually tagged corpus. The WIC corpus used here was created by manually annotating news articles from the Walta Information Center; Demeke and Getachew (2006) describe the tagset of about 30 tags and the annotation problems caused by Amharic morphology, in particular clitics that attach prepositions and conjunctions to nouns, verbs, adjectives, pronouns and numerals. The corpus is distributed through the LINDAT repository (Rychlý, 2016).

Gambäck et al. (2009) compared several tagging methods (HMM, maximum entropy and support vector machine based taggers) on WIC with different tagsets. They found that maximum entropy gave the best results, that HMM and SVM taggers performed comparably, and that all taggers performed worse than reported English results, mainly because of unknown words. Tachbelie and Menzel (2009) built an Amharic tagger to provide features for factored language modelling, and Gebre (2010) studied POS tagging for Amharic with several machine-learning methods. Morphological analysers such as HornMorpho (Gasser, 2011) segment Amharic words into stems and affixes and have been used to tag larger corpora automatically (Gezmu et al., 2018). Large unannotated corpora such as GPAC (Gereme et al., 2021), built together with Amharic word embeddings for fake-news detection, now make it possible to test taggers on text outside the news domain.

The common findings of this work motivate our design: unknown words are the main source of error, and the tagset's fused prepositions and conjunctions create fine distinctions that depend on morphology more than on context. Our contribution is a fully documented, from-scratch first-order HMM with an affix-based unknown-word model, a fair article-level evaluation against a baseline, and a test of transfer to the general-purpose GPAC corpus.

# 3. Data and Preprocessing

## 3.1 The WIC corpus and its format

WIC is distributed as one vertical-format file, wic.vert.gz (1,300,976 bytes compressed, 204,822 lines). The file was inspected before any code was written. Table 1 summarises how it marks each structure. The figures reported in this report are the counts measured on our copy, not the approximate figures in the specification.

| Structure | How the file marks it | Count |
|---|---|---|
| Article start | `<doc id="…">` line; no closing tag, the next `<doc>` starts a new article | 1,065 |
| Headline | token lines between `<title>` and `</title>` | 1,065 |
| Dateline | one self-closing `<dateline … />` line before the body | 1,065 |
| Token | WORD<TAB>TAG<TAB>TRANSLITERATION, e.g. ዞኑ N zonu | 200,545 lines |
| Sentence boundary | no sentence markup; sentences end at ። or !, headlines at `</title>` | – |
| Punctuation | usually a separate token tagged PUNC (። 8,045, ፣ 3,534, ፤ 1,421) | 13,810 PUNC |

**Table 1.** Structure of the WIC vertical file.

## 3.2 Sentence segmentation and tokenisation

Because WIC has no sentence tags, a sentence is closed at the tokens ።, ! or ? (? never occurs in WIC), at the end of a headline and at the end of an article. Every sentence is kept as an ordered sequence of (word, tag) pairs, in the original order, and no transition is ever counted across two sentences. Punctuation tokens are kept with their PUNC tag, because they carry boundary information that the transition model uses (for example, verbs are usually followed by ።).

The same tokeniser is used for WIC, the tagger tool and GPAC. It normalises the double wordspace ፡፡ and :: to ።, treats a single ፡ as a space, splits off ። ፣ ፤ ፥ ፦ ፧ ! ? quotation marks, brackets, commas and semicolons as separate tokens, and keeps /, ., - and : inside tokens because WIC keeps forms such as ዶ/ር, አ.ም and 10:00 as single tokens. Control and zero-width characters are removed and text is NFC-normalised.

## 3.3 Malformed lines and preprocessing decisions

Every decision that changes the corpus is logged with its count (Table 2). Only tags that are impossible for the word form were changed; all other gold annotation was left as it is.

| Problem / decision | Example | Count | Action |
|---|---|---|---|
| Tag column missing | 1⇥1, ።⇥:: | 16 | numerals → NUMCR, ። → PUNC |
| Empty word | ⇥PUNC⇥ | 31 | dropped |
| Ethiopic wordspace ፡ as a token | ፡⇥PUNC | 6 | dropped (tokeniser treats ፡ as a space) |
| Pure punctuation with non-PUNC tag | ።⇥V, ፣⇥N | 16 | tag changed to PUNC |
| Digits tagged PUNC | 10⇥PUNC | 1 | tag changed to NUMCR |
| Invalid UTF-8 bytes | transliteration column | 8 | replaced (column not used) |
| Control characters in words | ከጎበ\x97ቸው | 8 | removed |
| Multi-word tokens | ኪሎ ሜትር⇥N | 5,439 | kept as single gold units |
| Word with punctuation, tagged PUNC | ተፈጸመ።⇥PUNC | 58 | kept and reported |
| Markup lines | `<doc>`, `<title>`, `<dateline>` | 4,260 | used for structure, not tokens |

**Table 2.** Preprocessing decisions and their counts.

## 3.4 Tagset and tag inventory

The original 31 WIC tags are kept; no tags were renamed or merged. Table 3 lists each tag with its meaning, count and share of all tokens. The distribution is very skewed: N and NP alone cover 52.2% of tokens, while ten tags each have less than 0.2%. Most of the small tags are the conjunction (C) and preposition-plus-conjunction (PC) variants of the main categories.

| Tag | Meaning | Count | Share |
|---|---|---|---|
| N | noun | 71,280 | 35.55% |
| NP | noun + preposition | 33,454 | 16.68% |
| VP | verb + preposition | 15,411 | 7.68% |
| PUNC | punctuation | 13,792 | 6.88% |
| V | verb | 12,532 | 6.25% |
| ADJ | adjective | 8,925 | 4.45% |
| VREL | relative verb | 7,480 | 3.73% |
| NUMCR | cardinal number | 5,807 | 2.90% |
| PREP | preposition | 5,534 | 2.76% |
| VN | verbal noun (infinitive) | 5,236 | 2.61% |
| NC | noun + conjunction | 4,627 | 2.31% |
| NUMP | number + preposition | 2,520 | 1.26% |
| NPC | noun + preposition + conjunction | 2,374 | 1.18% |
| ADV | adverb | 2,306 | 1.15% |
| ADJP | adjective + preposition | 2,281 | 1.14% |
| PRONP | pronoun + preposition | 1,514 | 0.76% |
| CONJ | conjunction | 1,370 | 0.68% |
| PRON | pronoun | 1,042 | 0.52% |
| AUX | auxiliary verb | 1,000 | 0.50% |
| VPC | verb + preposition + conjunction | 864 | 0.43% |
| NUMOR | ordinal number | 256 | 0.13% |
| ADJC | adjective + conjunction | 233 | 0.12% |
| VC | verb + conjunction | 190 | 0.10% |
| UNC | unclassified | 170 | 0.09% |
| ADJPC | adjective + preposition + conjunction | 95 | 0.05% |
| PRONPC | pronoun + preposition + conjunction | 80 | 0.04% |
| PRONC | pronoun + conjunction | 67 | 0.03% |
| NUMPC | number + preposition + conjunction | 49 | 0.02% |
| NUMC | number + conjunction | 28 | 0.01% |
| PREPC | preposition + conjunction | 5 | 0.00% |
| INT | interjection | 2 | 0.00% |

**Table 3.** WIC tag inventory (whole corpus).

## 3.5 Article-level data split

The corpus was split by article, not by sentence, so that no article contributes to more than one subset: 80% of articles for training, 10% for validation and 10% for testing, shuffled with the fixed random seed 42. Because articles differ in length, Table 4 reports sentences and tokens for each subset. The training set is used to estimate π, A and B; the validation set to choose α, k and the unknown-word settings; and the test set only once, for the final evaluation.

| Subset | Articles | Sentences | Tokens | Word types | Tags | Mean sentence length |
|---|---|---|---|---|---|---|
| train | 852 | 6,435 | 159,343 | 29,308 | 31 | 24.8 |
| val | 106 | 806 | 19,940 | 7,201 | 29 | 24.7 |
| test | 107 | 846 | 21,241 | 7,698 | 29 | 25.1 |
| overall | 1,065 | 8,087 | 200,524 | 33,910 | 31 | 24.8 |

**Table 4.** Corpus statistics per subset.

## 3.6 GPAC sample

GPAC, the General-Purpose Amharic Corpus, is a large unannotated corpus collected from a variety of sources and released with an Amharic fake-news detection study (Gereme et al., 2021); the version used here is GPAC.txt, about 1 GB. Five 2 MB byte-range slices were taken at 10%, 30%, 50%, 70% and 90% of the file so that the sample covers different parts of the corpus. The text was tokenised with the Task 1 rules (፡፡ was normalised to ።) and segmented at ። ! ? and ፧. Of 48,163 segmented sentences, 4,716 were rejected for length, 499 as duplicates and 444 as mostly non-Ethiopic, leaving 42,504 eligible sentences. 600 of them (9,968 tokens) were drawn at random with a fixed seed for the application, and a separate sample of 25 sentences (278 tokens) was drawn for manual annotation.

# 4. Method

## 4.1 Model

The tags are the hidden states of a first-order HMM and the words are its observations. For a sentence W = w₁ … wₙ with tags T = t₁ … tₙ the joint probability is

P(W, T) = π(t₁) · B(t₁, w₁) · ∏ᵢ₌₂…ₙ A(tᵢ₋₁ → tᵢ) · B(tᵢ, wᵢ)

This rests on two assumptions. The **Markov assumption** says that a tag depends only on the previous tag; the **output-independence assumption** says that a word depends only on its own tag. The tagger returns T̂ = argmax_T P(T | W) = argmax_T P(W, T), since P(W) does not depend on T.

## 4.2 Maximum-likelihood estimation

All counts C(·) are taken over the training set only. The initial probability is the share of sentences that start with tag t; the transition probability counts tag pairs only inside sentences, so C(t′,·) counts t′ only where it has a successor; and the emission probability is the share of tag t's tokens that are the word w:

π(t) = C(sentences starting with t) / C(sentences)

A(t′ → t) = C(t′, t) / C(t′, ·)        B(t, w) = C(t, w) / C(t)

## 4.3 Add-α smoothing

Unsmoothed estimates give probability 0 (log = −∞) to any unseen event and block every path through it. Add-α smoothing is applied to π, A and B:

P_α(t | t′) = (C(t′, t) + α) / (C(t′, ·) + α|T|)

P_α(w | t) = (C(t, w) + α) / (C(t) + α(|V| + U))

π is smoothed in the same way with denominator C(sentences) + α|T|. U is the number of unknown-word symbols. With a single `<UNK>` symbol, U = 1 and the emission denominator is exactly the C(t) + α(|V| + 1) of the specification; with the class model of Section 4.4 there are U = 273 symbols, and the same formula reserves mass for each of them.

## 4.4 Unknown words

Training words with frequency ≤ k are replaced by an unknown-word symbol, and at test time every word that is not in the vocabulary V is mapped to a symbol in the same way. Two unknown-word models were compared:

- **single:** one `<UNK>` symbol, as in the specification;
- **classes (optional extension):** surface classes for punctuation, numbers, numbers with an affix, Latin script and multi-word tokens, then classes defined by the first and/or last Ethiopic letter of the word (for example `<UNK-Pየ-Sን>`), backing off to plain `<UNK>`. Because Amharic prefixes and suffixes fuse into the first and last syllables, these letters approximate the word's affixes. Letter classes are kept only if they have at least 20 training examples.

A spelling normalisation was also tested: **homophone folding** maps letter series that represent the same sound onto the series WIC uses (ሐ, ኀ → ሀ; ሠ → ሰ; ዐ → አ; ፀ → ጸ, and the interchangeable ሃ, ሓ, ኃ → ሀ and ኣ, ዓ → አ). WIC itself mixes ሀ and ሃ (ሀብት 88 times, ሃብት 49 times), and GPAC uses series WIC never uses.

## 4.5 Choosing the settings on validation data

All 32 combinations of α ∈ {1, 0.1, 0.01, 0.001}, k ∈ {1, 2}, the two unknown-word models and folding on or off were trained on the training set and scored on the validation set. Table 5 gives the α results required by the specification (single `<UNK>`, no folding) and Table 6 the best configurations overall.

| α | Accuracy, k = 1 | Accuracy, k = 2 |
|---|---|---|
| 1 | 77.32% | 76.72% |
| 0.1 | 80.12% | 78.64% |
| 0.01 | 80.39% | 78.81% |
| 0.001 | 80.35% | 78.81% |

**Table 5.** Validation accuracy for each α and k (single `<UNK>`, no folding).

| Unknown-word model | Folding | k | α | Val. accuracy | Val. macro F1 |
|---|---|---|---|---|---|
| classes (selected) | homophone | 1 | 0.001 | 85.08% | 0.623 |
| classes | none | 1 | 0.01 | 85.08% | 0.604 |
| classes | homophone | 1 | 0.01 | 85.08% | 0.604 |
| classes | none | 1 | 0.001 | 85.04% | 0.623 |
| classes | none | 1 | 0.1 | 84.89% | 0.571 |
| classes | homophone | 1 | 0.1 | 84.88% | 0.571 |

**Table 6.** Best configurations on validation; the selected one is marked.

The selected configuration is **α = 0.001, k = 1, `<UNK>` classes and homophone folding**, with 85.08% validation accuracy. The rule was highest validation accuracy, then validation macro F1; on an exact tie, folding was preferred because it maps other spellings onto WIC's convention. The class model is the largest improvement, about 4.7 points over a single `<UNK>`. α = 1 is clearly too strong; below α = 0.01 the curve is flat, because α then only matters for events that were never seen. k = 1 beats k = 2 because fewer real words are lost to `<UNK>`.

## 4.6 The learned parameters

The final model has |T| = 31 tags, a vocabulary of |V| = 12,219 word types and 273 unknown-word symbols. Table 7 shows the ten most likely sentence-initial tags. Almost half of all sentences start with NP (a noun with a preposition, such as "in the region …"), which reflects the style of news reporting.

| Tag | Sentences starting with tag | π(t) | log π(t) |
|---|---|---|---|
| NP | 2,919 | 0.4536 | -0.791 |
| N | 1,295 | 0.2012 | -1.603 |
| PRONP | 411 | 0.0639 | -2.751 |
| ADJ | 216 | 0.0336 | -3.394 |
| ADV | 201 | 0.0312 | -3.466 |
| NPC | 190 | 0.0295 | -3.522 |
| PREP | 167 | 0.0260 | -3.652 |
| ADJP | 165 | 0.0256 | -3.664 |
| VP | 133 | 0.0207 | -3.879 |
| CONJ | 131 | 0.0204 | -3.894 |

**Table 7.** Initial probabilities π: the ten most frequent sentence-initial tags.

The transition matrix A is a 31 × 31 matrix saved as models/A_transition.csv; Figure 1 shows it as a heatmap. Strong transitions include ADJ → N (0.698), NP → N (0.541), NUMCR → N (0.508) and V → PUNC (0.651): Amharic is verb-final, so a finite verb is usually followed by the sentence end. The reverse transition PUNC → V is rare (0.0042).

![Transition matrix A (previous tag in rows, next tag in columns).](figures/A_heatmap.png)

**Figure 1.** Transition matrix A (previous tag in rows, next tag in columns).

The emission matrix B (31 × 12,492) is saved in full as models/B_emission_full.csv.gz. Table 8 shows the most likely words for some frequent tags; the complete top-word list is in models/B_top_words.csv.

| Tag | Top words, B(t, w) |
|---|---|
| N | ማእከል (0.015), ብር (0.013), እንፎርሜሽን (0.009), `<UNK-Sን>` (0.009), ስራ (0.008) |
| NP | ለዋልታ (0.013), የኢትዮጵያ (0.013), `<UNK-MULTI>` (0.013), የልማት (0.012), የክልሉ (0.010) |
| V | አስታወቀ (0.046), ገልጸዋል (0.042), ዘግቧል (0.037), አስታውቀዋል (0.035), ተናግረዋል (0.030) |
| ADJ | አቶ (0.157), ከፍተኛ (0.042), ዶክተር (0.029), መንግስታዊ (0.027), ብሄራዊ (0.024) |
| PREP | ላይ (0.320), ወደ (0.108), ጋር (0.092), ውስጥ (0.089), እስከ (0.056) |
| PUNC | ። (0.585), ፣ (0.256), ፤ (0.102), " (0.030), / (0.016) |

**Table 8.** Most likely words for selected tags (emission probabilities).

## 4.7 The Viterbi algorithm

The decoder is implemented in src/viterbi.py with NumPy arrays only. Each phase is a separate function:

1. **Initialisation:** for every tag t, V₁(t) = log π(t) + log B(t, w₁).
2. **Recursion:** for i = 2 … n and every tag t, V_i(t) = max over t′ of [V_{i−1}(t′) + log A(t′ → t)] + log B(t, w_i). The maximising t′ is stored as the backpointer bp_i(t).
3. **Termination:** t*ₙ** = argmax_t Vₙ(t); Vₙ(t*ₙ) is log P(W, T*).
4. **Backtracking:** for i = n … 2, t*_{i−1} = bp_i(t*_i).

Each recursion step compares |T| predecessors for each of |T| tags, so decoding takes **O(n·|T|²) time**, and the V and backpointer matrices take **O(n·|T|) memory**. With |T| = 31, a 25-token sentence needs about 24,000 additions.

## 4.8 Why log space

Every factor of P(W, T) is a probability, often around 10⁻³ to 10⁻⁵, so the product shrinks quickly. A float64 cannot represent normal numbers below about 10⁻³⁰⁸, and below about 4.9·10⁻³²⁴ the result is exactly 0.0; then every path scores 0 and the argmax is meaningless. For the longest test sentence (65 tokens), the raw product of the probabilities along the Viterbi path is already 2.30e-213, while its log score is -489.62. Decoding one whole test article (tir22a05.htm, 620 tokens) as a single sequence makes the effect clear: the raw product becomes exactly **0.0 at token 98**, while the sum of logs continues to -4907.67 (Figure 2).

![Raw product vs log score while decoding one test article as a single sequence.](figures/underflow.png)

**Figure 2.** Raw product vs log score while decoding one test article as a single sequence.

## 4.9 Worked example

To check the implementation, the four-token sentence **ተማሪዎቹ ትምህርት ጀመሩ ።** ("The students started school.") was traced by hand. All four tokens are in the training vocabulary. Table 9 lists the parameter values on the winning path; the full tables for all 31 tags are in outputs/viterbi_worked_example.md.

| i | Word | Tag | log π or log A(prev → tag) | log B(tag, word) | V_i(tag) |
|---|---|---|---|---|---|
| 1 | ተማሪዎቹ | N | log π(N) = -1.6032 | -8.3068 | -9.910 |
| 2 | ትምህርት | N | log A(N → N) = -1.2266 | -5.2093 | -16.346 |
| 3 | ጀመሩ | V | log A(N → V) = -2.4227 | -6.0706 | -24.839 |
| 4 | ። | PUNC | log A(V → PUNC) = -0.4291 | -0.5364 | -25.805 |

**Table 9.** Parameter values on the Viterbi path of the worked example.

**Initialisation.** V₁(N) = -1.6032 + (-8.3068) = -9.910, the best of all 31 tags. **Recursion.** For w₂, the best predecessor of N is N: -9.910 + (-1.2266) + (-5.2093) = -16.346. For w₃, V₃(V) = -16.346 + (-2.4227) + (-6.0706) = -24.839 with backpointer N. For w₄, V₄(PUNC) = -24.839 + (-0.4291) + (-0.5364) = -25.805 with backpointer V. Table 10 shows the five best cells of each column of the V matrix.

| w1 = ተማሪዎቹ | w2 = ትምህርት | w3 = ጀመሩ | w4 = ። |
|---|---|---|---|
| N (-9.91) | N (-16.35) | V (-24.84) | PUNC (-25.80) |
| PRONPC (-16.52) | VPC (-28.33) | VPC (-34.77) | AUX (-42.61) |
| PRONP (-16.77) | ADV (-28.38) | ADV (-34.82) | VN (-43.47) |
| VC (-17.50) | VP (-28.39) | VP (-34.83) | VPC (-43.67) |
| PRON (-17.54) | PREP (-28.44) | PREP (-34.88) | NUMPC (-43.69) |

**Table 10.** The five best V_i(t) values per position.

**Termination.** t*₄ = argmax V₄(t) = PUNC, with log P(W, T*) = -25.805. **Backtracking.** bp₄(PUNC) = V, bp₃(V) = N, bp₂(N) = N. The output is **ተማሪዎቹ/N  ትምህርት/N  ጀመሩ/V  ።/PUNC**, which matches the expected tags. An independent plain-Python implementation (no NumPy) gives the same path, the same score and identical backpointers, with a largest difference of 0.0 in any V cell, so the code's output matches the hand trace.

Three further test sentences, one of which contains unknown numbers and a multi-word name, are tagged in outputs/viterbi_worked_example.md. For example, in sentence 532 the unseen number 146 is mapped to `<UNK-NUM>` and correctly tagged NUMCR, and all nine tokens are tagged correctly.

## 4.10 Integrated tagger tool

The tagger (src/tagger.py) loads the saved parameters from the models/ folder without retraining, tokenises the input with the Task 1 rules, splits it into sentences, runs Viterbi and prints each word beside its tag, marking words that were mapped to an `<UNK>` symbol. It can be used in four ways: python -m src.tagger "sentence", --file for a text file, an interactive prompt, and --gui for a graphical window in which unknown words are highlighted. A demonstration on six sentences that do not occur in WIC is in outputs/tagger_demo.md. A presentation website (outputs/demo_site.html) runs the same model in the browser, with a step-by-step view of the Viterbi trellis; on every WIC test and GPAC token it gives exactly the same tags as the Python implementation.

## 4.11 Baseline and evaluation metrics

The baseline gives each known word the tag it had most often in training (ties broken alphabetically) and each unknown word the most frequent training tag overall, N. Both systems are evaluated on the test set with token accuracy (overall, and separately for known and unknown words), precision P = TP / (TP + FP), recall R = TP / (TP + FN) and F1 = 2PR / (P + R) per tag, macro F1 (every tag weighted equally) and weighted F1 (weighted by tag frequency), and a row-normalised confusion matrix. For the HMM, "unknown" means mapped to an `<UNK>` symbol; for the baseline it means not seen in training. scikit-learn is used only to compute these metrics.

## 4.12 Reproducibility

A single command, python run_all.py, downloads the raw data if missing, preprocesses WIC, runs the validation grid, trains the final model, evaluates on the test set, produces the worked example, tags GPAC and collects error examples, in about 20 seconds. All random seeds are fixed (seed 42) and the trained parameters are saved to disk.

# 5. Results and Discussion

## 5.1 Overall results on the WIC test set

The test set contains 21,241 tokens; 18.5% of them are mapped to an `<UNK>` symbol and 13.4% never occur in the training data. Table 11 compares the HMM with the most-frequent-tag baseline.

| System | Accuracy | Macro F1 | Weighted F1 | Known-word acc. | Unknown-word acc. |
|---|---|---|---|---|---|
| Most-frequent-tag baseline | 81.60% | 0.566 | 0.809 | 90.26% | 25.56% |
| HMM + Viterbi | 84.85% | 0.603 | 0.848 | 90.01% | 62.09% |

**Table 11.** HMM vs baseline on the WIC test set.

The HMM improves accuracy by 3.3 points and macro F1 by 0.038. The gain comes entirely from unknown words: on known words the baseline is as good (90.3% vs 90.0%), because for a known word the most frequent tag is usually right. On unknown words the baseline can only guess N (25.6%), while the HMM combines the transition model with the affix-based `<UNK>` classes and reaches 62.1%. This is the contribution of the transition model. The HMM makes 3,219 errors in total (15.15% of tokens).

## 5.2 Per-tag results

Table 12 gives precision, recall and F1 for each tag that occurs in the gold test data, ordered by frequency, with the baseline F1 for comparison. Macro and weighted F1 are averaged over these 29 tags.

| Tag | Precision | Recall | F1 | Support | Baseline F1 |
|---|---|---|---|---|---|
| N | 0.923 | 0.920 | 0.922 | 7,468 | 0.844 |
| NP | 0.820 | 0.837 | 0.828 | 3,508 | 0.822 |
| VP | 0.687 | 0.660 | 0.673 | 1,655 | 0.668 |
| PUNC | 0.999 | 0.999 | 0.999 | 1,512 | 0.999 |
| V | 0.899 | 0.846 | 0.872 | 1,337 | 0.868 |
| ADJ | 0.789 | 0.774 | 0.781 | 903 | 0.783 |
| VREL | 0.682 | 0.744 | 0.712 | 820 | 0.670 |
| NUMCR | 0.879 | 0.893 | 0.886 | 626 | 0.839 |
| VN | 0.833 | 0.797 | 0.815 | 576 | 0.811 |
| PREP | 0.856 | 0.933 | 0.893 | 571 | 0.903 |
| NC | 0.817 | 0.863 | 0.839 | 502 | 0.701 |
| NUMP | 0.903 | 0.798 | 0.847 | 292 | 0.752 |
| NPC | 0.650 | 0.800 | 0.717 | 260 | 0.518 |
| ADJP | 0.538 | 0.438 | 0.483 | 224 | 0.543 |
| ADV | 0.580 | 0.672 | 0.622 | 195 | 0.638 |
| CONJ | 0.874 | 0.826 | 0.849 | 184 | 0.860 |
| PRONP | 0.685 | 0.782 | 0.731 | 156 | 0.741 |
| AUX | 0.775 | 0.754 | 0.764 | 114 | 0.822 |
| PRON | 0.588 | 0.604 | 0.596 | 111 | 0.619 |
| VPC | 0.494 | 0.448 | 0.470 | 87 | 0.170 |
| NUMOR | 0.788 | 0.743 | 0.765 | 35 | 0.817 |
| ADJC | 0.765 | 0.448 | 0.565 | 29 | 0.489 |
| VC | 0.600 | 0.261 | 0.364 | 23 | 0.353 |
| UNC | 0.200 | 0.222 | 0.210 | 18 | 0.000 |
| NUMPC | 0.500 | 0.200 | 0.286 | 10 | 0.167 |
| ADJPC | 0.000 | 0.000 | 0.000 | 9 | 0.000 |
| PRONPC | 0.000 | 0.000 | 0.000 | 8 | 0.000 |
| PRONC | 0.000 | 0.000 | 0.000 | 5 | 0.000 |
| NUMC | 0.000 | 0.000 | 0.000 | 3 | 0.000 |

**Table 12.** Precision, recall and F1 per tag on the WIC test set.

**Best tags.** PUNC (0.999), N (0.922), PREP (0.893), NUMCR (0.886). These are frequent tags with distinctive forms: punctuation marks, numbers and prepositions form small closed sets, and N is the largest class. **Worst tags.** ADJPC, PRONPC, PRONC and NUMC score F1 = 0 and NUMPC only 0.286. They are the rare conjunction variants, with only 74, 69, 55, 23 and 34 training tokens. VP, VREL and ADJP are frequent but still weak (F1 0.673, 0.712 and 0.483) because they differ from NP, V and N mainly in a prefix fused into the first syllable. The many small tags are why macro F1 (0.603) is far below weighted F1 (0.848).

## 5.3 Confusion matrix

Figure 3 shows the row-normalised confusion matrix (gold tag in rows, predicted tag in columns) and Table 13 the five most frequent confusions.

![Row-normalised confusion matrix on the WIC test set.](figures/test_confusion_matrix.png)

**Figure 3.** Row-normalised confusion matrix on the WIC test set.

| Gold tag | Predicted tag | Count | Share of gold row |
|---|---|---|---|
| N | NP | 181 | 2.4% |
| VP | NP | 173 | 10.4% |
| NP | VP | 166 | 4.7% |
| VP | VREL | 166 | 10.0% |
| N | ADJ | 127 | 1.7% |

**Table 13.** The five most frequent confusions.

All five confusions are between tags that share a stem category and differ in an attached element (N/NP, VP/NP, VP/VREL) or between noun and adjective, which WIC itself annotates inconsistently for words such as ምክትል "deputy". The prefixes በ-, ለ-, የ- and የሚ- are fused into the first syllable of the word, so neither the emission of an unknown word nor a first-order transition can always tell these tags apart.

## 5.4 GPAC: application

The 600 sampled GPAC sentences (9,968 tokens) were tagged automatically, and the output is saved as data/gpac/gpac_auto_tagged.tsv with the columns Sentence ID, Word and Predicted tag (plus the `<UNK>` symbol used). 36.3% of GPAC tokens are mapped to `<UNK>`, twice the rate on the WIC test set (18.5%), and 33.2% of tokens never occur in the WIC training data. Table 14 lists the most frequent unknown words.

| Word | Count | `<UNK>` symbol | Predicted tag |
|---|---|---|---|
| ? | 30 | `<UNK-PUNCT>` | PUNC |
| ) | 23 | `<UNK-PUNCT>` | PUNC |
| ( | 18 | `<UNK-PUNCT>` | PUNC |
| ም | 14 | `<UNK-Sም>` | N |
| ዓ | 14 | `<UNK-Pአ>` | N |
| እኔ | 8 | `<UNK-Sኔ>` | N |
| ኢሳት | 7 | `<UNK-Pኢ-Sት>` | VP |
| ፥ | 7 | `<UNK-PUNCT>` | PUNC |
| ቢሊዮን | 6 | `<UNK-Sን>` | N |
| እንዲህ | 6 | `<UNK-Sህ>` | N |

**Table 14.** Most frequent unknown words in the GPAC sample.

The unknown words show the domain shift. Punctuation such as ?, ( and ) never occurs in WIC but is now tagged PUNC through the `<UNK-PUNCT>` class. First-person and conversational forms such as እኔ "I" and ብዬ "I said" are almost absent from news. Different spelling conventions (ዓ instead of WIC's አ) are partly handled by homophone folding. The predicted tag distribution also shifts: PRON, AUX and CONJ are about two to three times more frequent in GPAC than in WIC training, which reflects narrative and opinion text.

## 5.5 GPAC: evaluation on a manually tagged sample

A random sample of 25 GPAC sentences (278 tokens), separate from the analysis above, was tagged by hand with the WIC tagset following data/gpac/ANNOTATION_GUIDE.md. The model's predictions were not shown to the annotators.

**[TO COMPLETE after the annotation: annotators (main: Feven Muluken; second: Hayat Ahmedjara), number of double-annotated tokens, raw agreement and Cohen's κ, how disagreements were resolved, and the model's accuracy and macro F1 on the final gold sample. All numbers are printed by python -m src.gpac and written to outputs/gpac_report.md.]**

## 5.6 Error analysis

The 3,219 test errors were grouped by likely cause; the categories overlap, so one error can count in more than one row (Table 15).

| Cause | Test errors | Share of errors |
|---|---|---|
| Ambiguous known word (seen with >= 2 tags in training) | 1,510 | 46.9% |
| Unknown word (mapped to `<UNK>`) | 1,489 | 46.3% |
| First-order limit (previous tag predicted correctly, known word, error) | 1,334 | 41.4% |
| Tokenisation: multi-word or punctuation-glued token | 265 | 8.2% |
| Rare gold tag (< 300 training tokens) | 89 | 2.8% |

**Table 15.** Causes of errors on the WIC test set (categories overlap).

Unknown words are 18.5% of test tokens but account for almost half of the errors. The following examples, from the WIC test set and GPAC, illustrate each cause. The token in question is shown in bold.

| Cause / source | Sentence (excerpt) | Gold | Predicted | Explanation |
|---|---|---|---|---|
| Ambiguous word (WIC test, sentence 2546) | የክልሉን **ምክትል** ርእሰ-መስተዳድር … | N | ADJ | ምክትል "deputy" occurs 69 times as ADJ and 62 times as N in training. Because B(t, w) divides by the size of the tag, B(ADJ, ምክትል) ≈ 0.0096 is far larger than B(N, ምክትል) ≈ 0.0011, and together with A(ADJ → N) = 0.698 this outweighs the transition NP → N. The same construction is tagged N later in the same sentence, so this is genuine ambiguity made worse by inconsistent annotation. |
| Unknown word from rich morphology (WIC test, sentence 3152) | … **በሚመረጡ** ወረዳዎች … | NP | VP | በሚመረጡ occurs once in training, so with k = 1 it becomes `<UNK-Pበ-Sጡ>`. The first-letter class በ- covers both nouns and verbs with a preposition and cannot see the inner relative marker -ሚ-. The parallel form በሚገኙ in the same sentence is gold NP, while WIC tags such forms VP elsewhere. |
| First-order limit (WIC test, sentence 4673) | … ማሳደግ **ሲሆን** ፤ … | VP | V | ሲሆን "while it is" is VP 166 times and V only 7 times in training, so the emission prefers VP. But the next token ፤ is tagged PUNC like the full stop ።, and A(V → PUNC) = 0.651 against A(VP → PUNC) = 0.030. The path score for V (≈ 1.2·10⁻⁴) beats VP (≈ 4.4·10⁻⁵). A first-order model cannot tell that ፤ joins clauses while ። ends a sentence. |
| Rare tag (WIC test, sentences 5113 and 1626) | **ከዚህም** በመነሳት … / 17 **በመቶና** 32 በመቶ | PRONPC / NUMPC | PRONP / NPC | PRONPC has only 69 training tokens and NUMPC only 34; ከዚህም never occurs as PRONPC in training, and the class of the unknown በመቶና was learned mostly from NPC words. Four rare tags score F1 = 0. |
| Domain shift (GPAC-style sentence) | ዛሬ ጠዋት በከተማዋ ከባድ ዝናብ **ዘነበ** ። | V | N | ዘነበ "it rained" occurs three times in WIC, always as the personal name Zenebe (N), so the emission copies the news usage. ጠዋት "morning" never occurs in WIC and is tagged VP through its suffix class. Weather and everyday narration are rare in news text. |
| Tokenisation and preprocessing (WIC test; GPAC) | **1ሺ 466** / **አንተነህ ደመቀ** | NUMCR / N | NP / NUMCR | WIC annotates 5,439 multi-word units such as numbers and full names as single tokens. They are mostly unique, become `<UNK-MULTI>`, and are tagged correctly only 57.5% of the time against 84.8% overall. Raw GPAC text is tokenised on spaces, so it can never contain such units: ምክር ቤት "council" becomes two tokens. |
| Effect of smoothing α | (all test tokens) | – | – | With α = 1 instead of 0.001, test accuracy falls from 84.85% to 81.70%; the smaller α fixes 1,110 tokens and breaks 441. α(\|V\| + U) pseudo-counts are added to every tag's emission denominator: for the rare tag VC (148 training tokens) a word seen 10 times gets B ≈ 0.0009 with α = 1 but ≈ 0.062 with α = 0.001, while for N almost nothing changes. A large α therefore pushes the decoder towards frequent tags such as N and NP, which hurts macro F1 most (validation: 0.479 vs 0.623). |

**Table 16.** Analysed errors with gold tag, predicted tag and likely cause.

Overall, the errors confirm the findings of earlier Amharic work: unknown words and the fused prepositions and conjunctions dominate. Annotation inconsistencies in WIC (the same construction with different tags) set an upper limit on what any tagger can reach.

# 6. Conclusion and Recommendations

## 6.1 Findings

- A first-order HMM with a from-scratch log-space Viterbi decoder reaches 84.85% accuracy on held-out WIC articles, 3.3 points above a most-frequent-tag baseline, with macro F1 0.603 and weighted F1 0.848.
- The transition model's contribution is concentrated on unknown words (62.1% vs 25.6%); on known words both systems reach about 90%.
- Unknown-word classes based on surface form and on the first and last letter of the word were the largest single improvement on validation (about 4.7 points).
- A small smoothing constant (α = 0.001) is clearly better than α = 1, mainly because large α dilutes the emissions of rare tags.
- Log-space computation is necessary: the raw probability product of one test article underflows to 0.0 after 98 tokens.
- On GPAC the unknown-word rate doubles to 36.3%, so domain shift is the main risk when applying the tagger outside news text.
## 6.2 Limitations

- The first-order Markov assumption sees only the previous tag; useful information from two tags back and from the next word is lost.
- Unknown words are represented only by their first and last letter, which cannot see inner morphemes such as the relative marker -ሚ-.
- Rare tags (the C and PC variants) have too few training examples for reliable estimates.
- WIC's multi-word tokens cannot be produced by a whitespace tokeniser on raw text, so training and application tokenisation differ.
- The model is trained only on news, and the GPAC evaluation rests on a small manual sample.
- During development the test evaluation was run more than once; two later changes (allowing single-example surface classes and folding ዓ to አ) were motivated by the GPAC output, not by test scores, and the validation grid was rerun after both.
## 6.3 Recommendations

1. **Suffix-based unknown-word model.** Estimate P(t | last n letters) for n = 1 … 4 with back-off, as in TnT (Brants, 2000), on transliterated text so that vowel endings separate from consonants.
2. **Morphological segmentation** (for example with HornMorpho) before tagging, so that clitics such as በ-, የ-, -ና and -ም are separated and the P and C tag variants become combinations of a few frequent tags.
3. **Second-order (trigram) HMM** with deleted interpolation, and PUNC transitions split by punctuation mark, so that ፤ and ። behave differently.
4. **Discriminative taggers** such as maximum entropy, CRF, averaged perceptron or BiLSTM-CRF models, which can use overlapping features (prefixes, suffixes, word shape, neighbouring words).
5. **Domain adaptation** for GPAC: annotate a small amount of non-news text, or use self-training, and extend the spelling normalisation.
6. **Consistent tokenisation** between training and application, either by splitting WIC's multi-word tokens or by adding a multi-word lexicon to the tokeniser.
# References

Brants, T. (2000). TnT: A statistical part-of-speech tagger. In *Proceedings of the Sixth Applied Natural Language Processing Conference (ANLP 2000)*, pp. 224–231. Seattle, WA.

Church, K. W. (1988). A stochastic parts program and noun phrase parser for unrestricted text. In *Proceedings of the Second Conference on Applied Natural Language Processing*, pp. 136–143. Austin, TX.

Cohen, J. (1960). A coefficient of agreement for nominal scales. *Educational and Psychological Measurement*, 20(1), 37–46.

Collins, M. (2002). Discriminative training methods for hidden Markov models: Theory and experiments with perceptron algorithms. In *Proceedings of EMNLP 2002*, pp. 1–8.

Cutting, D., Kupiec, J., Pedersen, J., & Sibun, P. (1992). A practical part-of-speech tagger. In *Proceedings of the Third Conference on Applied Natural Language Processing*, pp. 133–140.

Demeke, G. A., & Getachew, M. (2006). Manual annotation of Amharic news items with part-of-speech tags and its challenges. *ELRC Working Papers*, 2(1), 1–16.

Gambäck, B., Olsson, F., Argaw, A. A., & Asker, L. (2009). Methods for Amharic part-of-speech tagging. In *Proceedings of the First Workshop on Language Technologies for African Languages (AfLaT 2009)*, pp. 104–111. Athens, Greece.

Gasser, M. (2011). HornMorpho: A system for morphological processing of Amharic, Oromo, and Tigrinya. In *Proceedings of the Conference on Human Language Technology for Development*. Alexandria, Egypt.

Gebre, B. G. (2010). *Part of speech tagging for Amharic*. MSc thesis, University of Wolverhampton.

Getachew, M. (2001). *Automatic part of speech tagging for Amharic language: An experiment using stochastic hidden Markov approach*. MSc thesis, Addis Ababa University.

Gezmu, A. M., Seyoum, B. E., Gasser, M., & Nürnberger, A. (2018). Contemporary Amharic corpus: Automatically morpho-syntactically tagged Amharic corpus. In *Proceedings of the First Workshop on Linguistic Resources for Natural Language Processing (LR4NLP)*, pp. 65–70.

Gereme, F., Zhu, W., Ayalew, T., & Alemu, D. (2021). Combating fake news in "low-resource" languages: Amharic fake news detection accompanied by resource crafting. *Information*, 12(1), 20. https://doi.org/10.3390/info12010020

Jurafsky, D., & Martin, J. H. (2025). *Speech and Language Processing* (3rd ed., draft). Chapters on sequence labelling and hidden Markov models.

Lafferty, J., McCallum, A., & Pereira, F. (2001). Conditional random fields: Probabilistic models for segmenting and labeling sequence data. In *Proceedings of ICML 2001*, pp. 282–289.

Rabiner, L. R. (1989). A tutorial on hidden Markov models and selected applications in speech recognition. *Proceedings of the IEEE*, 77(2), 257–286.

Ratnaparkhi, A. (1996). A maximum entropy model for part-of-speech tagging. In *Proceedings of EMNLP 1996*, pp. 133–142.

Rychlý, P. (2016). *Amharic WIC Corpus*. LINDAT/CLARIAH-CZ digital library, Charles University, Prague.

Tachbelie, M. Y., & Menzel, W. (2009). Amharic part-of-speech tagger for factored language modeling. In *Proceedings of RANLP 2009*. Borovets, Bulgaria.

Viterbi, A. J. (1967). Error bounds for convolutional codes and an asymptotically optimum decoding algorithm. *IEEE Transactions on Information Theory*, 13(2), 260–269.

# Appendix A. Running the Code

Setup and full reproduction (Python 3.10+):

`python -m pip install -r requirements.txt`

`python run_all.py`

`python -m src.tagger "`ተማሪዎቹ` `ትምህርት` `ጀመሩ።`"`

`python -m src.tagger --gui`

Main deliverables and where they are:

| Deliverable | Location |
|---|---|
| Preprocessed corpus | data/processed/train.tsv, val.tsv, test.tsv; outputs/preprocessing_log.md |
| HMM parameters | models/hmm_params.npz, models/hmm_meta.json, pi.csv, A_transition.csv, B_emission_full.csv.gz, vocabulary.txt |
| Viterbi + worked example | src/viterbi.py, outputs/viterbi_worked_example.md |
| POS tagger | src/tagger.py, outputs/tagger_demo.md |
| Evaluation results | outputs/test_results.md, test_per_tag.csv, figures/test_confusion_matrix.png |
| GPAC output | data/gpac/gpac_auto_tagged.tsv (application); data/gpac/gpac_manual_gold.tsv (evaluation) |
| Error analysis | docs/error_analysis.md, outputs/error_candidates.md |
| Presentation | outputs/demo_site.html |

**Table 17.** Deliverables and their files.

# Appendix B. Team Contributions

| Member | Implementation | Report |
|---|---|---|
| Blen Nigussie | Project setup, Viterbi decoder and worked example, tagger tool (CLI and GUI), presentation website, integration | Chapters 1 and 6, Section 4.7–4.10, final editing |
| Hayat Ahmedjara | WIC parsing, tokenisation, preprocessing log, article split; second GPAC annotator | Chapter 3 |
| Eleni Abebe | HMM estimation, smoothing, unknown-word classes, validation tuning | Chapter 2, Sections 4.1–4.6 |
| Sinsine Wono | Evaluation metrics, baseline, confusion matrix, results page | Sections 5.1–5.3 |
| Feven Muluken | GPAC sampling and tagging, manual annotation, error analysis | Sections 5.4–5.6 |

**Table 18.** Distribution of work among group members.
