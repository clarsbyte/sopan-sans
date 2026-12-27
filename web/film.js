// The film: one line of text on cream, being typed and edited. paint(t) draws any moment from scratch.
// The softer words and their squiggles come out of the real font.
const Film = (() => {
  const W = 1920, H = 640, FPS = 60, BASE = 372, BIG = 190, WIDE = 1640;
  const C = { cream: "#fcf5e6", ink: "#12101a", soft: "#6d685c", red: "#e5484d", select: "#bfdcf9" };
  const PLAIN = "FilmPlain", SOPAN = "Sopan Sans";
  const clamp = v => Math.max(0, Math.min(1, v));
  const smooth = (t, a, d) => { const u = clamp((t - a) / d); return u * u * u * (10 - 15 * u + 6 * u * u); };
  const arrive = (t, a, d) => 1 - (1 - clamp((t - a) / d)) ** 3;
  const ROLL = .3, KEY = .062;

  let g;
  const font = (size, family) => { g.font = `${size}px "${family}", sans-serif`; };
  const width = (s, size, family = PLAIN) => { font(size, family); return g.measureText(s).width; };

  // ---- the script: every keystroke, as a list of moments
  const states = [], morphs = [], notes = [], frames = [];
  let T = 0, pre = "", raw = "", post = "", swear = "", line = 0;
  const push = more => states.push({ t: T, line, pre, raw, post, swear, key: T, ...more });
  const keys = (s, put) => { for (const c of s) { put(c); push(); T += KEY * (c === " " ? 1.25 : 1); } };
  const note = s => { quiet(); notes.push({ t: T, s, end: Infinity }); };
  const quiet = () => { if (notes.length && notes.at(-1).end === Infinity) notes.at(-1).end = T; };
  function read(before, after) {        // what the font makes of the whole line
    const all = before + swear + after, soft = Sopan.soften(all).slice(before.length, all.length && Sopan.soften(all).length - after.length);
    return { all, at: before.length, word: soft, marked: soft !== swear };
  }
  function select(a, b) { push({ sel: [a, b] }); T += .34; }
  const beat = (n = 1) => { T = Math.ceil(T * 2 / n - 1e-6) * n / 2; };      // the music is 120 beats a minute, and every swap lands on one
  function type(before, bad, after, why) {
    if (states.length) { quiet(); select(0, 1e3); }
    line++; [pre, raw, post, swear] = ["", "", "", bad];
    const now = read(before, after);
    frames.push({ t: T, jump: true, text: before + bad + after });
    keys(before, c => pre += c);
    keys(bad, c => raw += c);
    if (!bad) return;
    const done = T; keys(after, c => post += c); T = Math.max(done + .42, T + .15); beat();
    morphs.push({ t: T, line, red: done, from: { word: bad }, to: now });
    frames.push({ t: T, text: before + now.word + after });
    T += ROLL + .1; note(why); T += 1.15;
  }
  function edit(old, fresh, why) {      // change the words before the swear and let it react
    const last = morphs.at(-1).to;
    quiet(); select(0, old.length);
    const rest = pre.slice(old.length), now = read(fresh + rest, post);
    let typed = "";
    frames.push({ t: T, text: fresh + rest + now.word + post });
    for (const c of fresh) { typed += c; pre = typed + rest; push({ caret: typed.length }); T += KEY * 1.1; }
    T += .22; beat(); morphs.push({ t: T, line, from: last, to: now }); T += ROLL + .15; note(why); T += 1.4;
  }
  let DURATION = 0;
  function write() {
    pre = "Sopan Sans"; frames.push({ t: 0, jump: true, text: pre }); push(); note("sopan means polite in Indonesian"); T = 2;
    type("kok gitu ", "anjir", "", "slang, like “bro”");
    type("wkwk ah ", "anjing", " lu", "joking");
    edit("wkwk", "gue marah.", "same words, but angry");
    type("ah ", "babi", "", "babi means pig, here it’s a swear");
    edit("ah", "lu mau makan", "“want to eat pork?” so it stays");
    type("what the ", "fuck", "", "surprise");
    edit("what", "where", "same swear, different softer word");
    type("", "shit", " i forgot my keys", "oops");
    type("this ", "shit", " is annoying", "same swear, but here it’s a thing");
    type("this is so ", "fucking", " good", "excited");
    type("Sopan Sans", "", "", ""); T += .1; note("sopan means polite in Indonesian"); T = states.at(-1).t + 2.2; beat(4);
    DURATION = T;
  }

  // ---- drawing
  const last = (list, t) => list.findLast(x => x.t <= t);
  function view(t) {                    // size and left edge of the line, eased when the line changes length
    const n = frames.findLastIndex(f => f.t <= t);
    const fit = f => { const w = width(f.text, 100) / 100, size = Math.min(BIG, WIDE / w); return [size, (W - w * size) / 2]; };
    const go = i => {
      const now = fit(frames[i]);
      if (frames[i].jump) return now;
      const p = smooth(Math.min(t, frames[i + 1]?.t ?? t), frames[i].t, .5), was = go(i - 1);
      return now.map((v, k) => was[k] + (v - was[k]) * p);
    };
    return go(n);
  }
  const put = (s, x, y, size, color = C.ink, family = PLAIN) => { font(size, family); g.fillStyle = color; g.fillText(s, x, y); };
  function clip(x, y, w, h, draw) { g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip(); draw(); g.restore(); }
  const mix = (a, b, p) => `rgb(${[1, 3, 5].map(i => Math.round(parseInt(a.slice(i, i + 2), 16) * (1 - p) + parseInt(b.slice(i, i + 2), 16) * p))})`;
  function wave(v, x, size, a, b) {     // the font's own squiggle, uncovered from a to b
    if (!v.marked || b <= a) return;
    const w = width(v.word, size) + size * .06, from = x - size * .03;
    clip(from + w * a, BASE + size * .2, w * (b - a), size * .16, () => put(v.all, x - width(v.all.slice(0, v.at), size), BASE, size, C.ink, SOPAN));
  }

  function draw(t) {
    g.fillStyle = C.cream; g.fillRect(0, 0, W, H);
    const s = last(states, t), m = morphs.findLast(x => x.t <= t && x.line === s.line), next = morphs.find(x => x.line === s.line);
    const [size, x] = view(t), wp = width(s.pre, size);
    let ww = 0;
    const p = m ? smooth(t, m.t, ROLL) : 0;
    if (m) ww = width(m.from.word, size) * (1 - p) + width(m.to.word, size) * p; else if (s.raw) ww = width(s.raw, size);
    const total = wp + ww + width(s.post, size), at = x + wp;
    if (s.sel) {
      const end = Math.min(total, s.sel[1] >= 1e3 ? total : width(s.pre.slice(0, s.sel[1]), size));
      g.fillStyle = C.select; g.beginPath(); g.roundRect(x - 6, BASE - size * .93, (end + 12) * arrive(t, s.t, .2), size * 1.26, 8); g.fill();
    }
    put(s.pre, x, BASE, size);
    if (m && p < 1) {
      const h = size * 1.24, w = Math.max(width(m.from.word, size), width(m.to.word, size));
      clip(at - 4, BASE - size, w + 8, h, () => {
        put(m.from.word, at, BASE - p * h, size, m.red ? C.red : C.ink); put(m.to.word, at, BASE + (1 - p) * h, size);
      });
      wave(m.from, at, size, smooth(t, m.t - .02, .16), 1);
    } else if (m) { put(m.to.word, at, BASE, size); wave(m.to, at, size, 0, smooth(t, m.t + ROLL, .32)); }
    else if (s.raw) put(s.raw, at, BASE, size, next && s.raw === s.swear ? mix(C.ink, C.red, smooth(t, next.red - .04, .12)) : C.ink);
    if (s.post) put(s.post, at + ww, BASE, size);
    if (!s.sel && (t - s.key) % 1.1 < .6) {
      const c = s.caret !== undefined && t - s.key < .5 ? width(s.pre.slice(0, s.caret), size) : total;
      g.fillStyle = C.ink; g.fillRect(x + c + size * .035, BASE - size * .8, size * .028, size * 1.02);
    }
    for (const n of notes) {
      const a = n.t === 0 ? 1 : arrive(t, n.t, .3), z = 1 - clamp((t - n.end) / .15);
      if (t < n.t || z <= 0) continue;
      g.globalAlpha = a * z; g.textAlign = "center"; put(n.s, W / 2, 542 + (1 - a) * 14, 44, C.soft); g.textAlign = "left"; g.globalAlpha = 1;
    }
  }

  function paint(t, canvas) {
    g = canvas.getContext("2d"); g.save();
    try {
      g.resetTransform(); g.clearRect(0, 0, canvas.width, canvas.height);
      const s = Math.min(canvas.width / W, canvas.height / H);
      g.setTransform(s, 0, 0, s, (canvas.width - W * s) / 2, (canvas.height - H * s) / 2);
      g.textBaseline = "alphabetic"; g.fontKerning = "normal"; draw(((t % DURATION) + DURATION) % DURATION);
    } finally { g.restore(); }
  }
  const ready = Promise.all([PLAIN, SOPAN].map(f => document.fonts.load(`40px "${f}"`))).then(write);
  return { width: W, height: H, fps: FPS, get duration() { return DURATION; }, ready, paint,
    get moments() { return { states: states.length, morphs: morphs.map(m => [m.t, m.from.word, m.to.word]), notes: notes.map(n => [n.t, n.s]) }; },
    renderAt(seconds, target = document.querySelector("canvas")) {
      paint(Math.round(Math.max(0, seconds) * FPS) % Math.round(DURATION * FPS) / FPS, target); return target;
    } };
})();
window.d3Motion = Film;
