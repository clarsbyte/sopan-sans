"""Compile the trained reader into OpenType rules inside Inter.

Invisible zero-width glyphs do the thinking. Each word gets one invisible token
glyph after its first letter. Each swear gets eight running totals, one per
meaning. Rules add the integer weights of nearby tokens to the totals, compare
them, and swap the letters for the winner's softer word, drawn with a red
squiggle. Then the invisible glyphs are removed. All of it lives in the standard features `calt` and `ccmp`.
"""
import math
import sys
from pathlib import Path

from fontTools.colorLib.builder import buildCOLR, buildCPAL
from fontTools.otlLib.builder import buildCoverage, buildLookup
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables import otTables as ot
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib.tables._g_l_y_f import Glyph

sys.path.insert(0, str(Path(__file__).parent))
from lexicon import FIXED, K, LEMMAS, PHRASES, SENSES, SURFACE, cell
from model import BUCKETS, DICE, LEFT, LEFT_BUCKET, RIGHT, RIGHT_BUCKET, STATES, STRETCHED, Model, dice_value, recase
from tokens import CANON, PUNCT, SWEAR, UNK, stretches

ROOT = Path(__file__).parent.parent
NAME = "Sopan Sans"
model = Model(ROOT / "build/model.json")
font = TTFont(ROOT / "source/inter-regular.ttf", recalcTimestamp=False)
del font["GSUB"]
if "STAT" in font:
    del font["STAT"]
cmap = font.getBestCmap()

# ---------------------------------------------------------------- glyphs
chars = "abcdefghijklmnopqrstuvwxyz'"
both = {c: [cmap[ord(c)], cmap[ord(c.upper())]] if c.isalpha() else [cmap[ord("'")], cmap[ord("’")]] for c in chars}
letters = [g for c in chars for g in both[c]]
uppers = [cmap[ord(c.upper())] for c in chars if c.isalpha()]
new = []


def glyph(name):
    if name not in font["glyf"].glyphs:
        font["glyf"].glyphs[name] = Glyph()
        font["hmtx"][name] = 0, 0
        new.append(name)
    return name


tok = {t: glyph(f"tok{i}") for t, i in model.vocab.items() if t != SWEAR}
reg = [[glyph(f"m{k}.{s}") for s in range(STATES)] for k in range(K)]
cant = [glyph(f"m{k}.no") for k in range(K)]
win = [glyph(f"m{k}.win") for k in range(K)]
dice = [glyph(f"dice{d}") for d in range(DICE)]
END, DEAD, JUNK, EMPTY = map(glyph, ("wordend", "lost", "junk", "empty"))
swears = {(l, p): glyph(f"sw.{l}" + ("" if p is None else f".{p}"))
          for l in LEMMAS for p in [None] + [i for i, x in enumerate(PHRASES) if l in x[1].split()]}
chosen, out = {}, {}
KEEP = glyph("out.keep")
for (l, p) in swears:
    for k, s in enumerate(SENSES):
        chosen[l, p, k] = glyph(f"ch.{l}.{p}.{k}")
        word = cell(l, p, s)
        for w in (word or "").split("|"):
            if w:
                out.setdefault(w, glyph(f"out.{len(out)}")) if w not in out else None
for w in FIXED.values():
    if w not in out:
        out[w] = glyph(f"out.{len(out)}")

# A piece of red squiggle for every letter width, drawn under the letter after it.
# Each piece holds a whole number of waves, so the pieces join up in any order.
EM = font["head"].unitsPerEm
SQUIGGLE, WAVE, MIDDLE, HEIGHT, PEN = (0xE5, 0x48, 0x4D), .29, -.275, .027, .042      # color, then sizes in ems


def squiggle(pen, width):
    n = max(1, round(width / (WAVE * EM))); steps = 8 * n; a, half, lap = HEIGHT * EM, PEN * EM / 2, .012 * EM

    def side(i, s):
        turn = 2 * math.pi * n / width; x = (width + 2 * lap) * i / steps - lap
        slope = a * turn * math.cos(turn * x); size = math.hypot(1, slope)
        return x - s * half * slope / size, MIDDLE * EM + a * math.sin(turn * x) + s * half / size, slope

    def curve(points):
        for (x0, y0, m0), (x1, y1, m1) in zip(points, points[1:]):
            x = (y1 - y0 + m0 * x0 - m1 * x1) / (m0 - m1) if abs(m0 - m1) > .02 else (x0 + x1) / 2
            if not min(x0, x1) <= x <= max(x0, x1):
                x = (x0 + x1) / 2
            pen.qCurveTo((x, y0 + m0 * (x - x0)), (x1, y1))
    top, low = [side(i, 1) for i in range(steps + 1)], [side(i, -1) for i in range(steps + 1)][::-1]
    pen.moveTo(top[0][:2]); curve(top); pen.lineTo(low[0][:2]); curve(low); pen.closePath()


