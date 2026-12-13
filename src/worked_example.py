import math

import numpy as np
import pandas as pd

from . import config as C
from .hmm import HMM
from .preprocess import load_split
from .report_utils import to_md
from .viterbi import backtrack, initialise, recursion_step, terminate


WORKED_SENTENCE = "ተማሪዎቹ ትምህርት ጀመሩ ።"
WORKED_TAGS = "N N V PUNC"


def hand_viterbi(pi, A, B_cols, tags):
    n, T = len(B_cols), len(tags)
    V = [[None] * T for _ in range(n)]
    bp = [[None] * T for _ in range(n)]
    for t in range(T):
        V[0][t] = math.log(pi[t]) + math.log(B_cols[0][t])
    for i in range(1, n):
        for t in range(T):
            best, arg = -math.inf, None
            for tp in range(T):
                s = V[i - 1][tp] + math.log(A[tp][t])
                if s > best:
                    best, arg = s, tp
            V[i][t] = best + math.log(B_cols[i][t])
            bp[i][t] = arg
    last = max(range(T), key=lambda t: V[n - 1][t])
    path = [last]
    for i in range(n - 1, 0, -1):
        path.append(bp[i][path[-1]])
    return path[::-1], V[n - 1][last], V, bp


def worked_example(model, sent, out):
    words, gold = sent["words"], sent["tags"]
    tags = model.tags
    em, unk, syms = model.emission_matrix(words)
    n, T = em.shape

    out.append(f"## 1. Worked example\n\nSentence ({sent['id']}): **{' '.join(words)}** "
               f"(\"The students started school.\")\n\n")
    out.append(f"Expected tags (our annotation): {' '.join(gold)}\n\n")
    out.append(f"Model: alpha={model.alpha}, k={model.k}, unk_mode={model.unk_mode}, |T|={T}, "
               f"|V|={len(model.vocab)}. Symbols looked up in B: {syms}\n\n")

    par = pd.DataFrame({"tag": tags, "pi": model.pi, "log pi": model.log_pi})
    for i, w in enumerate(words):
        col = model.map_word(w)[0]
        par[f"B(t,{syms[i]})"] = model.B[:, col]
        par[f"log B w{i+1}"] = em[i]
    out.append("### pi and B values used (all tags)\n\n" + to_md(par, index=False, floatfmt="{:.4g}") + "\n\n")
    out.append("The full A matrix is in `models/A_transition.csv`; each recursion table below lists "
               "the A entry on the winning arc.\n\n")

    V = np.full((n, T), -np.inf); BP = np.zeros((n, T), dtype=int)
    V[0] = initialise(model.log_pi, em[0])
    init = pd.DataFrame({"tag": tags, "log pi(t)": model.log_pi, "log B(t,w1)": em[0], "V1(t)": V[0]})
    out.append("### Step 1 - initialisation: V1(t) = log pi(t) + log B(t, w1)\n\n"
               + to_md(init.sort_values("V1(t)", ascending=False), index=False) + "\n\n")

    for i in range(1, n):
        V[i], BP[i] = recursion_step(V[i - 1], model.log_A, em[i])
        rows = []
        for t in range(T):
            tp = BP[i, t]
            rows.append({"tag t": tags[t], "best t'": tags[tp], f"V{i}(t')": V[i - 1, tp],
                         "log A(t'->t)": model.log_A[tp, t], "max sum": V[i - 1, tp] + model.log_A[tp, t],
                         f"log B(t,w{i+1})": em[i, t], f"V{i+1}(t)": V[i, t]})
        tab = pd.DataFrame(rows).sort_values(f"V{i+1}(t)", ascending=False)
        out.append(f"### Step {i+1} - recursion for w{i+1} = {words[i]}\n\n"
                   f"V{i+1}(t) = max_t' [V{i}(t') + log A(t'->t)] + log B(t, w{i+1}); bp{i+1}(t) = best t'\n\n"
                   + to_md(tab, index=False) + "\n\n")

    Vdf = pd.DataFrame(V.T, index=tags, columns=[f"V{i+1} ({w})" for i, w in enumerate(words)])
    BPdf = pd.DataFrame([[("-" if i == 0 else tags[BP[i, t]]) for i in range(n)] for t in range(T)],
                        index=tags, columns=[f"bp{i+1}" for i in range(n)])
    out.append("### Full V matrix\n\n" + to_md(Vdf) + "\n\n")
    out.append("### Backpointer matrix\n\n" + to_md(BPdf) + "\n\n")

    top = {f"w{i+1} {words[i]}": [f"{tags[t]} ({V[i, t]:.2f})" for t in np.argsort(-V[i])[:5]]
           for i in range(n)}
    out.append("### Compact view: five best tags per position (V score)\n\n"
               + to_md(pd.DataFrame(top), index=False) + "\n\n")

    last, score = terminate(V[-1])
    path = backtrack(BP, last)
    out.append(f"### Termination\n\nt*_{n} = argmax_t V{n}(t) = **{tags[last]}**, "
               f"log P(W, T*) = {score:.4f}\n\n### Backtracking\n\n")
    for i in range(n - 1, 0, -1):
        out.append(f"- t*_{i} = bp{i+1}(t*_{i+1} = {tags[path[i]]}) = **{tags[path[i-1]]}**\n")
    out.append("\n### Output\n\n" + to_md(pd.DataFrame(
        {"word": words, "predicted": [tags[t] for t in path], "gold": gold}), index=False) + "\n\n")

    B_cols = [list(model.B[:, model.map_word(w)[0]]) for w in words]
    h_path, h_score, h_V, h_bp = hand_viterbi(list(model.pi), model.A.tolist(), B_cols, tags)
    max_diff = max(abs(h_V[i][t] - V[i, t]) for i in range(n) for t in range(T))
    same_bp = all(h_bp[i][t] == BP[i, t] for i in range(1, n) for t in range(T))
    assert h_path == path and same_bp and max_diff < 1e-9, "hand trace does not match"
    out.append("### Check against an independent pure-Python trace\n\n"
               f"Plain-loop Viterbi (math.log, no NumPy) gives path "
               f"{[tags[t] for t in h_path]}, score {h_score:.4f}; identical backpointers: "
               f"{same_bp}; largest difference in any V cell: {max_diff:.2e}. **Match: yes.**\n\n")
    return path


