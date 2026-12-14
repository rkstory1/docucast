"""sfx.py: every sound effect and ambience bed docucast uses, made from noise and sine waves on this Mac with numpy.
Nothing is borrowed, nothing is downloaded, so the library can ship in the repo and every user owns what comes out.

  python3 sfx.py [folder=sfx]          writes WAV files (48 kHz stereo) and prints what it made
  ./py sfxinfo.py                      then measures them (length, loudness, where the loudest moment is)

Families with several takes (whoosh_v1 ... whoosh_v6, hit_v1 ...) so no two cues in a film sound the same: sound.py picks
a take per cue (never the same one twice in a row) and varies its pitch and level a little. Names the cue sheet uses:
  moves     whoosh1 whoosh2 whoosh3 (+ _v takes)       weight  hit1 hit2 hit3 hit4 (+ _v) subdrop braam
  builds    riser1 riser2 revcym                        hand    paper1 paper2 tape pencil typekey shutter rewind woodblock brick shimmer match
  fire      fireburst firegasp                          story   gunshot bomb bell splash cheer gasp
  beds      wind birds clock firebed crackle crowd street engine room
"""
import os, sys, wave
import numpy as np

SR = 48000


# ------------------------------------------------------------------ tools
def rng(seed): return np.random.default_rng(seed)
def noise(n, seed): return rng(seed).standard_normal(n)
def tm(d): return np.arange(int(d * SR)) / SR


def band(x, lo=20, hi=20000, tilt=0.0):
    """keep lo..hi Hz with soft edges; tilt -0.5 = pink, -1 = brown"""
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); f[0] = f[1]
    m = 1 / (1 + (lo / f) ** 4) / (1 + (f / hi) ** 4)
    return np.fft.irfft(X * m * (f / 1000) ** tilt, len(x))


def env(t, a, d):
    """attack a, then exponential decay with time constant d"""
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / d)


def swell(t, peak, width):
    """a bell between 0 and 1 centred at `peak` seconds"""
    return np.exp(-0.5 * ((t - peak) / width) ** 2)


def sine(f, t):
    """sine with a frequency that may change over time (f scalar or array)"""
    return np.sin(2 * np.pi * np.cumsum(np.broadcast_to(f, t.shape)) / SR)


def lfo(t, rate, seed):
    """slow random swell 0..1"""
    r = rng(seed); k = int(t[-1] * rate) + 3
    return np.interp(t * rate, np.arange(k), r.random(k))


def sweep_noise(t, f0, f1, width, seed, curve=1.0):
    """noise through a band-pass whose centre glides from f0 to f1 Hz (log scale), made of 14 fixed bands cross-faded"""
    n = len(t); u = (t / t[-1]) ** curve
    centre = np.exp(np.log(f0) + (np.log(f1) - np.log(f0)) * u)
    grid = np.geomspace(min(f0, f1) / 1.4, max(f0, f1) * 1.4, 14)
    out = np.zeros(n)
    for i, g in enumerate(grid):
        w = np.exp(-0.5 * (np.log(centre / g) / width) ** 2)
        out += band(noise(n, seed + i), g / 1.25, g * 1.25) * w
    return out


def reverb(x, tail=1.2, mix=0.25, seed=1, damp=3500):
    """a cheap room: the sound convolved with decaying noise"""
    n = int(tail * SR); t = np.arange(n) / SR
    ir = band(noise(n, seed), 120, damp) * np.exp(-t / (tail / 5)); ir /= np.sqrt(np.sum(ir ** 2)) + 1e-9
    L = len(x) + n; X = np.fft.rfft(x, L); Y = np.fft.irfft(X * np.fft.rfft(ir, L), L)
    y = np.concatenate([x, np.zeros(n)]) * (1 - mix) + Y * mix * 2.2
    return y


def stereo(l, r=None, width=0.0, seed=0):
    """mono (or two signals) to stereo; width adds a short Haas delay so the sound is not in the middle of the head"""
    if r is None:
        r = l
        if width:
            d = int(width * SR); r = np.concatenate([np.zeros(d), l])[: len(l)]
    return np.stack([l, r], 1)