marked, waves = {}, {}                           # letter -> the letter and the wave under it
for c in sorted({c for w in out for c in w + w.upper()}):
    g = cmap[ord(c)]; width = font["hmtx"][g][0]; wave = f"wave.{width}"
    if wave not in waves:
        for name in (wave, wave + ".red"):
            pen = TTGlyphPen(None); squiggle(pen, width)
            font["glyf"].glyphs[name] = pen.glyph(); font["glyf"].glyphs[name].recalcBounds(font["glyf"])
            font["hmtx"][name] = 0, font["glyf"].glyphs[name].xMin; new.append(name)
        waves[wave] = [(wave + ".red", 0)]
    marked[g] = [wave, g]
first = {g: glyph(f"first.{g}") for g in marked}                # stands for the pair until the very end
visible = {n for w, ls in waves.items() for n in (w, ls[0][0])}
font["COLR"], font["CPAL"] = buildCOLR(waves, version=0), buildCPAL([[(*(v / 255 for v in SQUIGGLE), 1)]])
low = round((MIDDLE - HEIGHT - PEN) * -EM)                                             # room for it under the line
font["hhea"].descent, font["OS/2"].sTypoDescender = min(font["hhea"].descent, -low), min(font["OS/2"].sTypoDescender, -low)
font["OS/2"].usWinDescent = max(font["OS/2"].usWinDescent, low)

font.setGlyphOrder([g for g in font.getGlyphOrder() if g not in set(new)] + new)
font["maxp"].numGlyphs = len(font.getGlyphOrder())
rev = font.getReverseGlyphMap(rebuild=True)

gdef = font["GDEF"].table
defs = gdef.GlyphClassDef.classDefs
for g in font.getGlyphOrder():
    defs.setdefault(g, 1)
defs.update({g: 3 for g in new if g != EMPTY})
gdef.Version = 0x00010002 if gdef.Version < 0x00010002 else gdef.Version
if not getattr(gdef, "MarkGlyphSetsDef", None):
    gdef.MarkGlyphSetsDef = ot.MarkGlyphSetsDef()
    gdef.MarkGlyphSetsDef.MarkSetTableFormat = 1
    gdef.MarkGlyphSetsDef.Coverage = []

# ---------------------------------------------------------------- rule helpers
lookups, active = [], []


def marks_only(glyphs):
    """See only these invisible glyphs; every letter and space is skipped."""
    sets = gdef.MarkGlyphSetsDef.Coverage
    sets.append(cov(glyphs))
    return len(sets) - 1


_cov = {}


def cov(glyphs):
    key = tuple(sorted(set(glyphs), key=rev.get))
    if key not in _cov:
        _cov[key] = buildCoverage(key, rev)
    return _cov[key]


def add(subtables, see=None, letters_too=False, run=False):
    flag = 0 if see is None else (0x10 if letters_too else 0x16)
    lk = buildLookup(subtables, flags=flag, markFilterSet=see, table="GSUB", extension=True)
    lookups.append(lk)
    if run:
        active.append(len(lookups) - 1)
    return len(lookups) - 1


def single(mapping, **kw):
    st = ot.SingleSubst(); st.mapping = dict(mapping)
    return add([st], **kw)


def multiple(mapping, **kw):
    st = ot.MultipleSubst(); st.mapping = {k: list(v) for k, v in mapping.items()}
    return add([st], **kw)


def act(index, lookup):
    r = ot.SubstLookupRecord(); r.SequenceIndex, r.LookupListIndex = index, lookup
    return r


def ctx(before, here, after, actions):
    """before is nearest-first."""
    st = ot.ChainContextSubst(); st.Format = 3
    st.BacktrackCoverage, st.InputCoverage, st.LookAheadCoverage = [cov(x) for x in before], [cov(x) for x in here], [cov(x) for x in after]
    st.BacktrackGlyphCount, st.InputGlyphCount, st.LookAheadGlyphCount = len(before), len(here), len(after)
    st.SubstLookupRecord = [act(*a) for a in actions]; st.SubstCount = len(actions)
    return st


def classdef(groups):
    cd = ot.ClassDef(); cd.classDefs = {g: i for i, gs in enumerate(groups, 1) for g in gs}
    return cd


