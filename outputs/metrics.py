import numpy as np
import pandas as pd
from sklearn.metrics import confusion_matrix, precision_recall_fscore_support


def flat(seqs):
    return [x for s in seqs for x in s]


def evaluate(gold, pred, labels=None):
    gold, pred = list(gold), list(pred)
    if labels is None:
        labels = sorted(set(gold))
    acc = float(np.mean([g == p for g, p in zip(gold, pred)])) if gold else float("nan")
    p, r, f, s = precision_recall_fscore_support(gold, pred, labels=labels, zero_division=0)
    per_tag = pd.DataFrame({"precision": p, "recall": r, "f1": f, "support": s}, index=labels)
    per_tag.index.name = "tag"
    macro = float(f.mean())
    weighted = float((f * s).sum() / s.sum())
    return {"accuracy": acc, "macro_f1": macro, "weighted_f1": weighted,
            "n_tokens": len(gold), "per_tag": per_tag}


def confusion(gold, pred, labels):
    cm = confusion_matrix(gold, pred, labels=labels)
    cm_df = pd.DataFrame(cm, index=labels, columns=labels)
    row = cm.sum(axis=1, keepdims=True)
    norm = pd.DataFrame(np.divide(cm, row, out=np.zeros_like(cm, dtype=float), where=row > 0),
                        index=labels, columns=labels)
    pairs = [(labels[i], labels[j], int(cm[i, j]), float(norm.iloc[i, j]))
             for i in range(len(labels)) for j in range(len(labels)) if i != j and cm[i, j] > 0]
    top = pd.DataFrame(sorted(pairs, key=lambda x: -x[2]),
                       columns=["gold", "predicted", "count", "share_of_gold_row"])
    return cm_df, norm, top