def pan(x, p):
    """x mono -> stereo, p -1 (left) .. 1 (right), equal power"""
    a = (p + 1) * np.pi / 4
    return np.stack([x * np.cos(a), x * np.sin(a)], 1)


def norm(x, peak=0.89):
    return x * (peak / (np.abs(x).max() + 1e-9))


def fade(x, a=0.004, b=0.01):
    n = len(x); i = int(a * SR); o = int(b * SR)
    if i: x[:i] *= np.linspace(0, 1, i)[:, None] if x.ndim == 2 else np.linspace(0, 1, i)
    if o: x[-o:] *= np.linspace(1, 0, o)[:, None] if x.ndim == 2 else np.linspace(1, 0, o)
    return x


def loop(x, xf=1.0):
    """make a bed loop without a click: cross-fade the tail into the head"""
    k = int(xf * SR); w = np.linspace(0, 1, k)[:, None]
    x = x.copy(); x[:k] = x[:k] * w + x[-k:] * (1 - w)
    return x[:-k]


# ------------------------------------------------------------------ one-shots
def whoosh(v):
    """a move: noise through a gliding filter, a bell of loudness, a little sine body, panned across"""
    r = rng(100 + v)
    d = [0.9, 1.3, 1.1, 0.75, 1.6, 1.0][v % 6]; t = tm(d)
    up = v % 2 == 0
    f0, f1 = (r.uniform(300, 700), r.uniform(3500, 7000)) if up else (r.uniform(4000, 7500), r.uniform(280, 600))
    pk = d * r.uniform(0.5, 0.68)
    e = swell(t, pk, d * r.uniform(0.17, 0.26)) ** 1.4
    a = sweep_noise(t, f0, f1, r.uniform(0.35, 0.6), 200 + v * 20) * e
    body = sine(np.linspace(r.uniform(90, 160), r.uniform(200, 420), len(t)) * (1 if up else -1) + (0 if up else 600), t) * e * 0.12
    lo = band(noise(len(t), 300 + v), 60, 240, -0.7) * swell(t, pk, d * 0.3) * 0.5
    mono = a + lo + body
    p0, p1 = (-0.6, 0.6) if v % 3 else (0.5, -0.5)
    pp = np.linspace(p0, p1, len(t)); ang = (pp + 1) * np.pi / 4
    x = np.stack([mono * np.cos(ang), mono * np.sin(ang)], 1)
    return fade(x, 0.02, 0.06)


def hit(v):
    """a low impact: a falling sine, a soft click on top, a room under it. v 0..7: lighter to heavier"""
    r = rng(400 + v)
    f0 = [105, 120, 90, 78, 140, 100, 85, 70][v % 8] * r.uniform(0.88, 1.14); d = [0.7, 0.9, 1.0, 1.5, 0.6, 0.8, 1.2, 1.8][v % 8] * r.uniform(0.85, 1.2)
    t = tm(d + 0.4)
    f = 28 + (f0 - 28) * np.exp(-t / r.uniform(0.04, 0.09))
    body = sine(f, t) * env(t, 0.003, d / 3.2)
    sub = sine(np.full_like(t, f0 * 0.5), t) * env(t, 0.01, d / 2.4) * 0.35
    thump = band(noise(len(t), 410 + v), 40, 380, -0.4) * env(t, 0.002, 0.07) * 0.9
    click = band(noise(len(t), 420 + v), 700, 3800) * env(t, 0.001, 0.012) * (0.35 + 0.05 * (v % 3))
    x = body + sub + thump + click
    x = reverb(x, 1.0 + 0.2 * (v % 4), 0.20 + 0.03 * (v % 3), 430 + v, 1800)[: len(t)]
    return fade(stereo(x, width=0.0008 * (1 + v % 3)), 0.0, 0.08)