def class_rules(input_groups, look_groups, rules, first):
    """rules: {first class: [(input classes after the first, lookahead classes, actions)]}"""
    st = ot.ChainContextSubst(); st.Format = 2
    st.BacktrackClassDef, st.InputClassDef, st.LookAheadClassDef = classdef([]), classdef(input_groups), classdef(look_groups)
    st.Coverage = cov(first)
    st.ChainSubClassSet = [None] * (len(input_groups) + 1)
    for c, rs in rules.items():
        cs = ot.ChainSubClassSet(); cs.ChainSubClassRule = []
        for more, look, actions in rs:
            r = ot.ChainSubClassRule()
            r.Backtrack, r.Input, r.LookAhead = [], list(more), list(look)
            r.SubstLookupRecord = [act(*a) for a in actions]
            cs.ChainSubClassRule.append(r)
        st.ChainSubClassSet[c] = cs
    return st


# ---------------------------------------------------------------- 1. find the words
add_end = multiple({g: [g, END] for g in letters})
add([ctx([], [letters], [letters], []), ctx([], [letters], [], [(0, add_end)])], run=True)
punct = {cmap[ord(c)]: tok[t] for c, t in PUNCT.items() if t in tok}
add_punct = multiple({g: [g, t] for g, t in punct.items()})
stops = [cmap[ord(c)] for c in PUNCT]
see_end = marks_only([END])
add([ctx([stops], [stops], [], []), ctx([], [list(punct)], [], [(0, add_punct)])], see=see_end, letters_too=True, run=True)

payload = {}                                    # spelling -> invisible glyphs to insert
for t in model.vocab:
    if t[0] != "<":
        payload[t] = (tok[t],)
for alias, c in CANON.items():
    if c in model.vocab:
        payload[alias] = (tok[c],)
for f, soft in FIXED.items():
    for s in stretches(f):
        payload[s] = (out[soft], tok.get(s, tok[UNK]))
for s, f in STRETCHED.items():
    if f in SURFACE:
        l = SURFACE[f]
        payload[s] = (swears[l, None], dice[0], *(reg[k][v] if v >= 0 else cant[k] for k, v in enumerate(model.bias[l])))
payload = {w: p for w, p in payload.items() if all(c in chars for c in w)}

code = {c: i for i, c in enumerate(chars, 1)}
slots = {}                                       # initial letter -> its distinct payloads
for w, p in payload.items():
    slots.setdefault(w[0], {}).setdefault(p, len(slots[w[0]]))
tag = []
for j in range(max(map(len, slots.values()))):
    tag.append(multiple({g: [*p, g] if len(p) > 1 else [g, *p] for c, ps in slots.items() for p, i in ps.items() if i == j for g in both[c]}))
tag_unknown = multiple({g: [g, tok[UNK]] for g in letters})
rules = {c: [] for c in code.values()}
for w, p in sorted(payload.items(), key=lambda x: (-len(x[0]), x[0])):
    rules[code[w[0]]].append(([], [code[c] for c in w[1:]] + [len(chars) + 1], [(0, tag[slots[w[0]][p]])]))
for rs in rules.values():
    rs.append(([], [], [(0, tag_unknown)]))
groups = [both[c] for c in chars]
add([ctx([letters], [letters], [], [])]
    + [class_rules(groups, groups + [[END]], {code[c]: rules[code[c]]}, both[c]) for c in chars],
    see=see_end, letters_too=True, run=True)

# ---------------------------------------------------------------- 2. set phrases
words = list(tok.values())
all_swears = list(swears.values())
see = marks_only(words + all_swears)
subs = []
for n, (before, lemmas, after, _) in enumerate(PHRASES):
    ls = lemmas.split()
    lk = single({swears[l, None]: swears[l, n] for l in ls})
    side = lambda text: [all_swears if w == "<swear>" else [tok[w]] for w in text.split()]
    subs.append(ctx(side(before)[::-1], [[swears[l, None] for l in ls]], side(after), [(0, lk)]))
add(subs, see=see, run=True)

# ---------------------------------------------------------------- 3. add up the evidence
flat = [g for r in reg for g in r]
bump = {v: single({reg[k][s]: reg[k][max(0, min(STATES - 1, s + v))] for k in range(K) for s in range(STATES)})
        for v in range(-7, 8) if v}
