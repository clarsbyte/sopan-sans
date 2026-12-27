"""Does the compiled font draw exactly what the model says? Compares rendered glyphs."""
import json, random, sys
from pathlib import Path

import uharfbuzz as hb

sys.path.insert(0, str(Path(__file__).parent))
from evaluate import gold
from grammar import generate
from lexicon import LEMMAS
from model import Model

ROOT = Path(__file__).parent.parent
face = hb.Face(hb.Blob.from_file_path(ROOT / "dist/SopanSans.ttf"))
font = hb.Font(face)
from fontTools.ttLib import TTFont
tt = TTFont(ROOT / "dist/SopanSans.ttf")
order = tt.getGlyphOrder()
back = {}
for c, g in tt.getBestCmap().items():
    if c < 127 or c == 0x2019:
        back.setdefault(g, chr(c))
waves = set(tt["COLR"].ColorLayers)           # a wave sits right before the letter it underlines


def drawn(text, on=True):
    buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
    hb.shape(font, buf, {"calt": on})
    gs = [(order[i.codepoint], p.x_advance) for i, p in zip(buf.glyph_infos, buf.glyph_positions)]
    drawn.marked = "".join(back.get(b[0], "?") for a, b in zip(gs, gs[1:]) if a[0] in waves)
    s = "".join(back.get(g, "" if g in waves or a == 0 and font.get_glyph_extents(order.index(g)).width == 0 else "�") for g, a in gs)
    return s


if __name__ == "__main__":
    model = Model(ROOT / "build/model.json")
    rng = random.Random(99)
    texts = [t.replace("[", "").replace("]", "") for t, _ in gold()]
    texts += [t for t, *_ in generate(3000, rng, {l: v[1].split() for l, v in LEMMAS.items()}, lambda l, s: s in LEMMAS[l][0])]
    texts += [t.upper() for t in texts[:150]] + [t.title() for t in texts[:150]]
    p = ROOT / "data/tweets_test.jsonl"
    if p.exists():
        texts += [json.loads(l)["text"] for l in open(p)]
    # long runs, stretched spellings, two swears at once
    texts += [" ".join(rng.sample(texts[:2000], 6)) for _ in range(200)]
    texts += ["anjirrr lucu banget", "what the fuuuck", "ANJIIIR keren", "shittt i forgot", "anjing babi monyet kontol lu", "assassin class glass cockpit", "scunthorpe", "pass the bass", "FUCK", "Fuck!", "fuck", "babi"]
    bad = [(t, model.soften(t), drawn(t)) for t in texts if model.soften(t) != drawn(t)]
    for t in texts:                              # squiggle under every softened word and nothing else
        want = "".join(model.rewrite(t)[1])
        drawn(t)
        if drawn.marked != want:
            bad.append((t, "squiggle " + want, "squiggle " + drawn.marked))
    print(f"font matches model on {len(texts) - len({b[0] for b in bad})}/{len(texts)} texts")
    for t, m, f in bad[:12]:
        print("  text ", t, "\n  model", m, "\n  font ", f)
    sys.exit(bool(bad))