def hit_big():
    t = tm(3.0)
    f = 22 + 70 * np.exp(-t / 0.12)
    x = sine(f, t) * env(t, 0.003, 0.9) + band(noise(len(t), 77), 30, 500, -0.5) * env(t, 0.002, 0.35) * 0.9
    x += band(noise(len(t), 78), 900, 5000) * env(t, 0.001, 0.02) * 0.35
    x = reverb(x, 2.4, 0.38, 79, 2200)[: len(t)]
    return fade(stereo(x, width=0.0015), 0.0, 0.3)


def subdrop():
    t = tm(2.2); f = 20 + 60 * np.exp(-t / 0.55)
    x = sine(f, t) * env(t, 0.01, 0.8) * 1.0 + band(noise(len(t), 90), 25, 120, -1) * env(t, 0.02, 0.4) * 0.5
    return fade(stereo(x), 0.0, 0.25)


def braam():
    """a low brass chord with a rise and a long tail, in a hall"""
    t = tm(5.5); out = np.zeros(len(t))
    for k, f in enumerate([55.0, 55.0 * 1.4983, 110.0, 164.8, 220.0]):
        for det in (-0.007, 0.0, 0.009):
            ph = sine(f * (1 + det) * (1 + 0.03 * np.exp(-t / 0.4)), t)
            out += (ph + 0.5 * np.sin(2 * ph + 1) + 0.3 * np.sin(3 * ph + 2)) / (k + 1.5)
    # brass is bright when blown hard: open a low-pass quickly, then close it slowly
    X = np.fft.rfft(out); fq = np.fft.rfftfreq(len(out), 1 / SR)
    out = np.fft.irfft(X / (1 + (fq / 1500) ** 2), len(out))
    e = np.minimum(1, t / 0.06) * np.exp(-np.maximum(0, t - 0.2) / 1.7)
    x = reverb(out * e, 3.0, 0.4, 91, 2500)[: len(t)]
    x += hit(7)[:, 0][: len(t)] * 0.0 if False else 0
    return fade(stereo(x, width=0.002), 0.0, 0.5)


def riser(d, v):
    """a build that ends on its loudest moment (the cue lands on the end)"""
    t = tm(d); u = t / d
    a = sweep_noise(t, 250, 6500, 0.5, 500 + v * 17, curve=1.8) * u ** 2.2
    tone = sine(180 * 2 ** (u * (2.4 if v == 1 else 3.0)), t) * u ** 3 * 0.25 + sine(270 * 2 ** (u * 2.4), t) * u ** 3 * 0.12
    x = a + tone
    x = x * (0.15 + 0.85 * u ** 1.5)
    x = np.concatenate([x, reverb(x[-int(0.02 * SR):], 0.4, 0.9, 7)[int(0.02 * SR):] * 0.0])
    x[-int(0.12 * SR):] *= np.linspace(1, 0, int(0.12 * SR)) ** 2
    return stereo(x, width=0.001)


def revcym(d=3.2):
    t = tm(d); r = rng(55)
    ps = r.uniform(3000, 9000, 40)
    metal = sum(np.sin(2 * np.pi * p * t + r.uniform(0, 6.28)) for p in ps) * 0.05
    x = (band(noise(len(t), 56), 3500, 14000) + metal) * np.exp(-t / 0.7)
    x = x[::-1].copy(); x *= np.linspace(0.2, 1, len(x)) ** 1.5
    return fade(stereo(x, width=0.001), 0.01, 0.01)


def paper(v):
    """a sheet sliding and crinkling: many tiny uneven bursts of high noise"""
    r = rng(600 + v); d = [0.55, 0.38, 0.7, 0.45, 0.62, 0.34][v % 6]; t = tm(d)
    lo_, hi_ = [(1800, 7000), (900, 4200), (2600, 9500), (1300, 5600), (700, 3400), (2200, 8000)][v % 6]
    sl = band(noise(len(t), 610 + v), lo_, hi_) * swell(t, d * 0.4, d * 0.22) * 0.5
    n = len(t); kick = np.zeros(n); idx = r.integers(0, int(n * 0.85), int(d * 90)); kick[idx] = r.random(len(idx)) ** 2 * 3
    cr = band(kick, lo_ * 1.3, hi_ * 1.2) * np.exp(-t / (d * 0.5))
    cr = cr + band(np.convolve(kick, np.hanning(50), 'same'), lo_ * 0.5, lo_ * 1.6) * 0.4 * np.exp(-t / (d * 0.5))
    x = sl + cr
    return fade(pan(x, [0.25, -0.2, 0.1, -0.3, 0.2, -0.1][v % 6]), 0.003, 0.05)


