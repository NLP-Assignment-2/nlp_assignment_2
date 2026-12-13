import gzip
import json
import re
from collections import Counter, defaultdict

import numpy as np

from . import config as C
from .report_utils import to_md
from .text_utils import clean_chars, is_punct

ETH_PUNCT_ONLY = set("።፣፤፥፦፧!?\"“”«»")
DIGIT_RE = re.compile(r"^[\d.,/:]*\d[\d.,/:]*$")


def parse_wic(path=C.WIC_RAW):
    log = Counter()
    examples = defaultdict(list)

    def note(key, example):
        log[key] += 1
        if len(examples[key]) < 5:
            examples[key].append(example)

    raw = gzip.open(path, "rb").read()
    text = raw.decode("utf-8", errors="replace")
    log["invalid_utf8_bytes_replaced"] = text.count("�")
    lines = text.split("\n")
    log["raw_lines"] = len(lines)

    docs, cur_doc, cur_sents, cur = [], None, [], []

    def flush_sentence():
        nonlocal cur
        if cur:
            cur_sents.append(cur)
        cur = []

    def flush_doc():
        nonlocal cur_sents
        flush_sentence()
        if cur_doc is not None:
            docs.append((cur_doc, cur_sents))
        cur_sents = []

    for line in lines:
        if line.startswith("<"):
            log["markup_lines"] += 1
            m = re.match(r'<doc id="([^"]+)"', line)
            if m:
                flush_doc()
                cur_doc = m.group(1)
            else:
                flush_sentence()
            continue
        if line.strip() == "":
            log["blank_lines_skipped"] += 1
            continue

        cols = line.split("\t")
        if len(cols) == 3:
            word, tag = cols[0], cols[1].strip()
        elif len(cols) == 2:
            word = cols[0]
            if word.strip() in ETH_PUNCT_ONLY:
                tag = "PUNC"
            elif DIGIT_RE.match(word.replace(" ", "")):
                tag = "NUMCR"
            else:
                note("dropped_missing_tag", line)
                continue
            note(f"fixed_missing_tag_to_{tag}", line)
        else:
            note("dropped_bad_column_count", line)
            continue

        cleaned = clean_chars(word)
        cleaned = re.sub(r"\s+", " ", cleaned).strip()
        if cleaned != word:
            note("word_control_or_space_chars_cleaned", f"{word!r}->{cleaned!r}")
        word = cleaned
        if word == "":
            note(f"dropped_empty_token_tag_{tag}", line)
            continue
        if word == "፡":
            note("dropped_wordspace_token", line)
            continue
        if not tag:
            note("dropped_empty_tag", line)
            continue

        if all(c in ETH_PUNCT_ONLY for c in word) and tag != "PUNC":
            note(f"tag_fix_punct_{tag}_to_PUNC", f"{word}\t{tag}")
            tag = "PUNC"
        elif DIGIT_RE.match(word) and tag == "PUNC":
            note("tag_fix_digit_PUNC_to_NUMCR", f"{word}\t{tag}")
            tag = "NUMCR"

        if " " in word:
            note("kept_multiword_token", f"{word}\t{tag}")
        if tag == "PUNC" and not is_punct(word):
            note("kept_PUNC_tag_on_non_punct_token", f"{word}\t{tag}")

        cur.append((word, tag))
        if word in C.SENT_END:
            flush_sentence()

    flush_doc()
    return docs, log, examples


def split_docs(doc_ids, seed=C.SEED, shares=C.SPLIT_SHARES):
    rng = np.random.default_rng(seed)
    order = rng.permutation(len(doc_ids))
    n = len(doc_ids)
    n_train = int(round(shares[0] * n))
    n_val = int(round(shares[1] * n))
    ids = [doc_ids[i] for i in order]
    return {
        "train": set(ids[:n_train]),
        "val": set(ids[n_train:n_train + n_val]),
        "test": set(ids[n_train + n_val:]),
    }


def write_split(path, sentences):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("sent_id\tdoc_id\tword\ttag\n")
        for sid, did, sent in sentences:
            for w, t in sent:
                f.write(f"{sid}\t{did}\t{w}\t{t}\n")


def load_split(name):
    path = C.PROC_DIR / f"{name}.tsv"
    sents, order = {}, []
    with open(path, encoding="utf-8") as f:
        next(f)
        for line in f:
            sid, did, w, t = line.rstrip("\n").split("\t")
            if sid not in sents:
                sents[sid] = {"id": int(sid), "doc": did, "words": [], "tags": []}
                order.append(sid)
            sents[sid]["words"].append(w)
            sents[sid]["tags"].append(t)
    return [sents[s] for s in order]


def stats(sentences):
    words = [w for _, _, s in sentences for w, _ in s]
    tags = [t for _, _, s in sentences for _, t in s]
    lens = [len(s) for _, _, s in sentences]
    return {
        "articles": len({d for _, d, _ in sentences}),
        "sentences": len(sentences),
        "tokens": len(words),
        "word_types": len(set(words)),
        "tags": len(set(tags)),
        "mean_sent_len": round(float(np.mean(lens)), 2),
        "max_sent_len": int(max(lens)),
    }


def main():
    docs, log, examples = parse_wic()
    doc_ids = [d for d, _ in docs]
    assert len(doc_ids) == len(set(doc_ids)), "duplicate doc ids"

    all_sents, sid = [], 0
    for did, sents in docs:
        for s in sents:
            sid += 1
            all_sents.append((sid, did, s))

    split = split_docs(doc_ids)
    subsets = {name: [x for x in all_sents if x[1] in ids] for name, ids in split.items()}
    for name, sents in subsets.items():
        write_split(C.PROC_DIR / f"{name}.tsv", sents)

    rows = {name: stats(s) for name, s in subsets.items()}
    rows["overall"] = stats(all_sents)

    tag_counts = Counter(t for _, _, s in all_sents for _, t in s)
    total = sum(tag_counts.values())
    tag_rows = [(t, c, 100 * c / total) for t, c in tag_counts.most_common()]

    import pandas as pd
    pd.DataFrame(rows).T.to_csv(C.OUT_DIR / "corpus_summary.csv")
    pd.DataFrame(tag_rows, columns=["tag", "count", "share_%"]).to_csv(
        C.OUT_DIR / "tag_inventory.csv", index=False, float_format="%.3f")

    with open(C.OUT_DIR / "preprocessing_log.md", "w", encoding="utf-8") as f:
        f.write("# WIC preprocessing log\n\n")
        f.write(f"Random seed for the article split: {C.SEED}\n\n")
        f.write("| decision | count |\n|---|---|\n")
        for k, v in sorted(log.items()):
            f.write(f"| {k} | {v} |\n")
        f.write("\n## Examples\n")
        for k, ex in examples.items():
            f.write(f"\n**{k}**\n\n")
            for e in ex:
                f.write(f"- `{e!r}`\n")
        f.write("\n## Corpus summary\n\n")
        f.write(to_md(pd.DataFrame(rows).T, floatfmt="{:.2f}"))
        f.write("\n\n## Tag inventory\n\n")
        f.write(to_md(pd.DataFrame(tag_rows, columns=["tag", "count", "share_%"]),
                      index=False, floatfmt="{:.2f}"))
        f.write("\n")
    json.dump({"log": dict(log), "summary": rows}, open(C.OUT_DIR / "preprocessing_log.json", "w"),
              indent=2)

    print(pd.DataFrame(rows).T.to_string())
    print("\nPreprocessing decisions:")
    for k, v in sorted(log.items()):
        print(f"  {k:45s} {v}")


if __name__ == "__main__":
    main()
