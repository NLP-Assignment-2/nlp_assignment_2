import re
from collections import Counter

import numpy as np
import pandas as pd

from . import config as C
from .hmm import HMM
from .metrics import evaluate
from .preprocess import load_split
from .report_utils import to_md, write_tsv
from .text_utils import split_sentences, tokenise

ETH = re.compile(r"[ሀ-፿]")
LATIN = re.compile(r"[A-Za-z]")

AUTO_FILE = C.GPAC_DIR / "gpac_auto_tagged.tsv"
SENT_FILE = C.GPAC_DIR / "gpac_sentences.tsv"
TEMPLATE = C.GPAC_DIR / "gpac_manual_annotation_template.tsv"
GOLD = C.GPAC_DIR / "gpac_manual_gold.tsv"
GOLD2 = C.GPAC_DIR / "gpac_manual_gold_annotator2.tsv"


def extract_sentences():
    wic = {tuple(s["words"]) for sp in ("train", "val", "test") for s in load_split(sp)}
    rng = np.random.default_rng(C.SEED)
    chunks = sorted(C.GPAC_CHUNK_DIR.glob("chunk*.txt"))
    per_chunk = int(np.ceil(C.GPAC_N_APPLICATION / len(chunks)))
    seen, picked, stats = set(), [], Counter()
    for ch in chunks:
        text = ch.read_bytes().decode("utf-8", errors="ignore")
        sents = split_sentences(tokenise(text), ends=tuple(C.SENT_END))[1:-1]
        stats["segmented"] += len(sents)
        ok = []
        for s in sents:
            key = tuple(s)
            if not (C.GPAC_MIN_LEN <= len(s) <= C.GPAC_MAX_LEN):
                stats["rejected_length"] += 1
            elif s[-1] not in C.SENT_END:
                stats["rejected_no_final_punct"] += 1
            elif any(LATIN.search(w) for w in s):
                stats["rejected_latin"] += 1
            elif np.mean([bool(ETH.search(w)) for w in s]) < 0.7:
                stats["rejected_non_ethiopic"] += 1
            elif key in seen:
                stats["rejected_duplicate"] += 1
            elif key in wic:
                stats["rejected_in_wic"] += 1
            else:
                seen.add(key)
                ok.append(s)
        stats["eligible"] += len(ok)
        idx = sorted(rng.choice(len(ok), min(per_chunk, len(ok)), replace=False))
        picked += [(ch.stem, ok[i]) for i in idx]
    return picked[:C.GPAC_N_APPLICATION], stats


def application(model, train_words):
    picked, stats = extract_sentences()
    sent_rows, tok_rows = [], []
    for sid, (chunk, words) in enumerate(picked, 1):
        tags, unk = model.tag(words)
        syms = model.emission_matrix(words)[2]
        sent_rows.append({"sent_id": sid, "source_slice": chunk, "n_tokens": len(words),
                          "text": " ".join(words)})
        for w, t, u, sym in zip(words, tags, unk, syms):
            tok_rows.append({"sent_id": sid, "word": w, "predicted_tag": t,
                             "unk": sym if u else "", "oov_raw": w not in train_words})
    write_tsv(pd.DataFrame(sent_rows), SENT_FILE)
    tok = pd.DataFrame(tok_rows)
    write_tsv(tok[["sent_id", "word", "predicted_tag", "unk"]].rename(columns={
        "sent_id": "Sentence ID", "word": "Word", "predicted_tag": "Predicted tag",
        "unk": "UNK symbol"}), AUTO_FILE)
    return pd.DataFrame(sent_rows), tok, stats


def write_template(sents, n=C.GPAC_N_MANUAL):
    if TEMPLATE.exists():
        return pd.read_csv(TEMPLATE, sep="\t", quoting=3, keep_default_na=False)
    rng = np.random.default_rng(C.SEED + 1)
    cand = sents[(sents.n_tokens >= 5) & (sents.n_tokens <= 20)]
    ids = sorted(rng.choice(cand.sent_id.values, n, replace=False))
    rows = []
    for sid in ids:
        for i, w in enumerate(sents.loc[sents.sent_id == sid, "text"].iloc[0].split(" ")):
            rows.append({"sent_id": sid, "token_idx": i, "word": w, "gold_tag": ""})
    df = pd.DataFrame(rows)
    write_tsv(df, TEMPLATE)
    return df


def _read_gold(path):
    g = pd.read_csv(path, sep="\t", quoting=3, dtype=str, keep_default_na=False)
    g["sent_id"] = g.sent_id.astype(int)
    g["token_idx"] = g.token_idx.astype(int)
    g["gold_tag"] = g.gold_tag.str.strip()
    return g