def tape():
    t = tm(0.35); n = len(t); x = band(noise(n, 650), 1200, 8000) * np.exp(-t / 0.18)
    x *= 0.55 + 0.45 * np.sign(np.sin(2 * np.pi * 95 * t + 0.4 * np.sin(2 * np.pi * 7 * t)))
    return fade(stereo(x * 1.2), 0.002, 0.03)


def pencil():
    t = tm(0.5); n = len(t); r = rng(660)
    am = np.clip(np.interp(t * 22, np.arange(40), r.random(40)) * 1.5, 0, 1) ** 1.5
    x = band(noise(n, 661), 2500, 8500) * am * swell(t, 0.22, 0.14)
    return fade(pan(x, 0.2), 0.01, 0.05)


def typekey(v):
    """one key: a short tick and a small low thump. four takes with different pitch"""
    t = tm(0.09); r = rng(700 + v)
    c = [3200, 2600, 3800, 2300][v % 4]
    x = band(noise(len(t), 710 + v), c * 0.6, c * 1.5) * env(t, 0.0005, 0.004) + sine(np.full_like(t, [190, 150, 230, 130][v % 4]), t) * env(t, 0.001, 0.014) * 0.5
    return fade(stereo(x * 1.6), 0.0, 0.01)


def shutter():
    t = tm(0.4); x = np.zeros(len(t))
    for off, a in ((0.0, 1.0), (0.075, 0.8)):
        i = int(off * SR); s = tm(0.05)
        x[i:i + len(s)] += (band(noise(len(s), 770 + i), 1500, 6500) * env(s, 0.0003, 0.006) + sine(np.full_like(s, 1250), s) * env(s, 0.0003, 0.01) * 0.3) * a
    return fade(stereo(x * 1.4, width=0.0004), 0, 0.02)


def rewind():
    t = tm(1.1); n = len(t); u = t / t[-1]
    f = 400 * 2 ** (u * 3.2)
    x = band(noise(n, 800), 700, 7000) * (0.6 + 0.4 * np.sin(2 * np.pi * (20 + 60 * u) * t)) * np.exp(-((u - 0.55) / 0.4) ** 2) * 0.7
    x += sine(f, t) * 0.12 * (1 - u)
    return fade(pan(x, -0.1), 0.01, 0.1)


def woodblock(v=0):
    t = tm(0.35); f = 820 + 80 * v
    x = sine(np.full_like(t, f), t) * env(t, 0.0004, 0.028) + sine(np.full_like(t, f * 2.3), t) * env(t, 0.0003, 0.012) * 0.4
    x += band(noise(len(t), 830 + v), 500, 3000) * env(t, 0.0003, 0.01) * 0.4
    return fade(stereo(reverb(x, 0.35, 0.18, 831, 4000)[: len(t)]), 0, 0.05)


def brick():
    t = tm(0.7); x = sine(190 * np.exp(-t / 0.05) + 80, t) * env(t, 0.001, 0.07) + band(noise(len(t), 840), 1000, 4500) * env(t, 0.0005, 0.01) * 0.7
    x += band(noise(len(t), 841), 200, 700) * env(t, 0.001, 0.05) * 0.5
    return fade(stereo(reverb(x, 0.4, 0.15, 842)[: len(t)]), 0, 0.08)


