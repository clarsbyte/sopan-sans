"""Train the integer reader. Straight-through rounding: forward pass uses the rounded weights."""
import json, random, sys
from collections import Counter
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).parent))
from evaluate import main as evaluate
from grammar import generate, longer, mood_pair
from lexicon import DEFAULT, K, LEMMAS, PHRASE_WORDS, SENSES, SURFACE, allowed
from model import BUCKETS, CAP, LEFT, RIGHT, STATES, STRETCHED, window
from tokens import SWEAR, UNK, tokenize

ROOT = Path(__file__).parent.parent
SEED = int(sys.argv[1]) if sys.argv[1:] else 2
rng = random.Random(SEED)
torch.manual_seed(SEED)
torch.use_deterministic_algorithms(True)      # same seed, same model
VOCAB, EPOCHS, START = 2700, 14, 18
NOISE = 25000
MOOD = 18000
W_GEN, W_TWEET, REG, N = 4, 1.5, 2, 150000
KEEP_MARGIN = 2.5   # leaving a real swear on screen is the worst mistake, so "literal" must win clearly

forms = {l: v[1].split() for l, v in LEMMAS.items()}
rows = [(t, a, l, s, 1.0) for t, a, b, l, s in generate(N, rng, forms, lambda l, s: s in LEMMAS[l][0])]
written = {"MAD": [], "BANTER": []}
tested = {t for t, _ in json.load(open(ROOT / "data/mood_unseen.json"))}
for r in map(json.loads, open(ROOT / "data/mood_id.jsonl")):
    if r["text"] not in tested:
        written[r["sense"]].append(r["text"])
print("mood sentences", {k: len(v) for k, v in written.items()})
rows += [(t, a, l, s, 1.0) for t, a, b, l, s in (mood_pair(rng, forms, written) for _ in range(MOOD))]
files = [f for f in (ROOT / "data/teacher_en.jsonl", ROOT / "data/teacher_id.jsonl") if f.exists()]
good = [r for f in files for r in map(json.loads, open(f)) if r.get("teacher") == r["sense"] and r["sense"] in LEMMAS[r["lemma"]][0]]
rng.shuffle(good)
cut = len(good) // 6
(ROOT / "build/heldout.jsonl").write_text("\n".join(json.dumps(r) for r in good[:cut]))
print("teacher sentences kept", len(good), "held out", cut)


def stretched(text, start, lang):
    """The same message with everyday sentences around it (see LONG in grammar.py)."""
    if rng.random() > .4:
        return text, start
    out = longer(text[:start] + "{S}" + text[start:], lang, rng)
    return out.replace("{S}", ""), out.index("{S}")


rows += [(*stretched(r["text"], r["start"], r["src"]), r["lemma"], r["sense"], W_GEN) for r in good[cut:]]

tweets = ROOT / "data/tweets_train_en.jsonl"
if tweets.exists():
    use = [r for r in map(json.loads, open(tweets)) if r["teacher"]]
    rows += [(*stretched(r["text"], r["start"], "en"), r["lemma"], r["teacher"], W_TWEET) for r in use]
    print("real English tweets", len(use))

# Shuffled words carry no meaning, so the answer there is the swear's usual meaning.
# This stops single unfamiliar words from swinging the result. Fills the whole window the reader sees.
ENGLISH = list(LEMMAS)[list(LEMMAS).index("fuck"):]
pool = {True: [], False: []}
for t, _, l, *_ in rng.sample(rows, 24000) + rows[N + MOOD:]:
    pool[l in ENGLISH] += t.split()
for _ in range(NOISE):
    l = rng.choice(list(LEMMAS))
    left, right = [" ".join(rng.choices(pool[l in ENGLISH], k=rng.randint(0, side))) for side in (LEFT, RIGHT)]
    left += " " * bool(left)
    rows.append((left + forms[l][0] + " " + right, len(left), l, DEFAULT[l], 1.0))

toks = []
for t, a, l, s, w in rows:
    tk = tokenize(t)
    i = next((i for i, x in enumerate(tk) if x[1] == a), None)
    if i is not None:
        toks.append((tk, i, l, s, w))
counts = Counter()
for tk, i, l, s, w in toks:
    counts.update({x[0]: w for x in tk if STRETCHED.get(x[0]) not in SURFACE})
