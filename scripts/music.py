"""music.py: a simple music bed made on this Mac, for films where the user has no track of their own. It is a bed, not a score:
a slow chord pad, a low drone, a soft pulse, a cello-like ostinato and a few plucked notes, in a hall. Three moods.

  python3 music.py [folder=music] [seconds=120]
    bed-calm.wav     pad and a few plucks, no drums: for the start and for quiet turns
    bed-tense.wav    pad, ostinato, a heartbeat and ticking: for a story that is closing in on something
    bed-drama.wav    darker and fuller, a slow pulse and a long build in the last quarter: for the climax

Anything the user owns or has licensed is better: put the file in music/ and name it in mix.py. Every track used must be
listed in upload.md with its source and licence. These generated beds are the author's own and free to use anywhere."""
import os, sys, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sfx import SR, noise, band, env, sine, tm, reverb, lfo, rng

NOTE = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}


def hz(m): return 440.0 * 2 ** ((m - 69) / 12)


def voice(m, d, seed, bright=1.0, att=1.2):
    """one pad voice: three slightly detuned saw-like waves, soft attack, long release"""
    t = tm(d); x = np.zeros(len(t)); r = rng(seed)
    for det in (-0.0045, 0.0, 0.0055):
        f = hz(m) * (1 + det); ph = r.uniform(0, 6.28)
        for h in range(1, 9):
            x += np.sin(2 * np.pi * f * h * t + ph * h) / h ** (1.15 / bright) * (1 if h < 6 else 0.6)
    e = np.minimum(1, t / att) ** 1.5 * np.minimum(1, (d - t) / (att * 1.4)) ** 1.5
    return x * e


def put(buf, x, t0, pan_=0.0):
    i = int(t0 * SR)
    if i < 0: x = x[-i:]; i = 0
    n = min(len(x), buf.shape[0] - i)
    if n <= 0: return
    a = (pan_ + 1) * np.pi / 4; buf[i:i + n, 0] += x[:n] * np.cos(a); buf[i:i + n, 1] += x[:n] * np.sin(a)


def pluck(m, seed):
    t = tm(2.6); x = np.zeros(len(t)); f = hz(m)
    for h, a in ((1, 1), (2, 0.5), (3, 0.3), (4.02, 0.15), (5.9, 0.07)):
        x += np.sin(2 * np.pi * f * h * t + h) * a * np.exp(-t / (1.6 / (h ** 0.6)))
    return x * np.minimum(1, t / 0.003)


def kick(f0=62):
    t = tm(0.5); return sine(38 + (f0 - 38) * np.exp(-t / 0.05), t) * env(t, 0.002, 0.14)


def tick(seed):
    t = tm(0.05); return band(noise(len(t), seed), 5000, 12000) * env(t, 0.0005, 0.008)


