"""Accuracy on the hand-written set, held-out teacher sentences and real tweets."""
import json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from lexicon import SURFACE
from model import STRETCHED, Model
from tokens import tokenize

ROOT = Path(__file__).parent.parent


def gold():
    for line in open(ROOT / "data/gold.tsv"):
        line = line.rstrip("\n")
        if line and not line.startswith("#"):
            text, want = line.split("\t")
            yield text, set(want.split("|"))


def predict_marked(model, text):
    """Meanings for each [bracketed] swear."""
    plain, spots = "", []
    for part in re.split(r"(\[.*?\])", text):
        if part.startswith("["):
            spots.append(len(plain))
            part = part[1:-1]
        plain += part
    toks = tokenize(plain)
    return plain, [model.sense(toks, i, SURFACE[STRETCHED[t]]) for i, (t, a, b) in enumerate(toks) if a in spots]


def on_rows(model, rows, key):
    ok = 0
    for r in rows:
        toks = tokenize(r["text"])
        i = next((i for i, t in enumerate(toks) if t[1] == r["start"]), None)
        r["pred"] = model.sense(toks, i, r["lemma"]) if i is not None else None
        ok += r["pred"] == r[key]
    return ok


def main(verbose=True):
    model = Model(ROOT / "build/model.json")
    n = ok = 0
    for text, want in gold():
        plain, got = predict_marked(model, text)
        good = all(g in want for g in got)
        n, ok = n + 1, ok + good
        if not good and verbose:
            print("  miss", text, "| want", "/".join(want), "got", got, "->", model.soften(plain))
    print(f"hand-written: {ok}/{n}")
    held = ROOT / "build/heldout.jsonl"
    if held.exists():
        rows = [json.loads(l) for l in open(held) if l.strip()]
        for src in ("en", "id"):
            sub = [r for r in rows if r["src"] == src]
            good = on_rows(model, sub, "teacher")
            print(f"held-out generated {src}: {good}/{len(sub)} = {good / len(sub):.0%}")
    if (ROOT / "data/tweets_test.jsonl").exists():
        code = dict(T="THING", M="MAD", B="BANTER", O="OOPS", W="WOW", G="TAG", V="VERY", K="KEEP")
        labels = json.load(open(ROOT / "data/tweets_labels.json"))
        rows = [json.loads(l) for l in open(ROOT / "data/tweets_test.jsonl")]
        for part in ("dev", "final") if "--final" in sys.argv else ("dev",):
            for src in ("tweet-en", "tweet-id"):
                sub, good, softened, swears, misses = [r for r in rows if r["src"] == src], 0, 0, 0, []
                want = {int(i): {code[c] for c in v} for i, v in labels[part][src].items()}
                on_rows(model, [sub[i] for i in want], "teacher")
                for i, w in want.items():
                    good += sub[i]["pred"] in w
                    if "KEEP" not in w:
                        swears += 1
                        softened += sub[i]["pred"] != "KEEP"
                    if sub[i]["pred"] not in w:
                        misses.append(f"    {i} {sub[i]['text'][sub[i]['start']:sub[i]['end']]}: {sub[i]['pred']} not {'/'.join(sorted(w))}")
                most = max(code.values(), key=lambda s: sum(s in w for w in want.values()))
                print(f"real {part} {src}: right meaning {good}/{len(want)} = {good / len(want):.0%} (always {most}: "
                      f"{sum(most in w for w in want.values()) / len(want):.0%}); real swears softened {softened}/{swears}")
                if "-v" in sys.argv and part == "dev":
                    print("\n".join(misses))
    return ok, n


if __name__ == "__main__":
    main()