def shimmer():
    """a sparkle: high bells of a major pentatonic, quiet and long, in a bright room"""
    t = tm(3.4); r = rng(880); x = np.zeros(len(t))
    for i in range(26):
        f = 523.25 * 2 ** (r.choice([0, 2, 4, 7, 9, 12, 14, 16, 19]) / 12) * r.choice([1, 2])
        t0 = r.uniform(0, 1.5); d = r.uniform(0.6, 1.4); k = int(t0 * SR)
        s = tm(d); bell = (np.sin(2 * np.pi * f * s) + 0.3 * np.sin(2 * np.pi * f * 2.76 * s)) * env(s, 0.002, d / 4) * r.uniform(0.2, 1)
        x[k:k + len(s)] += bell[: len(x) - k]
    x = reverb(x, 2.2, 0.45, 881, 9000)[: len(t)]
    return fade(stereo(x * 0.5, width=0.0012), 0.0, 0.4)


def match():
    t = tm(1.5); x = np.zeros(len(t))
    s = tm(0.22); x[: len(s)] += band(noise(len(s), 900), 1500, 8000) * (0.5 + 0.5 * np.sin(2 * np.pi * 120 * s)) * swell(s, 0.1, 0.07)
    f = tm(1.2); k = int(0.2 * SR)
    x[k:k + len(f)] += band(noise(len(f), 901), 300, 3500, -0.2) * env(f, 0.05, 0.4) * 0.8
    return fade(pan(x, 0.0), 0.002, 0.2)


def fireburst():
    t = tm(2.2); n = len(t)
    x = band(noise(n, 910), 80, 1200, -0.5) * env(t, 0.08, 0.7) * 1.1 + band(noise(n, 911), 1500, 7000) * env(t, 0.1, 0.4) * 0.3
    x += band(noise(n, 912), 30, 120, -1) * env(t, 0.05, 0.5) * 0.8
    return fade(stereo(x, width=0.001), 0.003, 0.3)


def firegasp():
    t = tm(0.9); x = band(noise(len(t), 920), 500, 5500) * swell(t, 0.5, 0.17) * (0.7 + 0.3 * np.sin(2 * np.pi * 9 * t))
    return fade(stereo(x), 0.02, 0.08)


def gunshot(v=0):
    """a pistol crack: an instant noise burst, a sharp low pop, then the street answering"""
    r = rng(950 + v); t = tm(2.0)
    crack = band(noise(len(t), 951 + v), 900, 9000) * env(t, 0.0002, 0.012) * 1.5
    pop = sine(260 * np.exp(-t / 0.02) + 70, t) * env(t, 0.0005, 0.05) * 0.9
    x = crack + pop + band(noise(len(t), 952 + v), 120, 800) * env(t, 0.001, 0.05) * 0.6
    x = reverb(x, 1.6, 0.5, 953 + v, 2800)[: len(t)]
    return fade(stereo(x, width=0.0007 * (1 + v)), 0, 0.2)


def bomb():
    t = tm(3.2); n = len(t)
    x = band(noise(n, 960), 40, 1500, -0.3) * env(t, 0.002, 0.3) * 1.2 + sine(24 + 90 * np.exp(-t / 0.15), t) * env(t, 0.002, 0.7) * 1.1
    x += band(noise(n, 961), 1200, 8000) * env(t, 0.0005, 0.03) * 0.7 + band(noise(n, 962), 60, 400, -0.8) * env(t, 0.1, 1.0) * 0.4
    x = reverb(x, 2.4, 0.4, 963, 2000)[:n]
    return fade(stereo(x, width=0.001), 0, 0.5)


def bell():
    t = tm(5.0); x = np.zeros(len(t)); f0 = 196.0
    for ratio, a, d in ((0.5, 0.6, 3.5), (1, 1, 3.0), (1.19, 0.5, 2.4), (1.56, 0.4, 2.0), (2, 0.5, 1.6), (2.51, 0.3, 1.2), (3.0, 0.25, 0.9), (4.1, 0.15, 0.6)):
        x += np.sin(2 * np.pi * f0 * ratio * t + ratio) * a * env(t, 0.001, d / 1.5) * (1 + 0.02 * np.sin(2 * np.pi * 0.7 * ratio * t))
    x += band(noise(len(t), 970), 800, 5000) * env(t, 0.0005, 0.02) * 0.5
    return fade(stereo(reverb(x * 0.6, 1.6, 0.25, 971, 5000)[: len(t)], width=0.0008), 0, 0.5)