def underflow_demo(model, sents, out):
    s = max(sents, key=lambda x: len(x["words"]))
    out.append("## 2. Why log space: underflow demonstration\n\n")
    out.append("### 2a. Longest single test sentence\n\n")
    p1, s1 = _underflow_one(model, s["words"], f"test sentence {s['id']}", out)
    by_doc = {}
    for x in sents:
        by_doc.setdefault(x["doc"], []).extend(x["words"])
    doc, words = max(by_doc.items(), key=lambda kv: len(kv[1]))
    out.append(f"### 2b. A whole test article ({doc}) decoded as one sequence\n\n")
    p2, s2 = _underflow_one(model, words, f"article {doc}", out)
    return p2, s2


def _underflow_one(model, words, name, out):
    em, _, _ = model.emission_matrix(words)
    path, score, _, _ = _decode(model, em)
    cols = [model.map_word(w)[0] for w in words]
    prob = model.pi[path[0]] * model.B[path[0], cols[0]]
    log_sum = math.log(model.pi[path[0]]) + math.log(model.B[path[0], cols[0]])
    first_zero = None
    trace = [(1, prob, log_sum)]
    for i in range(1, len(words)):
        factor = model.A[path[i - 1], path[i]] * model.B[path[i], cols[i]]
        prob *= factor
        log_sum += math.log(model.A[path[i - 1], path[i]]) + math.log(model.B[path[i], cols[i]])
        trace.append((i + 1, prob, log_sum))
        if prob == 0.0 and first_zero is None:
            first_zero = i + 1
    prob = float(prob)
    zero_msg = (f"The raw product first becomes exactly 0.0 at token {first_zero}"
                if first_zero else "The raw product has not yet reached 0.0, but is already "
                f"within about 10^{math.log10(prob) + 308:.0f} of the float64 limit")
    out.append(f"{name}: {len(words)} tokens.\n\n"
               f"- Raw product of the probabilities along the Viterbi path: **{prob!r}**\n"
               f"- Log score from Viterbi: **{score:.4f}** (i.e. 10^{score / math.log(10):.1f})\n"
               f"- Sum of logs recomputed term by term: {log_sum:.4f}\n"
               f"- {zero_msg}; the smallest positive float64 is about 4.9e-324 "
               f"(normal floats stop at about 2.2e-308).\n\n")
    step = 5 if len(words) <= 80 else 25
    tab = pd.DataFrame([t for t in trace if t[0] % step == 0 or t[0] in (1, first_zero, len(words))],
                       columns=["tokens so far", "raw product", "log score"])
    tab["raw product"] = tab["raw product"].map(lambda v: f"{v:.3e}")
    out.append(to_md(tab, index=False) + "\n\n")
    return prob, score


def _decode(model, em):
    from .viterbi import viterbi
    return viterbi(model.log_pi, model.log_A, em)


def tagged_examples(model, sents, out):
    rng = np.random.default_rng(C.SEED)
    mid = [s for s in sents if 6 <= len(s["words"]) <= 14]
    with_unk = [s for s in mid if any(model.emission_matrix(s["words"])[1])]
    without = [s for s in mid if s not in with_unk]
    picks = [with_unk[i] for i in rng.choice(len(with_unk), 2, replace=False)] + \
            [without[rng.integers(len(without))]]
    out.append("## 3. Tagged test sentences\n\n")
    for s in picks:
        pred, unk = model.tag(s["words"])
        syms = model.emission_matrix(s["words"])[2]
        df = pd.DataFrame({"word": s["words"], "predicted": pred, "gold": s["tags"],
                           "correct": ["yes" if p == g else "NO" for p, g in zip(pred, s["tags"])],
                           "unknown": [sym if u else "" for u, sym in zip(unk, syms)]})
        out.append(f"### Sentence {s['id']}\n\n" + to_md(df, index=False) + "\n\n")


def main():
    model = HMM.load(C.MODEL_DIR)
    test = load_split("test")
    out = ["# Viterbi: worked example, underflow demonstration, tagged sentences\n\n"]
    example = {"id": "group-written", "words": WORKED_SENTENCE.split(),
               "tags": WORKED_TAGS.split()}
    path = worked_example(model, example, out)
    four = [example]
    prob, score = underflow_demo(model, test, out)
    tagged_examples(model, test, out)
    out.append("## Complexity\n\nTime O(n |T|^2): for each of n positions, each of |T| tags "
               "takes a max over |T| predecessors. Memory O(n |T|) for V and the backpointers. "
               f"Here |T| = {len(model.tags)}, so a 25-token sentence needs about "
               f"{25 * len(model.tags) ** 2:,} additions.\n")
    (C.OUT_DIR / "viterbi_worked_example.md").write_text("".join(out), encoding="utf-8")
    print("worked example:", " ".join(four[0]["words"]), "->", [model.tags[t] for t in path])
    print(f"underflow: raw product {prob!r}, log score {score:.2f}")


if __name__ == "__main__":
    main()
