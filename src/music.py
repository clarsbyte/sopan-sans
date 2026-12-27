"""Write the film's music from scratch: 120 beats a minute, C major, a chime on every word swap. Used by render_film.py."""
import wave

import numpy as np

SR, BEAT = 44100, .5
rng = np.random.default_rng(3)
hz = lambda note: 440 * 2 ** ((note - 69) / 12)
CHORDS = [(48, [60, 64, 67, 72]), (43, [59, 62, 67, 71]), (45, [60, 64, 69, 72]), (41, [60, 65, 69, 72])]      # C G Am F: bass, notes
RIFF = [(0, 3), (.75, 2), (1.5, 1), (2, 3), (2.75, 2), (3.5, 0)]                                                # beat in the bar, chord note
TUNE = [[(0, 76), (.5, 79), (1.5, 76), (2, 74), (3, 72)], [(0, 74), (.5, 79), (1.5, 74), (2.5, 71)],
        [(0, 72), (.5, 76), (1.5, 81), (2, 79), (3, 76)], [(0, 77), (.5, 76), (1.5, 72), (2.5, 74), (3.5, 76)]]


def shape(n, attack, decay):
    t = np.arange(n) / SR
    return np.minimum(1, t / attack) * np.exp(-t / decay) * np.minimum(1, (n - np.arange(n)) / (.01 * SR))


def tone(note, seconds, partials, attack=.002, decay=.2):
    """partials: (multiple of the pitch, loudness, how much faster it fades)"""
    n = int(seconds * SR); t = np.arange(n) / SR
    return sum(a * np.sin(2 * np.pi * hz(note) * m * t) * shape(n, attack, decay / f) for m, a, f in partials if hz(note) * m < 16000)


def noise(seconds, low, high, decay):
    n = int(seconds * SR); f = np.fft.rfft(rng.standard_normal(n)); at = np.fft.rfftfreq(n, 1 / SR)
    f *= 1 / (1 + (low / np.maximum(at, 1)) ** 6) / (1 + (at / high) ** 6)
    x = np.fft.irfft(f, n)
    return x / np.abs(x).max() * shape(n, .001, decay)


marimba = lambda n: tone(n, .6, [(1, 1, 1), (4, .28, 3), (10, .06, 8)], decay=.17)
piano = lambda n: tone(n, .4, [(k, 1 / k ** .9, 1 + k * .1) for k in range(1, 15)], .003, .16)
bass = lambda n, s: tone(n, s, [(k, 1 / k ** 1.5, 1 + k * .3) for k in range(1, 7)], .005, .3)
lead = lambda n: tone(n, .7, [(1, 1, 1), (2, .5, 1.3), (3, .3, 1.6), (4, .15, 2), (5, .12, 2.5), (7, .06, 3)], .004, .24)
bell = lambda n: tone(n, 1.4, [(1, 1, 1), (2.76, .35, 2), (5.4, .15, 4)], .001, .38)


def kick():
    n = int(.32 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * (48 * t + 105 * .032 * (1 - np.exp(-t / .032)))) * shape(n, .001, .12)


def compose(seconds, swaps):
    size = int(seconds * SR); parts = {k: np.zeros((2, size)) for k in ("drums", "music", "wet")}

    def put(part, at, sound, level, pan=0, wet=0.):
        i = int(round(at * SR)); s = sound[:max(0, size - i)] * level; sides = np.array([[min(1, 1 - pan)], [min(1, 1 + pan)]])
        parts[part][:, i:i + len(s)] += s * sides
        if wet:
            parts["wet"][:, i:i + len(s)] += s * sides * wet
    bars, k = int(seconds / 2), kick()
    clap = sum(np.pad(noise(.2, 900, 5000, .05), (d, 900 - d)) for d in (0, 420, 850)) / 2
    drop, rest, end = 2, int(seconds / 2 * .4), bars - 1        # first full bar, the quiet bar, the last chord
    for b in range(bars):
        at = b * 2; root, notes = CHORDS[b % 4]; full = drop <= b < end and b != rest
        if b == end:
            for i, n in enumerate((60, 64, 67, 72, 76)):
                put("music", at + i * .03, bell(n), .2, (i - 2) * .2, .6)
            put("music", at, bass(36, 1.4), .5); put("drums", at, k, .9); put("drums", at, noise(1.5, 5000, 15000, .4), .13, 0, .4)
            break
        for i, (beat, which) in enumerate(RIFF):
            put("music", at + beat * BEAT, marimba(notes[which] + 12), .26 if full else .34, (-1) ** i * .3, .3)
        if b >= 1:
            for e in range(8):
                put("drums", at + e * BEAT / 2, noise(.09, 7500, 16000, .035 if e % 2 else .015), .42 if e % 2 else .22, .2, .1)
        if b in (drop - 1, rest):                                 # snare roll into the next bar
            for e in range(8):
                put("drums", at + 1 + e * BEAT / 4, noise(.12, 1200, 7000, .04), .05 + .025 * e, 0, .2)
        if not full:
            put("music", at, bass(root, .9), .22)
            continue
        for beat in range(4):
            put("drums", at + beat * BEAT, k, .72)
            put("music", at + (beat + .5) * BEAT, bass(root, .24), .32)
            if beat % 2:
                put("drums", at + beat * BEAT, clap, .62, 0, .25)
                put("music", at + (beat + .75) * BEAT, bass(root + 12, .12), .22)
            for i, n in enumerate(notes):
                put("music", at + (beat + .5) * BEAT, piano(n), .12, (i - 1.5) * .25, .2)
        if b > rest or b % 8 >= 6:
            for beat, n in TUNE[b % 4]:
                put("music", at + beat * BEAT, lead(n), .24, -.1, .35)
        if b == drop or b == rest + 1:
            put("drums", at, noise(1.6, 4500, 15000, .45), .32, 0, .4)
    duck = np.ones(size)                                          # the music dips under each kick
    for b in range(drop, end):
        for beat in range(4 if b != rest else 0):
            i = int((b * 2 + beat * BEAT) * SR); n = int(.22 * SR); duck[i:i + n] = np.minimum(duck[i:i + n], .45 + .55 * np.linspace(0, 1, n) ** 1.5)
    parts["music"] *= duck
    for t in swaps:                                               # two quick notes of whatever chord is playing
        notes = CHORDS[int(t / 2) % 4][1]
        for i, n in enumerate((notes[1] + 24, notes[2] + 24)):
            put("music", t + i * .07, bell(n), .17, .25 - i * .5, .7)
    tail = int(1.1 * SR); room = rng.standard_normal((2, tail)) * np.exp(-np.arange(tail) / SR / .28)
    room /= np.sqrt((room ** 2).sum(1, keepdims=True)); m = size + tail
    wet = np.fft.irfft(np.fft.rfft(parts["wet"], m) * np.fft.rfft(room, m), m)[:, :size]
    mix = np.tanh(parts["drums"] * .8 + parts["music"] + wet * .55)
    fade = int(.5 * SR); mix[:, -fade:] *= np.linspace(1, 0, fade)
    return mix / np.abs(mix).max() * .72


def save(path, seconds, swaps):
    x = (compose(seconds, swaps).T * 32767).astype("<i2")
    with wave.open(str(path), "wb") as f:
        f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes(x.tobytes())
