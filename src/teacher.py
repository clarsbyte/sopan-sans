"""Local teacher models: Qwen writes extra training sentences and labels them blind.
A different model (Inkling) labels the real tweets, which are only used for testing.

Everything runs on this machine (Ollama + MLX). Output: data/teacher_*.jsonl
A sentence is kept for training only when the blind label agrees with the
meaning it was written for.
"""
import json, random, re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from lexicon import LEMMAS, SENSE_HELP, SURFACE

DATA = Path(__file__).parent.parent / "data"
MODEL = "inkling-2-mini:latest"
GEN = ('Write 18 realistic chat messages in {lang}, 5 to 18 words each, all lowercase, no emoji, each containing the '
       'word "{w}" exactly once, used with this meaning: {s}. Vary topic, position of the word and wording; the rest of the '
       'message should make the meaning clear. Natural young-people texting. Plain lines only, no numbering.')
EN = "casual English"
ID_JOBS = {
    "KEEP": "anjing babi monyet setan tai", "WOW": "anjing anjir babi kontol jancok", "TAG": "anjing anjir babi jancok",
    "VERY": "anjing anjir", "OOPS": "anjing anjir kontol babi goblok", "BANTER": "anjing babi monyet goblok tolol bangsat kontol",
    "MAD": "anjing babi monyet bangsat kontol goblok tolol bajingan memek jancok", "THING": "kontol memek tai ngentot",
}
EN_JOBS = {
    "KEEP": "bitch hell dick cock pussy bastard", "WOW": "fuck shit damn fucking", "VERY": "fucking damn ass fuck",
    "OOPS": "fuck shit damn fucked fucking", "BANTER": "bitch asshole dick fuck shit dumbass bastard fucker",
    "MAD": "bitch asshole dick fuck shit fucking bastard fucker pussy ass", "THING": "shit ass dick fuck pissed pussy bitch",
}


def ollama(prompt, temperature):
    body = json.dumps({"model": MODEL, "stream": False, "think": False, "prompt": prompt,
                       "options": {"temperature": temperature, "num_predict": 3000}}).encode()
    with urllib.request.urlopen(urllib.request.Request("http://localhost:11434/api/generate", body), timeout=900) as r:
        return json.load(r)["response"]


def lines(text, w):
    for l in text.splitlines():
        l = re.sub(r"^\s*(\d+[.)]|[-*•])\s*", "", l).strip().strip('"').lower().replace("’", "'")
        if re.search(rf"(?<![a-z']){w}(?![a-z'])", l) and l.isascii() and 2 <= len(l.split()) <= 26:
            yield l


def label_prompt(batch):
    help_ = "\n".join(f"{k}: {v}" for k, v in SENSE_HELP.items())
    items = "\n".join(f"{i}. {t[:a]}[{t[a:b]}]{t[b:]}" for i, (t, a, b) in enumerate(batch, 1))
    return ("Each chat message (English or slang Indonesian) has one word in [brackets]. Pick the label that best "
                 f"describes how that word is used.\n{help_}\n\nAnswer with one line per message: number. LABEL\n\n{items}")


def read_labels(out, batch):
    got = {int(n): s for n, s in re.findall(r"(\d+)[.):\s]+\**(" + "|".join(SENSE_HELP) + r")\b", out)}
    return [got.get(i) for i in range(1, len(batch) + 1)]


def label(batch):
    """Blind labels for [(text, start, end)]."""
    return read_labels(ollama(label_prompt(batch), 0), batch)


ONE = """How is the word "{w}" used in this message?

Message: {m}

{options}

Notes: insults aimed at a person or group are ANGRY unless the mood is clearly joking or loving. A word for women, a body part or sex used as a plain noun or verb is THING. "{w}" right before or after an adjective, only adding strength, is STRONGER. Choose REAL only when it truly means the animal, food, name or religious idea.
Answer with one word from: {names}."""
SIMPLE = {   # plain names steer a small model better than our internal ones
    "KEEP": ("REAL", "the real animal, food, a person's name, a ghost, or religion; not swearing"),
    "WOW": ("SURPRISE", "surprise, disbelief or excitement, not aimed at anyone"),
    "TAG": ("FILLER", "casual filler at the end of a sentence, like 'bro'"),
    "VERY": ("STRONGER", "only makes the word next to it stronger, like 'very'"),
    "OOPS": ("FRUSTRATED", "the speaker's own mistake, bad luck, pain or loss"),
    "BANTER": ("FRIENDLY", "joking or loving toward a friend"),
    "MAD": ("ANGRY", "an insult, contempt or real anger at someone or something"),
    "THING": ("THING", "stuff, a body part, a bodily function, sex, or people as a plain noun"),
}