def splash():
    t = tm(1.4); n = len(t)
    x = band(noise(n, 980), 400, 6500, -0.2) * env(t, 0.006, 0.18) * 1.0
    b = np.zeros(n); r = rng(981); idx = r.integers(int(0.03 * SR), int(0.9 * SR), 60); b[idx] = r.random(60) * 3
    x += band(b, 1800, 6500) * np.exp(-t / 0.5)
    for i in range(10):
        f0 = r.uniform(500, 1500); k = int(r.uniform(0.05, 0.8) * SR); s = tm(0.08)
        x[k:k + len(s)] += sine(f0 * (1 + 4 * s), s) * env(s, 0.002, 0.03) * 0.25
    return fade(pan(x, -0.1), 0.002, 0.2)


def cheer():
    """a crowd shout: many voices, vowel colours, short"""
    t = tm(2.4); n = len(t); x = np.zeros(n); r = rng(990)
    for i in range(14):
        f0 = r.uniform(110, 230); t0 = r.uniform(0, 0.4); k = int(t0 * SR); s = tm(1.6 + r.uniform(-0.3, 0.4))
        v = sum(np.sin(2 * np.pi * f0 * h * s * (1 + 0.04 * np.sin(2 * np.pi * 5 * s))) / h ** 0.8 for h in range(1, 14))
        v = band(v, 400, 3500) * swell(s, 0.35, 0.3)
        x[k:k + len(s)] += v[: n - k] * r.uniform(0.4, 1)
    x += band(noise(n, 991), 500, 4500) * swell(t, 0.7, 0.4) * 0.4
    return fade(stereo(reverb(x, 1.0, 0.25, 992)[:n]), 0.02, 0.4)


def gasp():
    """a crowd drawing breath: a breath of air that swells and stops"""
    t = tm(1.3); x = band(noise(len(t), 995), 600, 5500) * swell(t, 0.55, 0.2) * 0.8 + band(noise(len(t), 996), 200, 900) * swell(t, 0.5, 0.25) * 0.3
    return fade(stereo(x, width=0.001), 0.02, 0.1)


# ------------------------------------------------------------------ beds (loop with a cross-fade)
def bed_wind(d=20):
    t = tm(d); n = len(t); l = band(noise(n, 31), 120, 900, -0.8) * (0.25 + lfo(t, 0.4, 1) ** 2) + band(noise(n, 32), 500, 1800, -0.5) * lfo(t, 0.7, 2) ** 3 * 0.5
    r_ = band(noise(n, 33), 120, 900, -0.8) * (0.25 + lfo(t, 0.4, 3) ** 2) + band(noise(n, 34), 500, 1800, -0.5) * lfo(t, 0.7, 4) ** 3 * 0.5
    return loop(np.stack([l, r_], 1))


def bed_birds(d=40):
    """air and distant chirps: short frequency-modulated notes in little phrases, three kinds of bird"""
    t = tm(d); n = len(t); r = rng(41); air = band(noise(n, 42), 150, 1200, -0.9) * 0.2
    x = np.zeros(n)
    kinds = [(3300, 1.0, 0.07), (4600, -1.0, 0.045), (2600, 0.4, 0.12)]
    for ph in range(int(d / 2.2)):
        t0 = r.uniform(0, d - 2); kd = kinds[r.integers(0, 3)]; cnt = r.integers(2, 6); gap = r.uniform(0.09, 0.2)
        for i in range(cnt):
            s = tm(kd[2] * r.uniform(0.8, 1.2)); k = int((t0 + i * gap) * SR)
            f = kd[0] * r.uniform(0.9, 1.1) * (1 + 0.25 * kd[1] * np.linspace(-1, 1, len(s)) + 0.04 * np.sin(2 * np.pi * 40 * s))
            ch = sine(f, s) * np.sin(np.pi * np.linspace(0, 1, len(s))) ** 1.5 * r.uniform(0.05, 0.14)
            if k + len(s) < n: x[k:k + len(s)] += ch
    x = reverb(x, 1.1, 0.35, 43, 7000)[:n]
    return loop(np.stack([air + x, band(noise(n, 44), 150, 1200, -0.9) * 0.2 + np.roll(x, 600)], 1))


