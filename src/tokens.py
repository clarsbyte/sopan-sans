"""Text -> tokens, exactly the way the font sees them. No learning here."""
import re

WORD = re.compile(r"[A-Za-z'’]+|[.,!?]+")
# Spellings that count as the same word.
ALIASES = {
    "gue": "gue gw gua gwe w ak aku saya", "lu": "lu lo loe elu elo lw kamu kmu km kau koe koen ente", "gak": "gak ga gk nggak ngga enggak engga kagak tak tdk tidak gaada g",
    "banget": "banget bgt bgtt bangettt bangett bngt bener beud", "udah": "udah udh dah sudah sdh uda", "yang": "yang yg", "sama": "sama sm ama", "kalo": "kalo kalau klo kl", "kayak": "kayak kyk kek kaya kayanya",
    "aja": "aja aj doang doank", "lagi": "lagi lg lgi", "gimana": "gimana gmn gmana bagaimana", "kenapa": "kenapa knp napa ngapa", "gitu": "gitu gt gtu begitu", "gini": "gini gni begini", "emang": "emang emg memang mmg",
    "jangan": "jangan jgn jan", "bisa": "bisa bs", "karena": "karena krn", "orang": "orang org", "kok": "kok ko", "sih": "sih sihh", "dong": "dong dongg", "tapi": "tapi tp", "mau": "mau mo", "makan": "makan mkn mam",
    "makasih": "makasih makasi thx thanks thank tq", "serius": "serius srs", "you": "you u ya'll yall ya", "your": "your ur yo", "you're": "you're youre", "i'm": "i'm im", "are": "are r", "please": "please pls plz",
    "because": "because cuz cause bc", "wkwk": "wkwk wk wkwkwk wkwkwkwk wkwkwkwkwk wkwkwkwkwkwk wkwkw wkwkwkw wkwkwkwkw awokwok awokawok xixi", "haha": "haha hahaha hahahaha hahahahaha hahah hahahah hihi hehe hehehe heheh ha hah ngakak",
    "lol": "lol lmao lmaoo lmaooo rofl lolol", "don't": "don't dont", "can't": "can't cant", "that's": "that's thats", "it's": "it's its", "he's": "he's hes", "she's": "she's shes", "what's": "what's whats", "they're": "they're theyre",
    "bro": "bro bruh brother bang sis bestie dude man mate buddy homie", "love": "love luv", "motherloving": "motherloving", "dasar": "dasar dsr", "ah": "ah ahh ahhh aah aahh akh", "wah": "wah wahh waw wow whoa wih",
}
CANON = {a: c for c, forms in ALIASES.items() for a in forms.split()}
CANON.pop("ya")  # Indonesian "ya" (yes) is far more common in this mix than English "ya" (you)
PUNCT = {".": "<.>", ",": "<,>", "!": "<!>", "?": "<?>"}
UNK, SWEAR = "<unk>", "<swear>"


def canon(word):
    w = word.lower().replace("’", "'")
    return PUNCT[w[0]] if w[0] in PUNCT else CANON.get(w, w)


def tokenize(text):
    """[(canonical token, start, end)]"""
    return [(canon(m.group()), m.start(), m.end()) for m in WORD.finditer(text)]


MORE = 6         # how many extra letters a stretched swear can have


def stretches(form):
    """anjirrr, anjiiir: repeated last letter, or repeated last vowel."""
    out = {form: 0}
    if len(form) >= 3:
        for n in range(1, MORE + 1):
            out.setdefault(form + form[-1] * n, n)
        v = max((i for i, c in enumerate(form) if c in "aiueo"), default=None)
        if v is not None and v < len(form) - 1:
            for n in range(1, MORE + 1):
                out.setdefault(form[:v] + form[v] * n + form[v:], n)
    return list(out)
