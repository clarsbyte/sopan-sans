"""Pack the model into soften.js and the font + model into one demo page, and the film into another. Checks JS against Python."""
import base64, json, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from lexicon import FIXED, LEMMAS, PHRASES, SENSES, SURFACE, cell
from model import LEFT_BUCKET, RIGHT_BUCKET, STATES, STRETCHED, Model, dice_value
from tokens import CANON

ROOT = Path(__file__).parent.parent
model = Model(ROOT / "build/model.json")
cells = {}
for l in LEMMAS:
    for p in [None] + [i for i, x in enumerate(PHRASES) if l in x[1].split()]:
        words = [cell(l, p, s) for s in SENSES]
        cells[f"{l}|{-1 if p is None else p}"] = [w.split("|") if w else None for w in words]
data = dict(vocab=list(model.vocab), weights=model.weights, bias=model.bias, senses=SENSES, states=STATES,
            left=LEFT_BUCKET, right=RIGHT_BUCKET, stretched=STRETCHED, surface=SURFACE, fixed=FIXED, canon=CANON, cells=cells,
            phrases=[[b.split(), ls.split(), a.split()] for b, ls, a, _ in PHRASES],
            dice={t: dice_value(t) for t in model.vocab if dice_value(t)})
js = (ROOT / "web/soften.js").read_text().replace("/*DATA*/null", json.dumps(data, separators=(",", ":"), ensure_ascii=False))
(ROOT / "dist/soften.js").write_text(js)
embed = lambda path: "data:font/woff2;base64," + base64.b64encode((ROOT / path).read_bytes()).decode()
marks = {"/*FONT*/": embed("dist/SopanSans.woff2"), "/*PLAIN*/": embed("source/film-plain.woff2"),
         "/*SOFTEN*/": js.replace("</", "<\\/"), "/*FILM*/": (ROOT / "web/film.js").read_text()}
for name, to in {"index.html": "dist", "film.html": "build"}.items():       # the page people open; the film as a page for rendering
    html = (ROOT / "web" / name).read_text()
    for mark, value in marks.items():
        html = html.replace(mark, value)
    (ROOT / to / name).write_text(html)

import random
from grammar import generate
texts = [t for t, *_ in generate(3000, random.Random(4), {l: v[1].split() for l, v in LEMMAS.items()}, lambda l, s: s in LEMMAS[l][0])]
texts += [t.title() for t in texts[:200]] + [t.upper() for t in texts[:200]]
code = "const s=require(process.argv[1]);const t=JSON.parse(require('fs').readFileSync(0));console.log(JSON.stringify(t.map(s.soften)))"
got = json.loads(subprocess.run(["node", "-e", code, str(ROOT / "dist/soften.js")], input=json.dumps(texts), capture_output=True, text=True, check=True).stdout)
bad = [(t, g, model.soften(t)) for t, g in zip(texts, got) if g != model.soften(t)]
print(f"soften.js matches the model on {len(texts) - len(bad)}/{len(texts)} texts", *bad[:3], sep="\n")
