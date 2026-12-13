# WIC preprocessing log

Random seed for the article split: 42

| decision | count |
|---|---|
| blank_lines_skipped | 1 |
| dropped_empty_token_tag_PUNC | 28 |
| dropped_empty_token_tag_V | 2 |
| dropped_empty_token_tag_VN | 1 |
| dropped_wordspace_token | 6 |
| fixed_missing_tag_to_NUMCR | 15 |
| fixed_missing_tag_to_PUNC | 1 |
| invalid_utf8_bytes_replaced | 8 |
| kept_PUNC_tag_on_non_punct_token | 58 |
| kept_multiword_token | 5439 |
| markup_lines | 4260 |
| raw_lines | 204822 |
| tag_fix_digit_PUNC_to_NUMCR | 1 |
| tag_fix_punct_AUX_to_PUNC | 1 |
| tag_fix_punct_CONJ_to_PUNC | 1 |
| tag_fix_punct_NPC_to_PUNC | 2 |
| tag_fix_punct_NP_to_PUNC | 2 |
| tag_fix_punct_NUMC_to_PUNC | 1 |
| tag_fix_punct_N_to_PUNC | 3 |
| tag_fix_punct_PREP_to_PUNC | 2 |
| tag_fix_punct_VREL_to_PUNC | 1 |
| tag_fix_punct_V_to_PUNC | 3 |
| word_control_or_space_chars_cleaned | 8 |

## Examples

**kept_multiword_token**

- `'ስህፈት ቤት\tN'`
- `'ኪሎ ሜትር\tN'`
- `'ኪሎ ሜትር\tN'`
- `'ኪሎ ሜትር\tN'`
- `'ሶስት አራተኛ\tNUMOR'`

**tag_fix_punct_V_to_PUNC**

- `'።\tV'`
- `'።\tV'`
- `'።\tV'`

**kept_PUNC_tag_on_non_punct_token**

- `'ትግራይ\tPUNC'`
- `'ላይ\tPUNC'`
- `'ውስጥ\tPUNC'`
- `'እስከ\tPUNC'`
- `'"ቦዲጋርድና" "\tPUNC'`

**tag_fix_punct_N_to_PUNC**

- `'፣\tN'`
- `'፣\tN'`
- `'፣\tN'`

**fixed_missing_tag_to_PUNC**

- `'።\t::'`

**dropped_wordspace_token**

- `'፡\tPUNC\t:'`
- `'፡\tPUNC\t:'`
- `'፡\tPUNC\t:'`
- `'፡\tPUNC\t:'`
- `'፡\tPUNC\t:'`

**word_control_or_space_chars_cleaned**

- `'\'\\x93\'->\'"\''`
- `'\'\\x93\'->\'"\''`
- `"'ከጎበ\\x97ቸው'->'ከጎበቸው'"`
- `"'ይጎበ\\x97ቸዋል'->'ይጎበቸዋል'"`
- `"'የማያገ\\x97ቸውን'->'የማያገቸውን'"`

**dropped_empty_token_tag_V**

- `'\tV\t'`
- `'\tV\t'`

**dropped_empty_token_tag_PUNC**

- `'\tPUNC\t'`
- `'\tPUNC\t'`
- `'\tPUNC\t'`
- `'\tPUNC\t'`
- `'\tPUNC\t'`

**fixed_missing_tag_to_NUMCR**

- `'1 298\t1 298'`
- `'1\t1'`
- `'1\t1'`
- `'1\t1'`
- `'1\t1'`

**tag_fix_digit_PUNC_to_NUMCR**

- `'10\tPUNC'`

**tag_fix_punct_CONJ_to_PUNC**

- `'።\tCONJ'`

**tag_fix_punct_NPC_to_PUNC**

- `'፣\tNPC'`
- `'፣\tNPC'`

**tag_fix_punct_PREP_to_PUNC**

- `'፤\tPREP'`
- `'፤\tPREP'`

**tag_fix_punct_AUX_to_PUNC**

- `'"\tAUX'`

**tag_fix_punct_NP_to_PUNC**

- `'፣\tNP'`
- `'፣\tNP'`

**dropped_empty_token_tag_VN**

- `'\tVN\t'`

**tag_fix_punct_VREL_to_PUNC**

- `'፤\tVREL'`

**tag_fix_punct_NUMC_to_PUNC**

- `'።\tNUMC'`

## Corpus summary

| index | articles | sentences | tokens | word_types | tags | mean_sent_len | max_sent_len |
|---|---|---|---|---|---|---|---|
| train | 852.00 | 6435.00 | 159343.00 | 29308.00 | 31.00 | 24.76 | 214.00 |
| val | 106.00 | 806.00 | 19940.00 | 7201.00 | 29.00 | 24.74 | 74.00 |
| test | 107.00 | 846.00 | 21241.00 | 7698.00 | 29.00 | 25.11 | 65.00 |
| overall | 1065.00 | 8087.00 | 200524.00 | 33910.00 | 31.00 | 24.80 | 214.00 |

## Tag inventory

| tag | count | share_% |
|---|---|---|
| N | 71280 | 35.55 |
| NP | 33454 | 16.68 |
| VP | 15411 | 7.69 |
| PUNC | 13792 | 6.88 |
| V | 12532 | 6.25 |
| ADJ | 8925 | 4.45 |
| VREL | 7480 | 3.73 |
| NUMCR | 5807 | 2.90 |
| PREP | 5534 | 2.76 |
| VN | 5236 | 2.61 |
| NC | 4627 | 2.31 |
| NUMP | 2520 | 1.26 |
| NPC | 2374 | 1.18 |
| ADV | 2306 | 1.15 |
| ADJP | 2281 | 1.14 |
| PRONP | 1514 | 0.76 |
| CONJ | 1370 | 0.68 |
| PRON | 1042 | 0.52 |
| AUX | 1000 | 0.50 |
| VPC | 864 | 0.43 |
| NUMOR | 256 | 0.13 |
| ADJC | 233 | 0.12 |
| VC | 190 | 0.09 |
| UNC | 170 | 0.08 |
| ADJPC | 95 | 0.05 |
| PRONPC | 80 | 0.04 |
| PRONC | 67 | 0.03 |
| NUMPC | 49 | 0.02 |
| NUMC | 28 | 0.01 |
| PREPC | 5 | 0.00 |
| INT | 2 | 0.00 |
