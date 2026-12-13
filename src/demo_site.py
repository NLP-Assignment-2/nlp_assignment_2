import json
import random

import numpy as np
import pandas as pd

from . import config as C
from .hmm import HMM
from .preprocess import load_split
from .report_page import build

TEMPLATE = C.ROOT / "src" / "demo_site_template.html"
OUT = C.OUT_DIR / "demo_site.html"

TAG_INFO = {
    "N": "noun", "NP": "noun + preposition", "NC": "noun + conjunction",
    "NPC": "noun + preposition + conjunction",
    "V": "verb", "VP": "verb + preposition", "VC": "verb + conjunction",
    "VPC": "verb + preposition + conjunction", "VN": "verbal noun (infinitive)",
    "VREL": "relative verb", "AUX": "auxiliary verb",
    "ADJ": "adjective", "ADJP": "adjective + preposition", "ADJC": "adjective + conjunction",
    "ADJPC": "adjective + preposition + conjunction", "ADV": "adverb",
    "NUMCR": "cardinal number", "NUMOR": "ordinal number", "NUMP": "number + preposition",
    "NUMC": "number + conjunction", "NUMPC": "number + preposition + conjunction",
    "PRON": "pronoun", "PRONP": "pronoun + preposition", "PRONC": "pronoun + conjunction",
    "PRONPC": "pronoun + preposition + conjunction",
    "PREP": "preposition", "PREPC": "preposition + conjunction", "CONJ": "conjunction",
    "INT": "interjection", "PUNC": "punctuation", "UNC": "unclassified",
}


def model_export(m: HMM):
    B_c = m.counts["B"]
    em = [[] for _ in m.columns]
    for t, j in zip(*np.nonzero(B_c)):
        em[j].append([int(t), int(B_c[t, j])])
    return {
        "tags": m.tags, "alpha": m.alpha, "k": m.k, "unk_mode": m.unk_mode, "norm": m.norm,
        "columns": m.columns, "n_vocab": len(m.vocab), "em": em,
        "pi": [int(x) for x in m.counts["pi"]],
        "A": [[int(x) for x in row] for row in m.counts["A"]],
        "Btot": [int(x) for x in B_c.sum(axis=1)],
        "sent_end": sorted(C.SENT_END),
    }


def test_examples(n=24):
    test = load_split("test")
    pool = [s for s in test if 6 <= len(s["words"]) <= 14 and s["words"][-1] == "።"
            and not any(" " in w for w in s["words"])]
    rng = random.Random(C.SEED)
    return [{"id": s["id"], "words": s["words"], "tags": s["tags"]} for s in rng.sample(pool, min(n, len(pool)))]


def build_site():
    D = build()
    m = HMM.load(C.MODEL_DIR)
    D["model"] = model_export(m)
    D["tag_info"] = TAG_INFO
    D["examples"] = test_examples()
    D["demo_sentences"] = [l.strip() for l in (C.ROOT / "data" / "demo_sentences.txt")
                           .read_text(encoding="utf-8").splitlines() if l.strip()]
    D["A_prob"] = [[round(float(v), 4) for v in row] for row in m.A]
    top = pd.read_csv(C.MODEL_DIR / "B_top_words.csv")
    D["B_top"] = {t: [[w, int(c), round(float(b), 4)] for w, c, b in
                      g.sort_values("rank")[["word", "count", "B"]].head(8).itertuples(index=False)]
                  for t, g in top.groupby("tag")}
    return D


def main():
    D = build_site()
    data = json.dumps(D, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = TEMPLATE.read_text(encoding="utf-8").replace("__DATA__", data)
    OUT.write_text(html, encoding="utf-8")
    print("wrote", OUT, f"({len(html) / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
