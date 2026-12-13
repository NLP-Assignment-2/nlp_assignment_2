import json
from collections import Counter

import numpy as np

from .text_utils import is_punct, normalise_word

UNK = "<UNK>"
SURFACE_CLASSES = {"<UNK-PUNCT>", "<UNK-MULTI>", "<UNK-NUM>", "<UNK-NUM-AFFIX>", "<UNK-LATIN>"}


def surface_class(word: str) -> str:
    if is_punct(word):
        return "<UNK-PUNCT>"
    if " " in word:
        return "<UNK-MULTI>"
    if any(c.isdigit() for c in word):
        return "<UNK-NUM>" if word[0].isdigit() else "<UNK-NUM-AFFIX>"
    if any("a" <= c.lower() <= "z" for c in word):
        return "<UNK-LATIN>"
    return None


def fine_classes(word: str):
    return [
        f"<UNK-P{word[0]}-S{word[-1]}>",
        f"<UNK-S{word[-1]}>",
        f"<UNK-P{word[0]}>",
    ]


class HMM:
    def __init__(self, alpha=0.1, k=1, unk_mode="single", norm="none", min_class_count=20):
        self.alpha = alpha
        self.k = k
        self.unk_mode = unk_mode
        self.norm = norm
        self.min_class_count = min_class_count

    def key(self, word: str) -> str:
        return normalise_word(word, self.norm)

    def unk_symbol(self, word: str) -> str:
        if self.unk_mode == "single":
            return UNK
        k = self.key(word)
        c = surface_class(k)
        if c is not None:
            return c if c in self.unk_index else UNK
        for cand in fine_classes(k):
            if cand in self.unk_index:
                return cand
        return UNK

    def map_word(self, word: str):
        k = self.key(word)

        if k in self.word_index:
            return self.word_index[k], False, k
        sym = self.unk_symbol(word)
        return self.unk_index[sym], True, sym

    def fit(self, sentences):
        sentences = list(sentences)

        word_freq = Counter(self.key(w) for s in sentences for w in s["words"])
        rare = {w for w, c in word_freq.items() if c <= self.k}

        self.unk_index = {UNK: 0}

        if self.unk_mode == "classes":
            cls_count = Counter()
            for w in rare:
                c = surface_class(w)
                if c is not None:
                    cls_count[c] += word_freq[w]
                else:
                    for cand in fine_classes(w):
                        cls_count[cand] += word_freq[w]
            for c, n in sorted(cls_count.items()):
                if n >= (1 if c in SURFACE_CLASSES else self.min_class_count):
                    self.unk_index[c] = len(self.unk_index)

        self.tags = sorted({t for s in sentences for t in s["tags"]})
        self.tag_index = {t: i for i, t in enumerate(self.tags)}

        vocab = sorted(w for w in word_freq if w not in rare)
        self.vocab = vocab
        self.word_index = {w: i for i, w in enumerate(vocab)}
        n_v = len(vocab)
        self.unk_index = {s: n_v + i for s, i in self.unk_index.items()}
        self.columns = vocab + list(self.unk_index)

        T, W = len(self.tags), len(self.columns)
        pi_c = np.zeros(T)
        A_c = np.zeros((T, T))
        B_c = np.zeros((T, W))
        for s in sentences:
            tix = [self.tag_index[t] for t in s["tags"]]
            pi_c[tix[0]] += 1
            for prev, cur in zip(tix, tix[1:]):
                A_c[prev, cur] += 1
            for w, t in zip(s["words"], tix):
                k = self.key(w)
                col = self.word_index[k] if k in self.word_index else self.unk_index[self.unk_symbol(w)]
                B_c[t, col] += 1
        self.counts = {"pi": pi_c, "A": A_c, "B": B_c, "n_sentences": len(sentences)}
        self._smooth()
        return self

    def _smooth(self):
        a = self.alpha
        pi_c, A_c, B_c = self.counts["pi"], self.counts["A"], self.counts["B"]
        T = len(self.tags)
        V, U = len(self.vocab), len(self.unk_index)
        self.pi = (pi_c + a) / (pi_c.sum() + a * T)
        self.A = (A_c + a) / (A_c.sum(axis=1, keepdims=True) + a * T)
        self.B = (B_c + a) / (B_c.sum(axis=1, keepdims=True) + a * (V + U))
        self.log_pi, self.log_A, self.log_B = np.log(self.pi), np.log(self.A), np.log(self.B)

    def emission_matrix(self, words):

        mapped = [self.map_word(w) for w in words]
        cols = [m[0] for m in mapped]
        return self.log_B[:, cols].T, [m[1] for m in mapped], [m[2] for m in mapped]

    def tag(self, words):
        from .viterbi import viterbi
        em, unk, _ = self.emission_matrix(words)
        path, _, _, _ = viterbi(self.log_pi, self.log_A, em)
        return [self.tags[i] for i in path], unk

    def settings(self):
        return {"alpha": self.alpha, "k": self.k, "unk_mode": self.unk_mode,
                "norm": self.norm, "min_class_count": self.min_class_count}

    def save(self, directory):
        directory.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(directory / "hmm_params.npz", pi=self.pi, A=self.A, B=self.B,
                            pi_counts=self.counts["pi"], A_counts=self.counts["A"],
                            B_counts=self.counts["B"])
        meta = {"settings": self.settings(), "tags": self.tags, "vocab": self.vocab,
                "unk_symbols": list(self.unk_index), "n_sentences": self.counts["n_sentences"]}
        with open(directory / "hmm_meta.json", "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False)

    @classmethod
    def load(cls, directory):
        with open(directory / "hmm_meta.json", encoding="utf-8") as f:
            meta = json.load(f)
        m = cls(**meta["settings"])
        z = np.load(directory / "hmm_params.npz")
        m.tags, m.vocab = meta["tags"], meta["vocab"]
        m.tag_index = {t: i for i, t in enumerate(m.tags)}
        m.word_index = {w: i for i, w in enumerate(m.vocab)}
        m.unk_index = {s: len(m.vocab) + i for i, s in enumerate(meta["unk_symbols"])}
        m.columns = m.vocab + meta["unk_symbols"]
        m.pi, m.A, m.B = z["pi"], z["A"], z["B"]
        m.log_pi, m.log_A, m.log_B = np.log(m.pi), np.log(m.A), np.log(m.B)
        m.counts = {"pi": z["pi_counts"], "A": z["A_counts"], "B": z["B_counts"],
                    "n_sentences": meta["n_sentences"]}
        return m