def manual_evaluation(model, tok, out):
    if not GOLD.exists():
        out.append("## Evaluation on the manual sample\n\n**Not run yet:** fill in "
                   f"`{TEMPLATE.relative_to(C.ROOT)}` and save it as "
                   f"`{GOLD.relative_to(C.ROOT)}`, then rerun.\n")
        return None
    gold = _read_gold(GOLD)
    missing = gold[gold.gold_tag.str.strip() == ""]
    if len(missing):
        out.append(f"## Evaluation on the manual sample\n\n**Incomplete:** {len(missing)} tokens "
                   "have no gold tag.\n")
        return None
    bad = sorted(set(gold.gold_tag) - set(model.tags))
    pred_rows = []
    for sid, g in gold.groupby("sent_id", sort=True):
        words = list(g.sort_values("token_idx").word)
        tags, unk = model.tag(words)
        pred_rows += [{"sent_id": sid, "word": w, "gold": gt, "predicted": t, "unk": u}
                      for w, gt, t, u in zip(words, g.sort_values("token_idx").gold_tag, tags, unk)]
    df = pd.DataFrame(pred_rows)
    write_tsv(df, C.OUT_DIR / "gpac_manual_predictions.tsv")
    r = evaluate(df.gold, df.predicted)
    out.append("## Evaluation on the manual sample (gold = our annotation)\n\n")
    out.append(f"Sentences: {df.sent_id.nunique()}, tokens: {len(df)}\n\n")
    if bad:
        out.append(f"Warning: gold tags not in the WIC tagset: {bad}\n\n")
    out.append(f"- Accuracy: **{r['accuracy']:.4f}**\n- Macro F1: **{r['macro_f1']:.4f}**\n"
               f"- Weighted F1: {r['weighted_f1']:.4f}\n"
               f"- Accuracy on known words: {(df[~df.unk].gold == df[~df.unk].predicted).mean():.4f} "
               f"({(~df.unk).sum()} tokens)\n"
               f"- Accuracy on <UNK> words: {(df[df.unk].gold == df[df.unk].predicted).mean():.4f} "
               f"({df.unk.sum()} tokens)\n\n")
    out.append(to_md(r["per_tag"]) + "\n\n")
    if GOLD2.exists():
        from sklearn.metrics import cohen_kappa_score
        g2 = _read_gold(GOLD2)
        m = gold.merge(g2, on=["sent_id", "token_idx"], suffixes=("_a", "_b"))
        agree = (m.gold_tag_a == m.gold_tag_b).mean()
        kappa = cohen_kappa_score(m.gold_tag_a, m.gold_tag_b)
        out.append(f"### Inter-annotator agreement\n\nTokens double-annotated: {len(m)}; raw "
                   f"agreement {agree:.4f}; Cohen's kappa {kappa:.4f}\n")
    return r


def main():
    model = HMM.load(C.MODEL_DIR)
    train = load_split("train")
    train_words = {w for s in train for w in s["words"]}
    sents, tok, stats = application(model, train_words)
    template = write_template(sents)

    out = ["# GPAC\n\n## Part A - Application (automatic tagging, no gold standard)\n\n"]
    out.append("Selection: five 2 MB byte-range slices of GPAC.txt (at 10/30/50/70/90% of the "
               "file); Task 1 tokenisation; '፡፡' normalised to '።'; segmentation at ። ! ? ፧. "
               "Filtering counts:\n\n")
    out.append(to_md(pd.DataFrame(sorted(stats.items()), columns=["step", "count"]), index=False) + "\n\n")
    n_unk = (tok.unk != "").sum()
    out.append(f"Tagged: {len(sents)} sentences, {len(tok)} tokens -> `{AUTO_FILE.relative_to(C.ROOT)}`\n\n")
    out.append(f"- Tokens mapped to <UNK> by the model: **{n_unk} ({100 * n_unk / len(tok):.2f}%)**\n")
    out.append(f"- Tokens whose exact form never occurs in WIC training: {tok.oov_raw.sum()} "
               f"({100 * tok.oov_raw.mean():.2f}%)\n")
    out.append(f"- Sentences with at least one <UNK>: {tok[tok.unk != ''].sent_id.nunique()} of {len(sents)}\n\n")

    unk_words = Counter(tok.loc[tok.unk != "", "word"])
    out.append("### Most frequent unknown words\n\n" + to_md(pd.DataFrame(
        [(w, c, tok.loc[tok.word == w, "unk"].iloc[0], tok.loc[tok.word == w, "predicted_tag"].mode()[0])
         for w, c in unk_words.most_common(25)],
        columns=["word", "count", "<UNK> symbol", "predicted tag"]), index=False) + "\n\n")
    sym = Counter(tok.loc[tok.unk != "", "unk"])
    out.append("### Most used <UNK> symbols\n\n" + to_md(pd.DataFrame(sym.most_common(15),
               columns=["symbol", "count"]), index=False) + "\n\n")

    wic_dist = pd.Series(Counter(t for s in train for t in s["tags"]), name="WIC train %")
    gp_dist = tok.predicted_tag.value_counts().rename("GPAC predicted %")
    dist = pd.concat([wic_dist / wic_dist.sum() * 100, gp_dist / gp_dist.sum() * 100], axis=1).fillna(0)
    out.append("### Predicted tag distribution vs WIC training distribution\n\n"
               + to_md(dist.sort_values("WIC train %", ascending=False), floatfmt="{:.2f}") + "\n\n")

    out.append("## Part B - Evaluation (manual sample)\n\n"
               f"Template: `{TEMPLATE.relative_to(C.ROOT)}` ({template.sent_id.nunique()} sentences, "
               f"{len(template)} tokens, drawn at random with seed {C.SEED + 1} from the application "
               "sentences of 5-20 tokens; predictions are not shown in it).\n\n")
    manual_evaluation(model, tok, out)
    (C.OUT_DIR / "gpac_report.md").write_text("".join(out), encoding="utf-8")
    print(f"GPAC: {len(sents)} sentences, {len(tok)} tokens, <UNK> {100 * n_unk / len(tok):.2f}%")
    print(stats)


if __name__ == "__main__":
    main()