def bed_clock(d=20):
    t = tm(d); n = len(t); x = np.zeros(n)
    for i in range(int(d)):
        for j, (off, f) in enumerate(((0.0, 1900), (0.5, 1500))):
            s = tm(0.06); k = int((i + off) * SR)
            x[k:k + len(s)] += (sine(np.full_like(s, f), s) * 0.6 + band(noise(len(s), 51 + i), 800, 4000) * 0.5) * env(s, 0.0004, 0.006)
    x = reverb(x, 0.6, 0.3, 52, 3000)[:n] * 0.9 + band(noise(n, 53), 60, 400, -1) * 0.05
    return loop(stereo(x, width=0.0006))


def bed_firebed(d=20):
    t = tm(d); n = len(t)
    x = band(noise(n, 61), 60, 700, -0.9) * (0.5 + 0.5 * lfo(t, 1.2, 62)) + band(noise(n, 63), 1200, 6000) * 0.05 * lfo(t, 3, 64)
    return loop(stereo(x, band(noise(n, 65), 60, 700, -0.9) * (0.5 + 0.5 * lfo(t, 1.2, 66)) + band(noise(n, 67), 1200, 6000) * 0.05 * lfo(t, 3, 68)))


def bed_crackle(d=20):
    t = tm(d); n = len(t)
    def one(s):
        r = rng(s); k = np.zeros(n); idx = r.integers(0, n, int(d * 55)); k[idx] = r.random(len(idx)) ** 3 * 8
        return band(k, 900, 7500) * 0.7 + band(np.convolve(k, np.hanning(30), 'same'), 150, 900) * 0.3
    return loop(np.stack([one(71), one(72)], 1))


def _babble(n, seed, density):
    """voices from far away: formant-filtered noise with a syllable rhythm, several 'people' added together"""
    r = rng(seed); t = np.arange(n) / SR; out = np.zeros(n)
    for p in range(density):
        f0 = r.uniform(95, 240); syl = r.uniform(2.5, 5.5)
        v = sum(np.sin(2 * np.pi * f0 * h * t * (1 + 0.02 * np.sin(2 * np.pi * r.uniform(3, 6) * t))) / h for h in range(1, 12)) * 0.3 + noise(n, seed + p + 1) * 0.15
        fm = r.choice([(500, 1500), (350, 2200), (700, 1100), (450, 800)])
        v = band(v, fm[0] * 0.7, fm[1] * 1.3)
        am = np.clip(np.sin(2 * np.pi * syl * t + r.uniform(0, 6.28)) * 0.5 + np.interp(t * 0.5, np.arange(int(n / SR * 0.5) + 3), r.random(int(n / SR * 0.5) + 3)) - 0.2, 0, None)
        out += v * am
    return out


def bed_crowd(d=20):
    n = int(d * SR)
    return loop(stereo(_babble(n, 81, 22) * 0.1, _babble(n, 181, 22) * 0.1))


def bed_street(d=24):
    """a town street on a warm day: low traffic of carts and steps, far voices, a metallic clatter now and then"""
    n = int(d * SR); t = np.arange(n) / SR; r = rng(86)
    x = band(noise(n, 87), 60, 500, -0.9) * 0.45 * (0.6 + 0.4 * lfo(t, 0.3, 88))
    cl = np.zeros(n)
    for i in range(int(d * 1.6)):                       # hooves and wheels: short low taps in little runs
        k = int(r.uniform(0, d - 1) * SR); s = tm(0.05); cl[k:k + len(s)] += (sine(np.full_like(s, r.uniform(160, 260)), s) + band(noise(len(s), 89 + i), 500, 3000) * 0.6) * env(s, 0.0005, 0.01) * r.uniform(0.2, 0.7)
    x += reverb(cl, 0.8, 0.3, 90, 3500)[:n] * 0.5
    return loop(stereo(x + _babble(n, 91, 10) * 0.07, x + _babble(n, 191, 10) * 0.07))


