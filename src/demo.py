import pandas as pd

from . import config as C
from .hmm import HMM
from .preprocess import load_split
from .report_utils import to_md
from .tagger import tag_text


def main():
    model = HMM.load(C.MODEL_DIR)
    wic = {" ".join(s["words"]) for sp in ("train", "val", "test") for s in load_split(sp)}
    lines = [l.strip() for l in (C.ROOT / "data" / "demo_sentences.txt").read_text(encoding="utf-8").splitlines()
             if l.strip()]
    out = ["# Tagger demonstration on sentences not in WIC\n\n",
           "Command: `python -m src.tagger \"<sentence>\"` (same output as below).\n\n"]
    for i, line in enumerate(lines, 1):
        for sent in tag_text(model, line):
            text = " ".join(w for w, _, _ in sent)
            assert text not in wic, f"demo sentence {i} occurs in WIC"
            df = pd.DataFrame(sent, columns=["word", "predicted tag", "<UNK> symbol"])
            out.append(f"## {i}. {line}\n\nIn WIC: no\n\n" + to_md(df, index=False) + "\n\n")
    (C.OUT_DIR / "tagger_demo.md").write_text("".join(out), encoding="utf-8")
    print("".join(out))


if __name__ == "__main__":
    main()