for k in range(K):
    mine = reg[k] + [cant[k]]
    see, anyword = marks_only(words + mine), words + mine
    for side, reach, bucket in (("L", LEFT, LEFT_BUCKET), ("R", RIGHT, RIGHT_BUCKET)):
        for d in range(reach):
            by = {}
            for t, i in model.vocab.items():
                v = model.weights[bucket[d]][i][k]
                if v:
                    by.setdefault(v, []).extend(mine if t == SWEAR else [tok[t]])
            path = [[anyword] * d + [gs] for gs in by.values()]
            if by:
                add([ctx(p if side == "L" else [], [reg[k]], p if side == "R" else [], [(0, bump[v])]) for v, p in zip(by, path)], see=see, run=True)

roll = {v: single({dice[d]: dice[(d + v) % DICE] for d in range(DICE)}) for v in range(1, DICE)}
see = marks_only(words + dice)
for d in range(LEFT):
    by = {}
    for t, g in tok.items():
        if dice_value(t):
            by.setdefault(dice_value(t), []).append(g)
    add([ctx([words + dice] * d + [gs], [dice], [], [(0, roll[v])]) for v, gs in by.items()], see=see, run=True)

# ---------------------------------------------------------------- 4. highest total wins
lose = single({g: DEAD for g in flat})
see = marks_only(flat + cant + [DEAD])
slot = [reg[k] + [cant[k], DEAD] for k in range(K)]
subs = []
for j in range(K):
    for s in range(STATES):
        for i in range(K):
            if i < j:       # ties go to the earlier meaning
                subs.append(ctx([slot[m] for m in range(j - 1, i, -1)] + [reg[i][s:]], [[reg[j][s]]], [], [(0, lose)]))
            elif i > j and s + 1 < STATES:
                subs.append(ctx([], [[reg[j][s]]], [slot[m] for m in range(j + 1, i)] + [reg[i][s + 1:]], [(0, lose)]))
add(subs, see=see, run=True)
single({reg[k][s]: win[k] for k in range(K) for s in range(STATES)}, run=True)

pick = [single({swears[key]: chosen[(*key, k)] for key in swears}) for k in range(K)]
add([ctx([], [all_swears], [[win[k]]], [(0, pick[k])]) for k in range(K)], see=marks_only(all_swears + win), run=True)
final = []
for d in range(DICE):
    m = {}
    for (l, p, k), g in chosen.items():
        w = cell(l, p, SENSES[k])
        m[g] = out[w.split("|")[d % len(w.split("|"))]] if w else KEEP
    final.append(single(m))
add([ctx([], [list(chosen.values())], [[dice[d]]], [(0, final[d])]) for d in range(DICE)], see=marks_only(list(chosen.values()) + dice), run=True)

# ---------------------------------------------------------------- 5. swap letters, clean up
outs = list(out.values())
trash = [g for g in new if g not in set(outs) | visible | set(first.values()) | {JUNK, EMPTY} and not g.startswith("ch.") and not g.startswith("sw.")]
single({g: JUNK for g in trash}, run=True)


def tidy(glyphs, runs):
    st = ot.LigatureSubst(); st.ligatures = {}
    for g in glyphs:
        st.ligatures[g] = []
        for n in sorted(runs, reverse=True):
            lig = ot.Ligature(); lig.LigGlyph, lig.Component, lig.CompCount = g, [JUNK] * n, n + 1
            st.ligatures[g].append(lig)
    add([st], run=True)


tidy(letters + outs + stops, [1, 2, K + 1])


def deal(word, n):
    """Spread the new word over the n typed letters so the caret still moves through it."""
    m = len(word)
    if m <= n:
        return list(word) + [""] * (n - m)
    cut = [0] + [1 + round(i * (m - 1) / (n - 1)) for i in range(n)]
    return [word[a:b] for a, b in zip(cut, cut[1:])]


slice_lookup = {}


def draw(piece):
    if piece not in slice_lookup:
        gs = [g for c in piece for g in marked[cmap[ord(c)]]] or [EMPTY]
        slice_lookup[piece] = multiple({g: gs for g in letters}) if len(gs) > 1 else single({g: gs[0] for g in letters})
    return slice_lookup[piece]


options = {}
for (l, p) in swears:
    for k in SENSES:
        options.setdefault(l, set()).update((cell(l, p, k) or "").split("|"))
# The marker and the first typed letter merge into the first new letter, keeping its case.
merges = {}


def merge(marker, typed, to):
    if to not in merges:
        st = ot.LigatureSubst(); st.ligatures = {}
        merges[to] = (add([st]), st.ligatures)
    index, table = merges[to]
    ligs = table.setdefault(marker, [])
    for g, new_glyph in zip(both[typed], (first[cmap[ord(to)]], first[cmap[ord(to.upper())]])):
        if all(x.Component != [g] for x in ligs):
            lig = ot.Ligature(); lig.LigGlyph, lig.Component, lig.CompCount = new_glyph, [g], 2
            ligs.append(lig)
    return index


