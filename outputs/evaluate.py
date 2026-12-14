import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from . import config as C
from .baseline import MostFrequentTag
from .hmm import HMM
from .metrics import confusion, evaluate, flat
from .preprocess import load_split
from .report_utils import to_md, write_tsv


def main():
    train, test = load_split("train"), load_split("test")
    model = HMM.load(C.MODEL_DIR)
    base = MostFrequentTag().fit(train)
    train_words = {w for s in train for w in s["words"]}

    rows = []
    for s in test:
        pred, unk = model.tag(s["words"])
        bpred = base.tag(s["words"])
        for i, (w, g, p, u, b) in enumerate(zip(s["words"], s["tags"], pred, unk, bpred)):
            rows.append({"sent_id": s["id"], "position": i, "word": w, "gold": g, "hmm": p,
                         "baseline": b, "unk": u, "oov": w not in train_words})
    df = pd.DataFrame(rows)
    write_tsv(df, C.OUT_DIR / "test_predictions.tsv")

    labels = sorted(set(df.gold))
    hmm = evaluate(df.gold, df.hmm, labels)
    bl = evaluate(df.gold, df.baseline, labels)

    def acc(mask, col="hmm"):
        sub = df[mask]
        return float((sub.gold == sub[col]).mean()), int(len(sub))

    known = acc(~df.unk); unknown = acc(df.unk)
    b_known = acc(~df.oov, "baseline"); b_unknown = acc(df.oov, "baseline")

    comp = pd.DataFrame({
        "system": ["Most-frequent-tag baseline", "HMM + Viterbi"],
        "accuracy": [bl["accuracy"], hmm["accuracy"]],
        "macro_F1": [bl["macro_f1"], hmm["macro_f1"]],
        "weighted_F1": [bl["weighted_f1"], hmm["weighted_f1"]],
        "acc_known": [b_known[0], known[0]],
        "acc_unknown": [b_unknown[0], unknown[0]],
    })

    per_tag = hmm["per_tag"].copy()
    per_tag["baseline_f1"] = bl["per_tag"]["f1"]
    per_tag = per_tag.sort_values("support", ascending=False)
    per_tag.to_csv(C.OUT_DIR / "test_per_tag.csv", float_format="%.4f")

    cm, cm_norm, top = confusion(list(df.gold), list(df.hmm), labels)
    cm.to_csv(C.OUT_DIR / "test_confusion_counts.csv")
    cm_norm.to_csv(C.OUT_DIR / "test_confusion_rownorm.csv", float_format="%.4f")
    plt.figure(figsize=(14, 12))
    sns.heatmap(cm_norm, cmap="Blues", vmin=0, vmax=1, square=True, xticklabels=True,
                yticklabels=True, cbar_kws={"label": "share of gold tag"})
    plt.xlabel("predicted tag"); plt.ylabel("gold tag")
    plt.title("WIC test set: row-normalised confusion matrix (HMM)")
    plt.tight_layout(); plt.savefig(C.FIG_DIR / "test_confusion_matrix.png", dpi=150); plt.close()

    settings = json.load(open(C.MODEL_DIR / "best_settings.json"))
    unk_share = float(df.unk.mean())
    with open(C.OUT_DIR / "test_results.md", "w", encoding="utf-8") as f:
        f.write("# WIC test-set evaluation\n\n")
        f.write(f"Model settings (chosen on validation): {settings}\n\n")
        f.write(f"Test tokens: {len(df)}; mapped to <UNK>: {int(df.unk.sum())} ({100*unk_share:.2f}%); "
                f"never seen in training (OOV): {int(df.oov.sum())} ({100*df.oov.mean():.2f}%)\n\n")
        f.write("## HMM vs baseline\n\n" + to_md(comp, index=False) + "\n\n")
        f.write("Known/unknown for the HMM = in V vs mapped to <UNK>; for the baseline = seen vs not "
                "seen in training. Macro and weighted F1 are averaged over the "
                f"{len(labels)} tags that occur in the gold test data.\n\n")
        f.write(f"- HMM known-word accuracy: {known[0]:.4f} on {known[1]} tokens\n")
        f.write(f"- HMM unknown-word accuracy: {unknown[0]:.4f} on {unknown[1]} tokens\n\n")
        f.write("## Per-tag precision / recall / F1 (HMM)\n\n" + to_md(per_tag) + "\n\n")
        f.write("## Five most frequent confusions\n\n" + to_md(top.head(5), index=False) + "\n\n")
        f.write("## Twenty most frequent confusions\n\n" + to_md(top.head(20), index=False) + "\n")
    print(comp.to_string(index=False))
    print(f"known acc {known}, unknown acc {unknown}")
    print(top.head(5).to_string(index=False))


if __name__ == "__main__":
    main()
