// The same model as the font, for when you need the text itself to change.
// Usage: soften("kok gitu anjir") -> "kok gitu cuy"
const Sopan = (() => {
  const D = /*DATA*/null;
  const vocab = new Map(D.vocab.map((t, i) => [t, i]));
  const K = D.senses.length, UNK = 0, SWEAR = 1;
  const own = (o, k) => Object.prototype.hasOwnProperty.call(o, k) ? o[k] : undefined;
  const canon = w => {
    w = w.toLowerCase().replaceAll("’", "'");
    return ".,!?".includes(w[0]) ? `<${w[0]}>` : own(D.canon, w) ?? w;
  };
  const lemmaOf = t => { const f = own(D.stretched, t); return f && own(D.surface, f); };
  const id = t => lemmaOf(t) ? SWEAR : vocab.get(t) ?? UNK;

  function sense(toks, i, lemma) {
    const near = [];
    for (let d = 0; d < D.left.length && i - 1 - d >= 0; d++) near.push(D.weights[D.left[d]][id(toks[i - 1 - d].t)]);
    for (let d = 0; d < D.right.length && i + 1 + d < toks.length; d++) near.push(D.weights[D.right[d]][id(toks[i + 1 + d].t)]);
    let best = -1, top = -1;
    D.bias[lemma].forEach((s, k) => {
      if (s < 0) return;
      for (const w of near) s = Math.max(0, Math.min(D.states - 1, s + w[k]));
      if (s > top) { top = s; best = k; }
    });
    return best;
  }

  function phrase(toks, i, lemma) {
    const same = (j, want) => j >= 0 && j < toks.length && (want === "<swear>" ? !!lemmaOf(toks[j].t) : toks[j].t === want);
    return D.phrases.findIndex(([b, ls, a]) => ls.includes(lemma) &&
      b.every((w, j) => same(i - b.length + j, w)) && a.every((w, j) => same(i + 1 + j, w)));
  }

  function recase(typed, word, form) {
    const extra = typed.length - form.length;
    if (extra > 0 && typed.at(-1).toLowerCase() === typed.at(-2).toLowerCase()) word += word.at(-1).repeat(extra);
    if (typed.length > 1 && typed === typed.toUpperCase()) return word.toUpperCase();
    return typed[0] !== typed[0].toLowerCase() ? word[0].toUpperCase() + word.slice(1) : word;
  }

  // [{start, end, typed, word}] for every swear that gets softened.
  // Reads one line at a time, because that is all a font can see.
  function find(text) {
    let at = 0;
    return text.split("\n").flatMap(line => {
      const hits = findInLine(line).map(h => ({ ...h, start: h.start + at, end: h.end + at }));
      at += line.length + 1;
      return hits;
    });
  }

  function findInLine(text) {
    const toks = [...text.matchAll(/[A-Za-z'’]+|[.,!?]+/g)].map(m => ({ t: canon(m[0]), a: m.index, b: m.index + m[0].length }));
    const hits = [];
    toks.forEach((tok, i) => {
      const form = own(D.stretched, tok.t);
      if (!form) return;
      let word = own(D.fixed, form);
      if (!word) {
        const lemma = D.surface[form];
        const options = D.cells[`${lemma}|${phrase(toks, i, lemma)}`][sense(toks, i, lemma)];
        if (!options) return;
        const roll = toks.slice(Math.max(0, i - D.left.length), i).reduce((n, x) => n + (own(D.dice, x.t) ?? 0), 0) % 4;
        word = options[roll % options.length];
      }
      const typed = text.slice(tok.a, tok.b);
      hits.push({ start: tok.a, end: tok.b, typed, word: recase(typed, word, form) });
    });
    return hits;
  }

  function soften(text) {
    let out = "", last = 0;
    for (const h of find(text)) { out += text.slice(last, h.start) + h.word; last = h.end; }
    return out + text.slice(last);
  }
  return { soften, find };
})();
if (typeof module !== "undefined") module.exports = Sopan;