def make(mood, dur, seed=1):
    r = rng(seed); buf = np.zeros((int((dur + 6) * SR), 2))
    root = {'calm': 50, 'tense': 38, 'drama': 36}[mood]            # D3, D2, C2 in MIDI-ish numbers
    bpm = {'calm': 64, 'tense': 78, 'drama': 70}[mood]; beat = 60 / bpm; bar = beat * 4
    minor = [0, 2, 3, 5, 7, 8, 10]
    # progression in scale degrees (i, VI, III, VII  or  i, iv, VI, V) changing every two bars
    prog = {'calm': [(0, 2, 4), (5, 0, 2), (2, 4, 6), (6, 1, 3)], 'tense': [(0, 2, 4), (3, 5, 0), (5, 0, 2), (4, 6, 1)], 'drama': [(0, 2, 4), (5, 0, 2), (3, 5, 0), (4, 6, 1)]}[mood]
    chord_len = bar * 2; nchords = int(dur / chord_len) + 2
    deg = lambda k: root + 12 * (k // 7) + minor[k % 7]
    for ci in range(nchords):
        t0 = ci * chord_len; ch = prog[ci % 4]
        for j, k in enumerate(ch):
            for octv in (12, 24):
                put(buf, voice(deg(k) + octv, chord_len + 2.4, seed * 100 + ci * 10 + j + octv, 1.0, 1.5) * (0.11 if octv == 12 else 0.07), t0 - 1.0, [-0.5, 0.0, 0.5][j] * 0.8)
        put(buf, voice(deg(ch[0]) - 12 + 12, chord_len + 2.0, seed * 7 + ci, 0.6, 1.0) * 0.28, t0 - 0.6)
        if mood != 'calm':
            put(buf, sine(np.full(int((chord_len + 1) * SR), hz(deg(ch[0]))), tm(chord_len + 1)) * np.minimum(1, tm(chord_len + 1) / 1.2) * np.minimum(1, (chord_len + 1 - tm(chord_len + 1)) / 1.5) * 0.35, t0 - 0.3)
        # ostinato: eighth notes of the chord, cello-like
        if mood in ('tense', 'drama'):
            s = tm(beat / 2 * 0.9)
            for q in range(int(chord_len / (beat / 2))):
                tq = t0 + q * beat / 2; k = ch[[0, 1, 2, 1, 0, 2, 1, 2][q % 8]]
                accent = 1.0 if q % 4 == 0 else 0.6
                f = hz(deg(k) + 12)
                note = sum(np.sin(2 * np.pi * f * h * s) / h for h in range(1, 7)) * env(s, 0.012, 0.09) * 0.1 * accent
                put(buf, note, tq, -0.3 + 0.6 * ((q % 2)))
        # a few plucked notes high up
        if mood != 'drama' or ci % 2:
            for q in range(int(r.integers(2, 5))):
                k = ch[int(r.integers(0, 3))] + 7 * int(r.integers(1, 3))
                put(buf, pluck(deg(k) + 12, seed + ci + q) * r.uniform(0.04, 0.09), t0 + r.choice([0.0, 1, 2, 3, 4, 5]) * beat + r.uniform(0, 0.03), r.uniform(-0.7, 0.7))
    # the pulse and the ticking
    if mood in ('tense', 'drama'):
        k = kick(); step = beat * (1 if mood == 'drama' else 2)
        for q in range(int(dur / step)):
            lv = 0.5 if mood == 'drama' else 0.38
            lv *= 0.35 + 0.65 * min(1, (q * step) / (dur * 0.5)) if mood == 'drama' else 1
            put(buf, k * lv, q * step)
        if mood == 'tense':
            for q in range(int(dur / (beat / 2))):
                put(buf, tick(q) * (0.28 if q % 2 else 0.16), q * beat / 2 + 0.01, 0.4 * (-1) ** q)
    # a long build in the last quarter of the dramatic bed
    if mood == 'drama':
        n = int(dur * 0.28 * SR); t = np.arange(n) / SR; u = t / t[-1]
        up = band(noise(n, 5), 400, 6000) * u ** 2.5 * 0.35 + sine(hz(deg(0) + 12) * 2 ** (u * 1.0), t) * u ** 3 * 0.12
        put(buf, up, dur - n / SR, 0)
    x = buf[: int(dur * SR)]
    # a hall, and a slow low-pass that opens and closes so the pad breathes
    x = np.stack([reverb(x[:, 0], 3.4, 0.38, seed + 1, 3800)[: len(x)], reverb(x[:, 1], 3.4, 0.38, seed + 2, 3800)[: len(x)]], 1)
    X = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(len(x), 1 / SR)
    x = np.fft.irfft(X / (1 + (f / 5200) ** 2)[:, None], len(x), axis=0)
    k = int(2.5 * SR); x[:k] *= np.linspace(0, 1, k)[:, None]; x[-k:] *= np.linspace(1, 0, k)[:, None]
    return x / (np.abs(x).max() + 1e-9) * 0.85


def write(path, x):
    w = wave.open(path, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else 'music'; dur = float(sys.argv[2]) if len(sys.argv) > 2 else 120
    os.makedirs(out, exist_ok=True)
    for i, mood in enumerate(('calm', 'tense', 'drama')):
        write(f'{out}/bed-{mood}.wav', make(mood, dur, 11 + i)); print('made', f'{out}/bed-{mood}.wav')