def label_fast(rows, size=48):
    """Blind labels, one message per question, only offering meanings that swear can have.
    (Asking about ten at once made the model repeat one answer down the list.)"""
    from mlx_lm import batch_generate, load
    model, tok = load("mlx-community/Qwen3.5-9B-MLX-4bit")
    def ask(r):
        senses = [s for s in SIMPLE if s in LEMMAS[r["lemma"]][0]]
        a, b = r["start"], r["end"]
        return ONE.format(w=r["text"][a:b], m=r["text"][:a] + "**" + r["text"][a:b] + "**" + r["text"][b:],
                          options="\n".join(f"{SIMPLE[s][0]}: {SIMPLE[s][1]}" for s in senses), names=", ".join(SIMPLE[s][0] for s in senses))
    back = {v[0]: k for k, v in SIMPLE.items()}
    order = sorted(rows, key=lambda r: len(r["text"]))
    for i in range(0, len(order), size):
        part = order[i:i + size]
        ids = [tok.apply_chat_template([{"role": "user", "content": ask(r)}], add_generation_prompt=True, enable_thinking=False) for r in part]
        for r, t in zip(part, batch_generate(model, tok, ids, max_tokens=5).texts):
            m = re.search("|".join(back), t.upper())
            r["teacher"] = back[m.group()] if m else None
        if i % (size * 10) == 0:
            print("labels", i, flush=True)
    return rows


def label_all(rows, size=20):
    chunks = [rows[i:i + size] for i in range(0, len(rows), size)]
    with ThreadPoolExecutor(4) as pool:
        for n, (chunk, got) in enumerate(zip(chunks, pool.map(label, [[(r["text"], r["start"], r["end"]) for r in c] for c in chunks]))):
            print("label", n + 1, "/", len(chunks), flush=True)
            for r, s in zip(chunk, got):
                r["teacher"] = s
    return rows


def row(text, w, sense, src):
    m = re.search(rf"(?<![a-z']){w}(?![a-z'])", text)
    return dict(text=text, start=m.start(), end=m.end(), lemma=SURFACE[w], sense=sense, src=src)


def english():
    from mlx_lm import batch_generate, load
    from mlx_lm.sample_utils import make_sampler
    model, tok = load("mlx-community/Qwen3.5-9B-MLX-4bit")
    jobs = [(s, w) for s, ws in EN_JOBS.items() for w in ws.split()] * 3
    ids = [tok.apply_chat_template([{"role": "user", "content": GEN.format(lang=EN, w=w, s=SENSE_HELP[s])}],
                                   add_generation_prompt=True, enable_thinking=False) for s, w in jobs]
    out = []
    for i in range(0, len(jobs), 12):
        texts = batch_generate(model, tok, ids[i:i + 12], max_tokens=500, sampler=make_sampler(temp=0.9, top_p=0.95)).texts
        for (s, w), t in zip(jobs[i:i + 12], texts):
            out += [row(l, w, s, "en") for l in lines(t, w)]
        print("english", i, len(out), flush=True)
    return out


GEN_ID = """Tulis 12 chat WhatsApp anak muda Jakarta, bahasa gaul sehari-hari (gue/lu, bgt, udah, gak). Huruf kecil semua, tanpa emoji, 5 sampai 15 kata. Setiap chat harus memakai kata "{w}" tepat satu kali, dengan arti: {s}. Pakai kata-kata yang benar-benar ada, kalimatnya harus masuk akal, topiknya beda-beda. Posisi kata "{w}" di awal, tengah, dan akhir kalimat. Satu chat per baris, tanpa nomor.

Contoh gaya:
{ex}"""
SENSE_ID = {
    "KEEP": "arti sebenarnya, bukan umpatan (hewan, makanan, atau hantu beneran)", "WOW": "seruan kaget atau kagum, tidak ditujukan ke siapa pun",
    "TAG": "kata tambahan santai di akhir kalimat, kayak 'cuy'", "VERY": "penguat kata sifat, artinya 'banget'",
    "OOPS": "kesal karena sial, salah sendiri, atau ada yang rusak/ketinggalan", "BANTER": "bercanda ngeledek temen, suasana santai dan akrab",
    "MAD": "marah beneran atau menghina seseorang", "THING": "menyebut bagian tubuh, kotoran, atau hubungan seks",
}


