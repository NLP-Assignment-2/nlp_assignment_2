# Validation results (training set -> validation set)

## Validation accuracy for each alpha and k (single <UNK>, no normalisation)

| alpha | k=1 | k=2 |
|---|---|---|
| 1.0000 | 0.7732 | 0.7672 |
| 0.1000 | 0.8012 | 0.7864 |
| 0.0100 | 0.8039 | 0.7881 |
| 0.0010 | 0.8035 | 0.7881 |

## Full grid

| norm | unk_mode | k | alpha | val_accuracy | val_macro_f1 | vocab_size | unk_symbols |
|---|---|---|---|---|---|---|---|
| none | classes | 1 | 0.0100 | 0.8508 | 0.6044 | 12240 | 274 |
| homophone | classes | 1 | 0.0010 | 0.8508 | 0.6231 | 12219 | 273 |
| homophone | classes | 1 | 0.0100 | 0.8508 | 0.6043 | 12219 | 273 |
| none | classes | 1 | 0.0010 | 0.8504 | 0.6230 | 12240 | 274 |
| none | classes | 1 | 0.1000 | 0.8489 | 0.5713 | 12240 | 274 |
| homophone | classes | 1 | 0.1000 | 0.8488 | 0.5713 | 12219 | 273 |
| none | classes | 2 | 0.0010 | 0.8478 | 0.6278 | 7938 | 373 |
| homophone | classes | 2 | 0.0010 | 0.8477 | 0.6277 | 7928 | 371 |
| homophone | classes | 2 | 0.0100 | 0.8476 | 0.6049 | 7928 | 371 |
| none | classes | 2 | 0.0100 | 0.8471 | 0.6046 | 7938 | 373 |
| none | classes | 2 | 0.1000 | 0.8467 | 0.5790 | 7938 | 373 |
| homophone | classes | 2 | 0.1000 | 0.8466 | 0.5789 | 7928 | 371 |
| none | classes | 2 | 1.0000 | 0.8259 | 0.5004 | 7938 | 373 |
| homophone | classes | 2 | 1.0000 | 0.8258 | 0.5024 | 7928 | 371 |
| homophone | classes | 1 | 1.0000 | 0.8176 | 0.4793 | 12219 | 273 |
| none | classes | 1 | 1.0000 | 0.8174 | 0.4792 | 12240 | 274 |
| homophone | single | 1 | 0.0100 | 0.8039 | 0.5675 | 12219 | 1 |
| none | single | 1 | 0.0100 | 0.8039 | 0.5675 | 12240 | 1 |
| homophone | single | 1 | 0.0010 | 0.8036 | 0.5702 | 12219 | 1 |
| none | single | 1 | 0.0010 | 0.8035 | 0.5702 | 12240 | 1 |
| homophone | single | 1 | 0.1000 | 0.8015 | 0.5319 | 12219 | 1 |
| none | single | 1 | 0.1000 | 0.8012 | 0.5317 | 12240 | 1 |
| homophone | single | 2 | 0.0100 | 0.7882 | 0.5479 | 7928 | 1 |
| none | single | 2 | 0.0010 | 0.7881 | 0.5523 | 7938 | 1 |
| none | single | 2 | 0.0100 | 0.7881 | 0.5479 | 7938 | 1 |
| homophone | single | 2 | 0.0010 | 0.7877 | 0.5522 | 7928 | 1 |
| none | single | 2 | 0.1000 | 0.7864 | 0.5246 | 7938 | 1 |
| homophone | single | 2 | 0.1000 | 0.7862 | 0.5244 | 7928 | 1 |
| none | single | 1 | 1.0000 | 0.7732 | 0.4448 | 12240 | 1 |
| homophone | single | 1 | 1.0000 | 0.7732 | 0.4447 | 12219 | 1 |
| none | single | 2 | 1.0000 | 0.7672 | 0.4494 | 7938 | 1 |
| homophone | single | 2 | 1.0000 | 0.7671 | 0.4494 | 7928 | 1 |

**Selected:** {'alpha': 0.001, 'k': 1, 'unk_mode': 'classes', 'norm': 'homophone'}

Selection rule: highest validation accuracy, then macro F1; on an exact tie, homophone folding is preferred because it maps other spellings onto WIC's convention.
