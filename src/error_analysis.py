from collections import Counter, defaultdict

import pandas as pd

from . import config as C
from .hmm import HMM
from .preprocess import load_split
from .report_utils import to_md

N_EXAMPLES = 6


def context(sent_df, pos, col="hmm"):
    parts = []
    for _, r in sent_df.iterrows():
        tok = f"{r.word}/{r[col]}"
        if r.position == pos:
            tok = f"**[{r.word} gold={r.gold} pred={r[col]}]**"
        parts.append(tok)
    return " ".join(parts)


def main():
    model = HMM.load(C.MODEL_DIR)
    train = load_split("train")
    df = pd.read_csv(C.OUT_DIR / "test_predictions.tsv", sep="\t", quoting=3,
                     dtype={"word": str}, keep_default_na=False)
    df["unk"] = df.unk.astype(str) == "True"
    word_tags = defaultdict(Counter)
    for s in train:
        for w, t in zip(s["words"], s["tags"]):
            word_tags[model.key(w)][t] += 1
    tag_freq = Counter(t for s in train for t in s["tags"])
    df["n_train_tags"] = df.word.map(lambda w: len(word_tags.get(model.key(w), {})))
    df["err"] = df.gold != df.hmm
    df["prev_gold"] = df.groupby("sent_id").gold.shift(1).fillna("<S>")
    df["prev_pred"] = df.groupby("sent_id").hmm.shift(1).fillna("<S>")
    sents = {sid: g for sid, g in df.groupby("sent_id")}

    cats = {
        "1. Ambiguous known word (seen with >= 2 tags in training)":
            df.err & ~df.unk & (df.n_train_tags >= 2),
        "2. Unknown word (mapped to <UNK>)": df.err & df.unk,
        "4. Rare gold tag (< 300 training tokens)":
            df.err & df.gold.map(lambda t: tag_freq.get(t, 0) < 300),
        "5. First-order limit (previous tag predicted correctly, known word, error)":
            df.err & ~df.unk & (df.prev_gold == df.prev_pred) & (df.prev_gold != "<S>"),
        "6. Tokenisation: multi-word or punctuation-glued token":
            df.err & (df.word.str.contains(" ") | (df.gold == "PUNC") & ~df.word.str.fullmatch(r"[።፣፤\"!?/\-.$]+")),
    }
    out = ["# Error candidates (WIC test set and GPAC)\n\n",
           f"Test errors: {int(df.err.sum())} of {len(df)} tokens "
           f"({100 * df.err.mean():.2f}%).\n\n"]
    summary = []
    for name, mask in cats.items():
        sub = df[mask]
        summary.append((name, int(mask.sum()), 100 * mask.sum() / df.err.sum()))
        out.append(f"## {name}\n\nErrors: {int(mask.sum())}\n\n")
        top = Counter(zip(sub.gold, sub.hmm)).most_common(5)
        out.append("Most common (gold -> predicted): " + ", ".join(f"{g}->{p} ({c})" for (g, p), c in top) + "\n\n")
        for _, r in sub.sample(min(N_EXAMPLES, len(sub)), random_state=C.SEED).iterrows():
            tr = dict(word_tags.get(model.key(r.word), {}))
            out.append(f"- sent {r.sent_id}: {context(sents[r.sent_id], r.position)}  \n"
                       f"  training tags of this word: {tr if tr else 'none (unknown)'}\n")
        out.append("\n")

    s = model.settings()
    alt = HMM(alpha=1.0, k=s["k"], unk_mode=s["unk_mode"], norm=s["norm"]).fit(train)
    test = load_split("test")
    alt_pred = [t for x in test for t in alt.tag(x["words"])[0]]
    df["alpha1"] = alt_pred
    fixed = df[(df.alpha1 != df.gold) & (df.hmm == df.gold)]
    broken = df[(df.alpha1 == df.gold) & (df.hmm != df.gold)]
    out.append(f"## 7. Smoothing: alpha = 1 vs alpha = {model.alpha}\n\n"
               f"Accuracy with alpha=1: {(df.alpha1 == df.gold).mean():.4f}; with alpha={model.alpha}: "
               f"{(df.hmm == df.gold).mean():.4f}. Tokens fixed by the smaller alpha: {len(fixed)}; "
               f"broken: {len(broken)}.\n\n")
    out.append("Most common alpha=1 errors fixed (gold -> alpha=1 prediction): " +
               ", ".join(f"{g}->{p} ({c})" for (g, p), c in Counter(zip(fixed.gold, fixed.alpha1)).most_common(6)) + "\n\n")
    out.append(f"Unknown-word share among fixed tokens: {fixed.unk.mean():.2%}\n\n")
    for _, r in fixed.sample(min(N_EXAMPLES, len(fixed)), random_state=C.SEED).iterrows():
        out.append(f"- sent {r.sent_id}: {context(sents[r.sent_id].assign(alpha1=df.loc[sents[r.sent_id].index, 'alpha1']), r.position, 'alpha1')} "
                   f"(alpha={model.alpha} predicts {r.hmm})\n")
    out.append("\n")

    gp = pd.read_csv(C.GPAC_DIR / "gpac_auto_tagged.tsv", sep="\t", quoting=3, keep_default_na=False)
    gp_unk = (gp["UNK symbol"] != "").mean()
    out.append("## 3. Domain shift: WIC news -> GPAC\n\n"
               f"<UNK> rate: WIC test {df.unk.mean():.2%} vs GPAC {gp_unk:.2%}.\n\n"
               "Predicted-tag sequences in GPAC sentences with many unknown words (inspect by hand):\n\n")
    rate = gp.groupby("Sentence ID")["UNK symbol"].apply(lambda x: (x != "").mean())
    for sid in rate.sort_values(ascending=False).index[:8]:
        g = gp[gp["Sentence ID"] == sid]
        out.append(f"- GPAC {sid}: " + " ".join(
            f"{w}/{t}{'*' if u else ''}" for w, t, u in zip(g.Word, g["Predicted tag"], g["UNK symbol"])) + "\n")
    out.append("\n(* = unknown word)\n\n## Summary\n\n" + to_md(pd.DataFrame(
        summary, columns=["category", "errors", "% of all test errors"]), index=False, floatfmt="{:.1f}")
        + "\n\nCategories overlap, so the shares do not sum to 100%.\n")
    (C.OUT_DIR / "error_candidates.md").write_text("".join(out), encoding="utf-8")
    print(to_md(pd.DataFrame(summary, columns=["category", "errors", "%"]), index=False, floatfmt="{:.1f}"))
    print(f"alpha=1 acc {(df.alpha1 == df.gold).mean():.4f}, fixed {len(fixed)}, broken {len(broken)}")


if __name__ == "__main__":
    main()
