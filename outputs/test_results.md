# WIC test-set evaluation

Model settings (chosen on validation): {'alpha': 0.001, 'k': 1, 'unk_mode': 'classes', 'norm': 'homophone'}

Test tokens: 21241; mapped to <UNK>: 3928 (18.49%); never seen in training (OOV): 2844 (13.39%)

## HMM vs baseline

| system | accuracy | macro_F1 | weighted_F1 | acc_known | acc_unknown |
|---|---|---|---|---|---|
| Most-frequent-tag baseline | 0.8160 | 0.5655 | 0.8091 | 0.9026 | 0.2556 |
| HMM + Viterbi | 0.8485 | 0.6031 | 0.8479 | 0.9001 | 0.6209 |

Known/unknown for the HMM = in V vs mapped to <UNK>; for the baseline = seen vs not seen in training. Macro and weighted F1 are averaged over the 29 tags that occur in the gold test data.

- HMM known-word accuracy: 0.9001 on 17313 tokens
- HMM unknown-word accuracy: 0.6209 on 3928 tokens

## Per-tag precision / recall / F1 (HMM)

| tag | precision | recall | f1 | support | baseline_f1 |
|---|---|---|---|---|---|
| N | 0.9234 | 0.9203 | 0.9219 | 7468 | 0.8439 |
| NP | 0.8203 | 0.8367 | 0.8284 | 3508 | 0.8224 |
| VP | 0.6870 | 0.6604 | 0.6734 | 1655 | 0.6679 |
| PUNC | 0.9993 | 0.9987 | 0.9990 | 1512 | 0.9993 |
| V | 0.8990 | 0.8459 | 0.8717 | 1337 | 0.8684 |
| ADJ | 0.7889 | 0.7741 | 0.7814 | 903 | 0.7835 |
| VREL | 0.6823 | 0.7439 | 0.7118 | 820 | 0.6697 |
| NUMCR | 0.8789 | 0.8930 | 0.8859 | 626 | 0.8393 |
| VN | 0.8330 | 0.7969 | 0.8146 | 576 | 0.8108 |
| PREP | 0.8555 | 0.9335 | 0.8928 | 571 | 0.9030 |
| NC | 0.8170 | 0.8625 | 0.8391 | 502 | 0.7012 |
| NUMP | 0.9031 | 0.7979 | 0.8473 | 292 | 0.7520 |
| NPC | 0.6500 | 0.8000 | 0.7172 | 260 | 0.5185 |
| ADJP | 0.5385 | 0.4375 | 0.4828 | 224 | 0.5432 |
| ADV | 0.5796 | 0.6718 | 0.6223 | 195 | 0.6384 |
| CONJ | 0.8736 | 0.8261 | 0.8492 | 184 | 0.8603 |
| PRONP | 0.6854 | 0.7821 | 0.7305 | 156 | 0.7405 |
| AUX | 0.7748 | 0.7544 | 0.7644 | 114 | 0.8224 |
| PRON | 0.5877 | 0.6036 | 0.5956 | 111 | 0.6192 |
| VPC | 0.4937 | 0.4483 | 0.4699 | 87 | 0.1698 |
| NUMOR | 0.7879 | 0.7429 | 0.7647 | 35 | 0.8169 |
| ADJC | 0.7647 | 0.4483 | 0.5652 | 29 | 0.4889 |
| VC | 0.6000 | 0.2609 | 0.3636 | 23 | 0.3529 |
| UNC | 0.2000 | 0.2222 | 0.2105 | 18 | 0.0000 |
| NUMPC | 0.5000 | 0.2000 | 0.2857 | 10 | 0.1667 |
| ADJPC | 0.0000 | 0.0000 | 0.0000 | 9 | 0.0000 |
| PRONPC | 0.0000 | 0.0000 | 0.0000 | 8 | 0.0000 |
| PRONC | 0.0000 | 0.0000 | 0.0000 | 5 | 0.0000 |
| NUMC | 0.0000 | 0.0000 | 0.0000 | 3 | 0.0000 |

## Five most frequent confusions

| gold | predicted | count | share_of_gold_row |
|---|---|---|---|
| N | NP | 181 | 0.0242 |
| VP | NP | 173 | 0.1045 |
| NP | VP | 166 | 0.0473 |
| VP | VREL | 166 | 0.1003 |
| N | ADJ | 127 | 0.0170 |

## Twenty most frequent confusions

| gold | predicted | count | share_of_gold_row |
|---|---|---|---|
| N | NP | 181 | 0.0242 |
| VP | NP | 173 | 0.1045 |
| NP | VP | 166 | 0.0473 |
| VP | VREL | 166 | 0.1003 |
| N | ADJ | 127 | 0.0170 |
| NP | N | 122 | 0.0348 |
| VREL | VP | 107 | 0.1305 |
| VP | N | 89 | 0.0538 |
| ADJ | N | 81 | 0.0897 |
| V | VP | 79 | 0.0591 |
| V | N | 73 | 0.0546 |
| VN | N | 73 | 0.1267 |
| NP | VREL | 70 | 0.0200 |
| ADJP | NP | 68 | 0.3036 |
| N | VP | 66 | 0.0088 |
| VP | V | 55 | 0.0332 |
| NP | NPC | 51 | 0.0145 |
| NP | ADJP | 47 | 0.0134 |
| VREL | NP | 47 | 0.0573 |
| N | NUMCR | 42 | 0.0056 |