vocab = [UNK, SWEAR, *PHRASE_WORDS] + [t for t, c in counts.most_common(VOCAB) if c >= 4 and t not in PHRASE_WORDS]
assert all(tokenize(w)[0][0] == w for w in PHRASE_WORDS)
vid = {t: i for i, t in enumerate(vocab)}
V, L = len(vocab), LEFT + RIGHT
PAD = BUCKETS * V
lemmas = list(LEMMAS)
X = torch.full((len(toks), L), PAD)
for n, (tk, i, l, s, w) in enumerate(toks):
    f = [b * V + t for b, t in window(tk, i, vid)]
    X[n, :len(f)] = torch.tensor(f) if f else X[n, :0]
dist = torch.full_like(X, -1)                    # how many words to the left, or -1
for n, (tk, i, *_) in enumerate(toks):
    dist[n, :min(LEFT, i)] = torch.arange(min(LEFT, i))
lem = torch.tensor([lemmas.index(l) for _, _, l, _, _ in toks])
y = torch.tensor([SENSES.index(s) for *_, s, _ in toks])
wt = torch.tensor([w for *_, w in toks])
mask = torch.tensor([allowed(l) for l in lemmas])
print("examples", len(toks), "vocabulary", V)

W = torch.zeros(PAD + 1, K, requires_grad=True)
B = torch.zeros(len(lemmas), K, requires_grad=True)
tau = torch.tensor(0.35, requires_grad=True)
quant = lambda p, cap: p + (p.clamp(-cap, cap).round() - p).detach()
opt = torch.optim.Adam([{"params": [W, B], "lr": 0.08}, {"params": [tau], "lr": 0.002}])
mean_W, mean_B, steps = torch.zeros_like(W), torch.zeros_like(B), 0      # average of the second half of training
for ep in range(EPOCHS):
    for g in opt.param_groups[:1]:
        g["lr"] = 0.08 * (1 - ep / EPOCHS) + 0.004
    order, tot, hit = torch.randperm(len(toks)), 0, 0
    for idx in order.split(512):
        x = X[idx]
        r = torch.rand(x.shape)
        x = torch.where((r < .12) & (x < PAD), x // V * V + vid[UNK], x)      # unknown word
        gone = (torch.rand(len(idx), 1) < .1) & (torch.rand(x.shape) < .5)    # missing context
        x = torch.where(gone, PAD, x)
        # a wrapped line hides everything before its first word: hide words at or past a random distance
        reach = torch.randint(0, 9, (len(idx), 1))
        wrapped = (torch.rand(len(idx), 1) < .3) & (dist[idx] >= reach)
        x = torch.where(wrapped, PAD, x)
        logits = (quant(W, CAP)[x] * (x < PAD).unsqueeze(-1)).sum(1) + quant(B, 10)[lem[idx]]
        logits = logits * tau + KEEP_MARGIN * ((torch.arange(K) == SENSES.index("KEEP")) & (y[idx] != SENSES.index("KEEP")).unsqueeze(1))
        logits = logits.masked_fill(~mask[lem[idx]], -1e9)
        used = W[x[x < PAD].unique()]
        loss = (torch.nn.functional.cross_entropy(logits, y[idx], reduction="none", label_smoothing=0) * wt[idx]).sum() / wt[idx].sum()
        loss = loss + REG * (2e-3 * used.pow(2).mean() + 4e-3 * used.abs().mean())
        opt.zero_grad(); loss.backward(); opt.step()
        with torch.no_grad():
            W.clamp_(-CAP - .4, CAP + .4)
            if ep >= EPOCHS // 2:
                mean_W += W; mean_B += B; steps += 1
        tot += loss.item() * len(idx); hit += (logits.argmax(1) == y[idx]).sum().item()
    print(f"epoch {ep + 1} loss {tot / len(toks):.3f} train accuracy {hit / len(toks):.3f}", flush=True)

w = (mean_W / steps).clamp(-CAP, CAP).round().int()[:-1].view(BUCKETS, V, K)
b = (mean_B / steps).clamp(-10, 10).round().int() + START
b[~mask] = -1
# Slurs from the tweets add nothing here; drop them (they become unknown words).
import re
keep = [i for i, t in enumerate(vocab) if not re.match(r"(dyke|retard|tranny|chink|spic|kike|gook|wetback|beaner)", t)]
vocab, w = [vocab[i] for i in keep], w[:, keep]
for lone in ("fuck", "shit"):                 # alone, these are a sigh, not "forget" or "stuff"
    b[lemmas.index(lone)][SENSES.index("WOW")] = b[lemmas.index(lone)].max()
json.dump({"vocab": vocab, "weights": w.tolist(), "bias": dict(zip(lemmas, b.tolist())), "senses": SENSES},
          open(ROOT / "build/model.json", "w"))
print("nonzero weights", int((w != 0).sum()), "of", w.numel(), "tau", round(tau.item(), 3))
evaluate()