chunks = lambda rs, n=300: [rs[i:i + n] for i in range(0, len(rs), n)]      # stay under 64 KB per table
ABC = chars[:-1]
subs = []
for caps in (True, False):                       # ALL CAPS first, then any other casing
    rules = {}
    for s, f in sorted(STRETCHED.items(), key=lambda x: (-len(x[0]), x[0])):
        for w in options[SURFACE[f]] if f in SURFACE else {FIXED[f]}:
            if w:
                pieces = deal(recase(s.upper() if caps else s, w, f), len(s))
                actions = [(i, draw(x)) for i, x in enumerate(pieces, 1)][:0:-1] + [(0, merge(out[w], s[0], pieces[0].lower()))]
                rules.setdefault(27 + outs.index(out[w]), []).append(([ABC.index(c) + 1 for c in s], [], actions))
    groups = [[both[c][1]] if caps else both[c] for c in ABC] + [[g] for g in outs]
    subs += [class_rules(groups, [], {c: part}, [outs[c - 27]]) for c, rs in rules.items() for part in chunks(rs)]
add(subs, run=True)
single({KEEP: JUNK, **{g: JUNK for g in outs}}, run=True)
st = ot.LigatureSubst(); st.ligatures = {JUNK: []}
for n in (K + 1, 0):
    for g in letters + list(first.values()):
        lig = ot.Ligature(); lig.LigGlyph, lig.Component, lig.CompCount = g, [JUNK] * n + [g], n + 2
        st.ligatures[JUNK].append(lig)
add([st], run=True)
multiple({first[g]: pair for g, pair in marked.items()}, run=True)

# ---------------------------------------------------------------- tables
gsub = newTable("GSUB"); gsub.table = t = ot.GSUB(); t.Version = 0x00010000
t.LookupList = ot.LookupList(); t.LookupList.Lookup = lookups; t.LookupList.LookupCount = len(lookups)
t.FeatureList = ot.FeatureList(); t.FeatureList.FeatureRecord = []
FEATURES = ("calt", "ccmp")                      # some apps (Photopea) switch calt off; ccmp is always on. Same rules, so they run once.
for name in FEATURES:
    fr = ot.FeatureRecord(); fr.FeatureTag = name; fr.Feature = ot.Feature()
    fr.Feature.FeatureParams, fr.Feature.LookupListIndex, fr.Feature.LookupCount = None, active, len(active)
    t.FeatureList.FeatureRecord.append(fr)
t.FeatureList.FeatureCount = len(FEATURES)
t.ScriptList = ot.ScriptList(); t.ScriptList.ScriptRecord = []
for script in ("DFLT", "latn"):
    sr = ot.ScriptRecord(); sr.ScriptTag = script; sr.Script = ot.Script()
    ls = ot.DefaultLangSys(); ls.ReqFeatureIndex, ls.FeatureIndex, ls.FeatureCount, ls.LookupOrder = 0xFFFF, list(range(len(FEATURES))), len(FEATURES), None
    sr.Script.DefaultLangSys, sr.Script.LangSysRecord, sr.Script.LangSysCount = ls, [], 0
    t.ScriptList.ScriptRecord.append(sr)
t.ScriptList.ScriptCount = 2
font["GSUB"] = gsub
gdef.MarkGlyphSetsDef.MarkSetCount = len(gdef.MarkGlyphSetsDef.Coverage)

names = font["name"]
names.names = [n for n in names.names if n.nameID in (0, 13, 14)]
for i, v in {1: NAME, 2: "Regular", 3: "SopanSans-1.0", 4: f"{NAME} Regular", 5: "Version 1.000", 6: "SopanSans-Regular",
             10: "Softens English and Indonesian swearing by reading the words around it. Outlines from Inter."}.items():
    names.setName(v, i, 3, 1, 0x409)
font["post"].formatType = 3.0
(ROOT / "dist").mkdir(exist_ok=True)
font.save(ROOT / "dist/SopanSans.ttf")
font.flavor = "woff2"
font.save(ROOT / "dist/SopanSans.woff2")
print(len(new) - len(visible), "invisible glyphs,", len(waves), "squiggle pieces,", len(lookups), "lookups,", len(active), "run in order;",
      *(f"{p.name} {p.stat().st_size / 1e6:.2f} MB" for p in sorted((ROOT / 'dist').glob('Sopan*'))))
