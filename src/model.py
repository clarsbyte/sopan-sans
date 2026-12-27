"""A linear reader with integer weights: score[meaning] = bias[swear] + sum of word weights.

Each nearby word looks up a small integer for each meaning, from one of seven
tables depending on how far away it is. Highest total wins. Integers and
additions are all a font can do, so training rounds the weights as it goes.
"""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from lexicon import FIXED, K, PHRASES, SENSES, SURFACE, cell
from tokens import SWEAR, UNK, stretches, tokenize

LEFT, RIGHT = 14, 7
#            distance ->  1  2  3  4  5  6 ...
LEFT_BUCKET = [0, 1, 2, 2] + [3] * 10
RIGHT_BUCKET = [4, 5] + [6] * 5
BUCKETS = 7
CAP = 7          # largest weight
STATES = 48      # each running total is one of this many glyphs
DICE = 4         # synonym counter

STRETCHED = {s: f for f in SURFACE for s in stretches(f)} | {s: f for f in FIXED for s in stretches(f)}
STRETCHED |= {f: f for f in list(SURFACE) + list(FIXED)}


def dice_value(token):
    """A fixed pseudo-random 0-3 per word; words in the headline examples are 0."""
    if token in {"what", "the", "kok", "gitu", "ah", "lu", "gue", "sama", UNK} or token.startswith("<"):
        return 0
    return sum((i + 1) * ord(c) for i, c in enumerate(token)) % DICE


def window(tokens, i, vocab):
    """(bucket, token id) for the words around position i."""
    def tid(t):
        return vocab.get(SWEAR) if STRETCHED.get(t) in SURFACE else vocab.get(t, vocab[UNK])
    left = [(LEFT_BUCKET[d], tid(tokens[i - 1 - d][0])) for d in range(min(LEFT, i))]
    right = [(RIGHT_BUCKET[d], tid(tokens[i + 1 + d][0])) for d in range(min(RIGHT, len(tokens) - 1 - i))]
    return left + right


class Model:
    def __init__(self, path):
        m = json.loads(Path(path).read_text())
        self.vocab = {t: i for i, t in enumerate(m["vocab"])}
        self.weights, self.bias = m["weights"], m["bias"]

    def scores(self, tokens, i, lemma):
        total = list(self.bias[lemma])
        clamp = lambda v: max(0, min(STATES - 1, v))
        w = window(tokens, i, self.vocab)
        for k in range(K):
            if total[k] < 0:      # impossible meaning for this swear
                continue
            for b, t in w:
                total[k] = clamp(total[k] + self.weights[b][t][k])
        return total

    def sense(self, tokens, i, lemma):
        s = self.scores(tokens, i, lemma)
        return SENSES[max(range(K), key=lambda k: (s[k], -k))]

    def soften(self, text):
        """The same rewrite the font draws, as real text."""
        return self.rewrite(text)[0]

    def rewrite(self, text):
        """The softened text, and the list of softer words in it."""
        toks = tokenize(text)
        out, new, last = [], [], 0
        for i, (t, a, b) in enumerate(toks):
            form = STRETCHED.get(t)
            if form is None:
                continue
            if form in FIXED:
                word = FIXED[form]
            else:
                lemma = SURFACE[form]
                word = cell(lemma, phrase_at(toks, i, lemma), self.sense(toks, i, lemma))
                if word is None:
                    continue
                options = word.split("|")
                roll = sum(dice_value(x[0]) if x[0] in self.vocab else 0 for x in toks[max(0, i - LEFT):i]) % DICE
                word = options[roll % len(options)]
            new.append(recase(text[a:b], word, form))
            out += [text[last:a], new[-1]]
            last = b
        return "".join(out) + text[last:], new


def phrase_at(toks, i, lemma):
    """Index of the first phrase whose neighbouring words match, or None."""
    def same(j, want):
        if not 0 <= j < len(toks):
            return False
        t = toks[j][0]
        return STRETCHED.get(t) in SURFACE if want == "<swear>" else t == want
    for n, (before, lemmas, after, _) in enumerate(PHRASES):
        b, a = before.split(), after.split()
        if lemma in lemmas.split() and all(same(i - len(b) + j, w) for j, w in enumerate(b)) and all(same(i + 1 + j, w) for j, w in enumerate(a)):
            return n
    return None


def recase(typed, word, form):
    extra = len(typed) - len(form)
    if extra > 0 and typed[-1].lower() == typed[-2].lower():
        word += word[-1] * extra
    if len(typed) > 1 and typed.isupper():
        return word.upper()
    return word[0].upper() + word[1:] if typed[0].isupper() else word
