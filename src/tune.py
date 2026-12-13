import itertools
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from . import config as C
from .hmm import HMM
from .metrics import evaluate, flat
from .preprocess import load_split
from .report_utils import to_md


def score(model, sents):
    pred = [model.tag(s["words"])[0] for s in sents]
    return evaluate(flat(s["tags"] for s in sents), flat(pred))


def grid_search(train, val):
    rows = []
    for norm, unk_mode, k, alpha in itertools.product(C.NORMALISATIONS, C.UNK_MODES, C.KS, C.ALPHAS):
        m = HMM(alpha=alpha, k=k, unk_mode=unk_mode, norm=norm).fit(train)
        r = score(m, val)
        rows.append({"norm": norm, "unk_mode": unk_mode, "k": k, "alpha": alpha,
                     "val_accuracy": r["accuracy"], "val_macro_f1": r["macro_f1"],
                     "vocab_size": len(m.vocab), "unk_symbols": len(m.unk_index)})
        print(f"norm={norm:9s} unk={unk_mode:7s} k={k} alpha={alpha:<6} "
              f"acc={r['accuracy']:.4f} macroF1={r['macro_f1']:.4f}")
    return pd.DataFrame(rows)


def export_parameters(m: HMM):
    pi = pd.DataFrame({"tag": m.tags, "count": m.counts["pi"].astype(int), "pi": m.pi,
                       "log_pi": m.log_pi}).sort_values("pi", ascending=False)
    pi.to_csv(C.MODEL_DIR / "pi.csv", index=False)

    A = pd.DataFrame(m.A, index=m.tags, columns=m.tags)
    A.index.name = "prev_tag \\ next_tag"
    A.to_csv(C.MODEL_DIR / "A_transition.csv", float_format="%.6f")
    pd.DataFrame(m.counts["A"].astype(int), index=m.tags, columns=m.tags).to_csv(
        C.MODEL_DIR / "A_transition_counts.csv")

    plt.figure(figsize=(14, 12))
    sns.heatmap(A, cmap="viridis", square=True, cbar_kws={"label": "P(t | t')"},
                xticklabels=True, yticklabels=True)
    plt.xlabel("next tag t"); plt.ylabel("previous tag t'")
    plt.title(f"Transition matrix A (add-{m.alpha} smoothed)")
    plt.tight_layout(); plt.savefig(C.FIG_DIR / "A_heatmap.png", dpi=150); plt.close()

    B = pd.DataFrame(m.B.T, index=m.columns, columns=m.tags)
    B.index.name = "word"
    B.to_csv(C.MODEL_DIR / "B_emission_full.csv.gz", float_format="%.3e", compression="gzip")

    rows = []
    for ti, t in enumerate(m.tags):
        order = np.argsort(-m.counts["B"][ti])[:10]
        for rank, j in enumerate(order, 1):
            if m.counts["B"][ti, j] == 0:
                break
            rows.append({"tag": t, "rank": rank, "word": m.columns[j],
                         "count": int(m.counts["B"][ti, j]), "B": m.B[ti, j]})
    pd.DataFrame(rows).to_csv(C.MODEL_DIR / "B_top_words.csv", index=False, encoding="utf-8")

    with open(C.MODEL_DIR / "vocabulary.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(m.columns))


def main():
    train, val = load_split("train"), load_split("val")
    grid = grid_search(train, val)
    grid.to_csv(C.OUT_DIR / "validation_grid.csv", index=False)

    grid["_acc"] = grid.val_accuracy.round(6)
    grid["_f1"] = grid.val_macro_f1.round(6)
    grid["_norm"] = (grid.norm == "homophone").astype(int)
    best = grid.sort_values(["_acc", "_f1", "_norm"], ascending=False).iloc[0]
    grid = grid.drop(columns=["_acc", "_f1", "_norm"])
    settings = {"alpha": float(best.alpha), "k": int(best.k), "unk_mode": best.unk_mode,
                "norm": best.norm}
    json.dump(settings, open(C.MODEL_DIR / "best_settings.json", "w"), indent=2)

    spec = grid[(grid.unk_mode == "single") & (grid.norm == "none")]
    pivot = spec.pivot(index="alpha", columns="k", values="val_accuracy").sort_index(ascending=False)
    pivot.columns = [f"k={c}" for c in pivot.columns]
    with open(C.OUT_DIR / "validation_grid.md", "w", encoding="utf-8") as f:
        f.write("# Validation results (training set -> validation set)\n\n")
        f.write("## Validation accuracy for each alpha and k (single <UNK>, no normalisation)\n\n")
        f.write(to_md(pivot) + "\n\n## Full grid\n\n")
        f.write(to_md(grid.sort_values("val_accuracy", ascending=False), index=False) + "\n\n")
        f.write(f"**Selected:** {settings}\n\n")
        f.write("Selection rule: highest validation accuracy, then macro F1; on an exact tie, "
                "homophone folding is preferred because it maps other spellings onto WIC's "
                "convention.\n")

    model = HMM(**settings).fit(train)
    model.save(C.MODEL_DIR)
    export_parameters(model)
    print("\nselected settings:", settings, "| vocab", len(model.vocab),
          "| <UNK> symbols", len(model.unk_index))


if __name__ == "__main__":
    main()
