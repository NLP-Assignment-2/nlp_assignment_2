import re
import unicodedata

C1_TO_ASCII = {"\u0093": '"', "\u0094": '"', "\u0091": "'", "\u0092": "'"}
_C1_RE = re.compile(r"[\u0080-\u009f​-‏﻿�]")

SPLIT_PUNCT = "።፣፤፥፦፧!?\"“”«»(),;"
_SPLIT_RE = re.compile("([" + re.escape(SPLIT_PUNCT) + "])")
PUNCT_CHARS = set(SPLIT_PUNCT) | set("፡/.-:'$%")


def clean_chars(text: str) -> str:
    text = unicodedata.normalize("NFC", text)
    if text in C1_TO_ASCII:
        return C1_TO_ASCII[text]
    return _C1_RE.sub("", text)


def normalise_punct(text: str) -> str:
    text = re.sub(r"፡\s*፡", "።", text)
    text = text.replace("::", "።")
    text = text.replace("፡", " ")
    return text


def tokenise(text: str) -> list[str]:
    text = normalise_punct(clean_chars(text))
    tokens = []
    for chunk in text.split():
        for piece in _SPLIT_RE.split(chunk):
            if piece:
                tokens.append(piece)
    return tokens


def split_sentences(tokens: list[str], ends=("።", "!", "?", "፧")) -> list[list[str]]:
    sents, cur = [], []
    for tok in tokens:
        cur.append(tok)
        if tok in ends:
            sents.append(cur)
            cur = []
    if cur:
        sents.append(cur)
    return sents


def is_punct(word: str) -> bool:
    return bool(word) and all(c in PUNCT_CHARS for c in word)


_HOMOPHONE_SERIES = {
    0x1210: 0x1200,
    0x1280: 0x1200,
    0x1220: 0x1230,
    0x12D0: 0x12A0,
    0x1340: 0x1338,
}
_HOMOPHONE_MAP = {}
for _src, _dst in _HOMOPHONE_SERIES.items():
    for _order in range(7):
        _HOMOPHONE_MAP[_src + _order] = _dst + _order
_HOMOPHONE_MAP.update({
    0x1203: 0x1200, 0x1213: 0x1200, 0x1283: 0x1200,
    0x12A3: 0x12A0, 0x12D3: 0x12A0,
})


def normalise_word(word: str, mode: str = "none") -> str:
    if mode == "homophone":
        return word.translate(_HOMOPHONE_MAP)
    return word
