import json
import math
import re

import numpy as np
import pandas as pd

from . import config as C
from .hmm import HMM
from .preprocess import load_split
from .tagger import tag_text
from .viterbi import viterbi
from .worked_example import WORKED_SENTENCE, WORKED_TAGS

TEMPLATE = C.ROOT / "src" / "page_template.html"
OUT = C.OUT_DIR / "results_page.html"


def r(x, n=4):
    return None if x is None or (isinstance(x, float) and math.isnan(x)) else round(float(x), n)


def tsv(path):
    return pd.read_csv(path, sep="\t", quoting=3, keep_default_na=False)


def build():
    m = HMM.load(C.MODEL_DIR)
    D = {"settings": m.settings(), "seed": C.SEED, "n_tags": len(m.tags), "vocab": len(m.vocab),
         "n_unk_symbols": len(m.unk_index)}

    cs = pd.read_csv(C.OUT_DIR / "corpus_summary.csv", index_col=0)
    D["corpus"] = [{"subset": k, **{c: int(cs.loc[k, c]) for c in
                    ["articles", "sentences", "tokens", "word_types", "tags"]},
                    "mean_len": r(cs.loc[k, "mean_sent_len"], 1)} for k in cs.index]
    ti = pd.read_csv(C.OUT_DIR / "tag_inventory.csv")
    D["tags"] = [{"tag": t, "count": int(c), "share": r(s, 2)} for t, c, s in ti.itertuples(index=False)]
    log = json.load(open(C.OUT_DIR / "preprocessing_log.json"))["log"]
    D["prep"] = {k: v for k, v in log.items()}

    g = pd.read_csv(C.OUT_DIR / "validation_grid.csv")
    D["grid"] = [{"norm": a, "unk": b, "k": int(k), "alpha": float(al), "acc": r(acc), "f1": r(f1)}
                 for a, b, k, al, acc, f1 in g[["norm", "unk_mode", "k", "alpha", "val_accuracy",
                                                "val_macro_f1"]].itertuples(index=False)]

    p = tsv(C.OUT_DIR / "test_predictions.tsv")
    p["unk"] = p.unk.astype(str) == "True"
    p["oov"] = p.oov.astype(str) == "True"
    pt = pd.read_csv(C.OUT_DIR / "test_per_tag.csv")
    from .metrics import evaluate
    labels = sorted(set(p.gold))
    h, b = evaluate(p.gold, p.hmm, labels), evaluate(p.gold, p.baseline, labels)
    D["test"] = {
        "n": len(p), "unk_share": r(p.unk.mean()), "oov_share": r(p.oov.mean()),
        "hmm": {"acc": r(h["accuracy"]), "macro": r(h["macro_f1"]), "weighted": r(h["weighted_f1"]),
                "known": r((p[~p.unk].gold == p[~p.unk].hmm).mean()),
                "unknown": r((p[p.unk].gold == p[p.unk].hmm).mean())},
        "base": {"acc": r(b["accuracy"]), "macro": r(b["macro_f1"]), "weighted": r(b["weighted_f1"]),
                 "known": r((p[~p.oov].gold == p[~p.oov].baseline).mean()),
                 "unknown": r((p[p.oov].gold == p[p.oov].baseline).mean())},
        "errors": int((p.gold != p.hmm).sum()),
    }
    D["per_tag"] = [{"tag": t, "p": r(pp), "r": r(rr), "f1": r(f), "n": int(n), "bf1": r(bf)}
                    for t, pp, rr, f, n, bf in pt.itertuples(index=False)]
    cm = pd.read_csv(C.OUT_DIR / "test_confusion_rownorm.csv", index_col=0)
    D["conf"] = {"labels": list(cm.index), "m": [[r(v, 3) for v in row] for row in cm.values]}
    cnt = pd.read_csv(C.OUT_DIR / "test_confusion_counts.csv", index_col=0)
    pairs = [(a, bb, int(cnt.loc[a, bb]), r(cm.loc[a, bb], 3)) for a in cnt.index for bb in cnt.columns
             if a != bb and cnt.loc[a, bb] > 0]
    D["top_conf"] = [{"gold": a, "pred": bb, "count": c, "share": s}
                     for a, bb, c, s in sorted(pairs, key=lambda x: -x[2])[:10]]

    words = WORKED_SENTENCE.split()
    em, unk, syms = m.emission_matrix(words)
    path, score, V, BP = viterbi(m.log_pi, m.log_A, em)
    D["worked"] = {"words": words, "gold": WORKED_TAGS.split(), "gloss": "The students started school.",
                   "tags": m.tags, "V": [[r(v, 3) for v in row] for row in V],
                   "bp": BP.tolist(), "path": path, "score": r(score, 3),
                   "pi": {m.tags[t]: r(m.pi[t], 5) for t in path},
                   "steps": [{"word": w, "tag": m.tags[t], "logB": r(em[i, t], 3)}
                             for i, (w, t) in enumerate(zip(words, path))]}

    test = load_split("test")
    by_doc = {}
    for s in test:
        by_doc.setdefault(s["doc"], []).extend(s["words"])
    doc, seq = max(by_doc.items(), key=lambda kv: len(kv[1]))
    em2, _, _ = m.emission_matrix(seq)
    path2, score2, _, _ = viterbi(m.log_pi, m.log_A, em2)
    cols = [m.map_word(w)[0] for w in seq]
    prod = m.pi[path2[0]] * m.B[path2[0], cols[0]]
    lg = math.log(m.pi[path2[0]]) + math.log(m.B[path2[0], cols[0]])
    pts, zero = [[1, r(lg / math.log(10), 2), r(math.log10(prod), 2)]], None
    for i in range(1, len(seq)):
        a, e = m.A[path2[i - 1], path2[i]], m.B[path2[i], cols[i]]
        prod = float(prod * a * e)
        lg += math.log(a) + math.log(e)
        if prod == 0.0 and zero is None:
            zero = i + 1
        pts.append([i + 1, r(lg / math.log(10), 2), r(math.log10(prod), 2) if prod > 0 else None])
    longest = max(test, key=lambda s: len(s["words"]))
    em3, _, _ = m.emission_matrix(longest["words"])
    path3, score3, _, _ = viterbi(m.log_pi, m.log_A, em3)
    c3 = [m.map_word(w)[0] for w in longest["words"]]
    p3 = m.pi[path3[0]] * m.B[path3[0], c3[0]]
    for i in range(1, len(c3)):
        p3 *= m.A[path3[i - 1], path3[i]] * m.B[path3[i], c3[i]]
    D["underflow"] = {"doc": doc, "n": len(seq), "zero_at": zero, "score": r(score2, 2),
                      "points": pts, "sent_n": len(longest["words"]), "sent_prod": f"{float(p3):.2e}",
                      "sent_score": r(score3, 2)}

    gp = tsv(C.GPAC_DIR / "gpac_auto_tagged.tsv")
    train = load_split("train")
    train_words = {w for s in train for w in s["words"]}
    gp["is_unk"] = gp["UNK symbol"] != ""
    wic_dist = pd.Series([t for s in train for t in s["tags"]]).value_counts(normalize=True)
    gp_dist = gp["Predicted tag"].value_counts(normalize=True)
    D["gpac"] = {"sentences": int(gp["Sentence ID"].nunique()), "tokens": len(gp),
                 "unk_rate": r(gp.is_unk.mean()), "oov_rate": r((~gp.Word.isin(train_words)).mean()),
                 "dist": [{"tag": t, "wic": r(wic_dist.get(t, 0) * 100, 2), "gpac": r(gp_dist.get(t, 0) * 100, 2)}
                          for t in wic_dist.index[:14]],
                 "top_unk": [{"word": w, "count": int(c)} for w, c in
                             gp[gp.is_unk].Word.value_counts().head(12).items()]}
    samples = []
    for sid, s in gp.groupby("Sentence ID", sort=True):
        if 6 <= len(s) <= 12 and 1 <= s.is_unk.sum() <= 4:
            samples.append([[w, t, bool(u)] for w, t, u in zip(s.Word, s["Predicted tag"], s.is_unk)])
        if len(samples) == 5:
            break
    D["gpac"]["samples"] = samples
    manual = C.OUT_DIR / "gpac_manual_predictions.tsv"
    if manual.exists() and (C.GPAC_DIR / "gpac_manual_gold.tsv").exists():
        mp = tsv(manual)
        mr = evaluate(mp.gold, mp.predicted)
        D["gpac"]["manual"] = {"acc": r(mr["accuracy"]), "macro": r(mr["macro_f1"]), "n": len(mp)}

    ec = (C.OUT_DIR / "error_candidates.md").read_text(encoding="utf-8")
    D["err_cats"] = [{"name": n.split(". ", 1)[1], "count": int(c), "share": float(s)}
                     for n, c, s in re.findall(r"^\| (\d\. [^|]+?) \| (\d+) \| ([\d.]+) \|$", ec, re.M)]
    am = re.search(r"Accuracy with alpha=1: ([\d.]+); with alpha=([\d.]+): ([\d.]+)\. Tokens fixed by the "
                   r"smaller alpha: (\d+); broken: (\d+)", ec)
    D["alpha_test"] = {"acc1": float(am.group(1)), "alpha": float(am.group(2)), "acc": float(am.group(3)),
                       "fixed": int(am.group(4)), "broken": int(am.group(5))}

    lines = [l.strip() for l in (C.ROOT / "data" / "demo_sentences.txt").read_text(encoding="utf-8").splitlines()
             if l.strip()]
    D["demo"] = [[[w, t, bool(u)] for w, t, u in sent] for l in lines for sent in tag_text(m, l)]
    return D


def main():
    D = build()
    data = json.dumps(D, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = TEMPLATE.read_text(encoding="utf-8").replace("__DATA__", data)
    OUT.write_text(html, encoding="utf-8")
    print("wrote", OUT, f"({len(html) / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