def indonesian(rounds=4):
    """Fewer random words than the English run, plus example lines from the grammar: slang needs both."""
    from mlx_lm import batch_generate, load
    from mlx_lm.sample_utils import make_sampler
    from grammar import CLAUSES, sentence, split
    model, tok = load("mlx-community/Qwen3.5-9B-MLX-4bit")
    rng, out = random.Random(5), []
    jobs = [(s, w) for s, ws in ID_JOBS.items() for w in ws.split()] * rounds
    def ask(s, w):
        blocks = [b for ls, b in CLAUSES["id"][s] if SURFACE[w] in ls] or [CLAUSES["id"][s][0][1]]
        ex = [sentence("id", s, SURFACE[w], rng.choice(split(rng.choice(blocks))), rng).replace("{S}", w) for _ in range(4)]
        return GEN_ID.format(w=w, s=SENSE_ID[s], ex="\n".join(ex))
    for i in range(0, len(jobs), 12):
        ids = [tok.apply_chat_template([{"role": "user", "content": ask(s, w)}], add_generation_prompt=True, enable_thinking=False) for s, w in jobs[i:i + 12]]
        texts = batch_generate(model, tok, ids, max_tokens=350, sampler=make_sampler(temp=0.5, top_p=0.9)).texts
        for (s, w), t in zip(jobs[i:i + 12], texts):
            out += [row(l, w, s, "id") for l in lines(t, w)]
        print("indonesian", i, len(out), flush=True)
    return out


SKIP = re.compile(r"\b(nig\w*|fag\w*|coon|cracker|cebong|kampang|cina|kafir|komunis|pki|islam|kristen|yahudi)\b", re.I)


def tweet_pool(name, col, enc, keep=lambda r: True):
    import csv
    for r in csv.DictReader(open(DATA / "raw" / name, encoding=enc)):
        t = re.sub(r"&#?\w+;|\\x\w\w|https?://\S+|@\w+|\bUSER\b|\bURL\b|\bRT\b|#|\\n", " ", r[col])
        t = re.sub(r"\s+", " ", t.encode("ascii", "ignore").decode()).strip(" :\"'").lower()
        hits = [m for m in re.finditer(r"[a-z']+", t) if m.group() in SURFACE]
        if keep(r) and len(hits) == 1 and not SKIP.search(t) and 3 <= len(t.split()) <= 30:
            m = hits[0]
            yield dict(text=t, start=m.start(), end=m.end(), lemma=SURFACE[m.group()], src="tweet-" + name[:2])


def spread(pool, n, rng):
    """n rows, spread evenly across swears."""
    by, out = {}, []
    for r in rng.sample(pool, len(pool)):
        by.setdefault(r["lemma"], []).append(r)
    while len(out) < n and any(by.values()):
        for v in by.values():
            if v and len(out) < n:
                out.append(v.pop())
    return out


def tweets(n=200):
    """Real tweets, for testing only. Never used in training."""
    rng = random.Random(7)
    return (spread(list(tweet_pool("id_tweets.csv", "Tweet", "latin-1")), n, rng)
            + spread(list(tweet_pool("en_tweets.csv", "tweet", "utf-8")), n, rng))


def training_tweets(n=5000):
    """English tweets for training (that set is MIT licensed; the Indonesian one is non-commercial, so it stays test-only).
    Leaves out every test tweet and everything its authors marked as hate speech."""
    test = {re.sub(r"\W+", " ", json.loads(l)["text"]).strip() for l in open(DATA / "tweets_test.jsonl")}
    test = {re.sub(r"\b\d+ ", "", t) for t in test}
    pool = list(tweet_pool("en_tweets.csv", "tweet", "utf-8", lambda r: r["class"] != "0"))
    pool = [r for r in {r["text"]: r for r in pool}.values() if re.sub(r"\b\d+ ", "", re.sub(r"\W+", " ", r["text"]).strip()) not in test]
    return spread(pool, n, random.Random(11))


if __name__ == "__main__":
    def save(name, rows):
        (DATA / name).write_text("\n".join(json.dumps(r) for r in rows) + "\n")
        print("saved", name, len(rows), flush=True)
    unique = lambda rows: list({r["text"]: r for r in rows}.values())
    for stage in sys.argv[1:] or ["en", "label-en", "id", "tweets", "train-tweets"]:
        if stage == "en":
            save("teacher_en.jsonl", english())
        elif stage == "label-en":
            rows = unique(json.loads(l) for l in open(DATA / "teacher_en.jsonl"))
            random.Random(1).shuffle(rows)
            save("teacher_en.jsonl", label_fast(rows))
        elif stage == "train-tweets":
            save("tweets_train_en.jsonl", label_fast(training_tweets()))
        elif stage == "tweets":
            save("tweets_test.jsonl", label_all(tweets()))
        elif stage == "id":
            rows = unique(indonesian())
            random.Random(1).shuffle(rows)
            save("teacher_id.jsonl", label_fast(rows))
