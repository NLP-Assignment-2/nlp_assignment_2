from collections import Counter, defaultdict


class MostFrequentTag:
    def fit(self, sentences):
        per_word = defaultdict(Counter)
        overall = Counter()
        for s in sentences:
            for w, t in zip(s["words"], s["tags"]):
                per_word[w][t] += 1
                overall[t] += 1
        self.word_tag = {w: min(c.items(), key=lambda x: (-x[1], x[0]))[0] for w, c in per_word.items()}
        self.default = min(overall.items(), key=lambda x: (-x[1], x[0]))[0]
        return self

    def tag(self, words):
        return [self.word_tag.get(w, self.default) for w in words]