def bed_engine(d=16):
    """an old four-cylinder motor ticking over: a firing pulse of about 18 a second with a rattle and a low hum"""
    n = int(d * SR); t = np.arange(n) / SR; r = rng(95)
    rate = 17.5 + 0.8 * lfo(t, 0.7, 96); ph = np.cumsum(rate) / SR
    pulse = (np.sin(2 * np.pi * ph) * 0.5 + 0.5) ** 6
    x = band(noise(n, 97), 50, 420, -0.3) * pulse * 0.9 + sine(rate * 2, t) * 0.25 + sine(rate * 4, t) * 0.15
    x += band(noise(n, 98), 1500, 5000) * pulse ** 4 * 0.08 + band(noise(n, 99), 80, 300, -1) * 0.2
    return loop(stereo(x * 0.9, np.roll(x * 0.9, 90)))


def bed_room(d=20):
    n = int(d * SR); return loop(stereo(band(noise(n, 101), 60, 600, -1) * 0.5, band(noise(n, 102), 60, 600, -1) * 0.5))


# ------------------------------------------------------------------ make everything
def library():
    L = {}
    for i in range(6): L[f'whoosh{i + 1}'] = whoosh(i)
    for i in range(1, 7): L[f'whoosh_v{i}'] = whoosh(i + 5)
    for i, k in enumerate((0, 1, 4, 3)): L[f'hit{i + 1}'] = hit(k) if i != 3 else hit_big()
    for i in range(1, 7): L[f'hit_v{i}'] = hit(8 + i)
    L['subdrop'] = subdrop(); L['braam'] = braam()
    L['riser1'] = riser(2.5, 0); L['riser2'] = riser(3.3, 1); L['revcym'] = revcym()
    for i in range(1, 3): L[f'paper{i}'] = paper(i - 1)
    for i in range(1, 5): L[f'paper_v{i}'] = paper(i + 1)
    L['tape'] = tape(); L['pencil'] = pencil()
    L['typekey'] = typekey(0)
    for i in range(1, 5): L[f'typekey_v{i}'] = typekey(i)
    L['shutter'] = shutter(); L['rewind'] = rewind()
    L['woodblock'] = woodblock(0); L['woodblock_v1'] = woodblock(2); L['woodblock_v2'] = woodblock(4)
    L['brick'] = brick(); L['shimmer'] = shimmer(); L['match'] = match()
    L['fireburst'] = fireburst(); L['firegasp'] = firegasp()
    L['gunshot'] = gunshot(0); L['gunshot_v1'] = gunshot(1); L['gunshot_v2'] = gunshot(2); L['bomb'] = bomb(); L['bell'] = bell(); L['splash'] = splash()
    L['cheer'] = cheer(); L['gasp'] = gasp()
    L['wind'] = bed_wind(); L['birds'] = bed_birds(); L['clock'] = bed_clock(); L['firebed'] = bed_firebed(); L['crackle'] = bed_crackle()
    L['crowd'] = bed_crowd(); L['street'] = bed_street(); L['engine'] = bed_engine(); L['room'] = bed_room()
    return L


def write(path, x):
    x = np.clip(x, -1, 1)
    w = wave.open(path, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((x * 32767).astype(np.int16).tobytes()); w.close()


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else 'sfx'; os.makedirs(out, exist_ok=True)
    names = sys.argv[2:]
    for name, x in library().items():
        if names and name not in names: continue
        write(f'{out}/{name}.wav', norm(x))
    print(f'{len(os.listdir(out))} files in {out}')
