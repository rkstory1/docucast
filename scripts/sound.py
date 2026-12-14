"""sound.py: the docucast sound engine. mix.py imports it, lists the cues, and calls render().

Four buses, all placed on the same word times and shot starts the picture uses:
  voice  each part at its timeline start, levelled to -17 LUFS, gently compressed
  music  segments cut from tracks (any start inside the track), each levelled, cross-faded, ducked under the voice,
         with gain keys so the bed can rise when nobody speaks (the title sting) and fall for a quiet beat
  fx     one-shot effects. Every file is first normalised to a 0 dB peak, so the number you give is its real peak
         level; anchor='peak' puts the loudest moment of the file on the cue (hits, whooshes, risers),
         anchor='onset' its first sound (paper, clicks), anchor='start' the start of the file
  beds   ambience under a scene (fire, birds, wind, room tone) given as an RMS level, with fades

Master: -14 LUFS with a true-peak limiter (never loudnorm, it pumps). Prints what a listener would check.
Run with a python that has numpy:  ./py mix.py"""
import glob, json, os, re, subprocess, wave
import numpy as np

SR = 48000
TL = json.load(open('remotion/src/timeline.json')); END = TL['end']
P = {p['n']: p for p in TL['parts']}
F = 1 / 30


def ps(n): return P[n]['start']
def pe(n): return P[n]['start'] + P[n]['dur']
def cue(n, w, k=0): return [x for x in P[n]['words'] if x['w'] == w][k]['s']
def shots():
    """shot starts from the edit itself: {id: seconds}"""
    if os.path.exists('remotion/src/shots.json'):          # spec shots (023 on): node remotion/dump-shots.mjs writes this
        return {s['id']: s['at'] for s in json.load(open('remotion/src/shots.json'))}
    src = open('remotion/src/Video.tsx').read()
    return {i: float(a) for a, i in re.findall(r"at:\s*([\d.]+).*?id:\s*'([^']+)'", src)}


def _dec(path, extra=None, ss=None, t=None):
    cmd = ['ffmpeg', '-v', 'error']
    if ss is not None: cmd += ['-ss', f'{ss:.3f}']
    if t is not None: cmd += ['-t', f'{t:.3f}']
    cmd += ['-i', path]
    if extra: cmd += ['-af', extra]
    cmd += ['-f', 'f32le', '-ac', '2', '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, dtype=np.float32).reshape(-1, 2).copy()


def _wav(path, x):
    w = wave.open(path, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()


def lufs(path):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1]), float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', r)[-1])


def _lufs_arr(x):
    os.makedirs('out', exist_ok=True); _wav('out/_m.wav', x); v = lufs('out/_m.wav')[0]; os.remove('out/_m.wav'); return v


def db(v): return 10 ** (v / 20)
def rms_db(x): return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
N = int(END * SR) + SR


def _find(folder, name):
    for e in ('wav', 'mp3'):
        if os.path.exists(f'{folder}/{name}.{e}'): return f'{folder}/{name}.{e}'
    raise FileNotFoundError(f'{folder}/{name}')


# ------------------------------------------------------------------ cue lists
FX, BEDS, MUSIC = [], [], []
_cache = {}


def _take_names(name):
    """the file and its other takes: whoosh1 -> whoosh1 plus whoosh_v1, whoosh_v2 ... (sfx.py makes several takes of the common sounds)"""
    fam = re.sub(r'\d+$', '', name)
    got = sorted({os.path.basename(f).rsplit('.', 1)[0] for f in glob.glob(f'sfx/{fam}_v*.*')})
    return [name] + [g for g in got if g != name]


def _load_fx(name, ratio=1.0):
    key = (name, round(ratio, 2))
    if key not in _cache:
        a = _dec(_find('sfx', name)); a /= (np.abs(a).max() + 1e-9)
        if abs(ratio - 1) > 0.004:                                   # a small change of pitch and length, so a take is never heard twice the same
            n = int(len(a) / ratio); x = np.arange(n) * ratio
            a = np.stack([np.interp(x, np.arange(len(a)), a[:, 0]), np.interp(x, np.arange(len(a)), a[:, 1])], 1).astype(np.float32)
        m = np.abs(a).mean(axis=1); w = 480; e = np.sqrt(np.mean(m[: len(m) // w * w].reshape(-1, w) ** 2, axis=1) + 1e-12)
        _cache[key] = (a, int(np.argmax(e)) * w, int(np.argmax(e > e.max() * 0.1)) * w)
    return _cache[key]


VARY = True        # pick another take and move pitch and level a little for every cue of a family (set False for exact repeats)
_last = {}


def _pick(c):
    """(take name, pitch ratio, level change in dB) for one cue. Deterministic: the same film always mixes the same way."""
    if not VARY or c['kind'] in ('bed', 'riser', 'braam', 'revcym', 'subdrop'): return c['name'], 1.0, 0.0
    takes = _take_names(c['name']); r = np.random.default_rng(int(round(c['t'] * 1000)) + len(c['name']))
    if len(takes) > 1:
        ch = [x for x in takes if x != _last.get(c['kind'])] or takes; name = ch[int(r.integers(0, len(ch)))]
    else: name = takes[0]
    _last[c['kind']] = name
    wide = c['kind'] in ('hit', 'whoosh', 'tick', 'typekey', 'paper', 'woodblock', 'tape', 'pencil')
    return name, float(np.exp(r.uniform(-0.06, 0.06))) if wide else 1.0, float(r.uniform(-1.3, 1.0)) if wide else 0.0


def fx(name, t, level=-10, anchor='peak', dur=None, fade=0.25, pan=0.0, kind=None):
    """one effect: its peak reaches `level` dBFS; the anchor point of the file lands on t"""
    FX.append(dict(name=name, t=t, level=level, anchor=anchor, dur=dur, fade=fade, pan=pan, kind=kind or name.rstrip('0123456789')))


def many(name, t0, step, n, level=-18, **k):
    for i in range(n): fx(name, t0 + i * step, level - (i % 2) * 1.5, anchor='onset', **k)


def bed(name, t0, t1, level=-36, fin=0.8, fout=1.2, src=0.0, keys=None):
    """ambience from t0 to t1 at `level` dB RMS; src = where to start inside the file; keys = [(time, dB)] extra gain"""
    BEDS.append(dict(name=name, t0=t0, t1=t1, level=level, fin=fin, fout=fout, src=src, keys=keys or []))


def music(name, src, t0, t1, level=-27, fin=0.5, fout=1.0, duck=4.0, keys=None):
    """a piece of a track: file time `src` plays at video time t0, until t1. level = LUFS of the piece.
    duck = dB taken off while the voice speaks. keys = [(time, dB)] rides on top (title sting up, aftermath down)."""
    MUSIC.append(dict(name=name, src=src, t0=t0, t1=t1, level=level, fin=fin, fout=fout, duck=duck, keys=keys or []))


def _env(keys, n, t0=0.0):
    """gain curve from [(time s, dB)] keys, linear in dB between them"""
    if not keys: return np.ones(n, dtype=np.float32)
    ks = sorted(keys); ts = np.array([k[0] for k in ks]); vs = np.array([k[1] for k in ks])
    return db(np.interp(t0 + np.arange(n) / SR, ts, vs)).astype(np.float32)


def _fade(a, fin, fout):
    n = len(a); i = min(n, int(fin * SR)); o = min(n, int(fout * SR))
    if i > 0: a[:i] *= np.linspace(0, 1, i)[:, None] ** 1.5
    if o > 0: a[-o:] *= np.linspace(1, 0, o)[:, None] ** 1.5
    return a


def _put(bus, a, t):
    i = int(round(t * SR)); s = 0
    if i < 0: s = -i; i = 0
    j = min(len(bus), i + len(a) - s)
    if j > i: bus[i:j] += a[s:s + j - i]


# ------------------------------------------------------------------ render
def render(voice_lufs=-17.0, target=-14.0, fx_bus=0.0, bed_duck=3.0, amb_bus=0.0, report=True):
    if not TL['parts']: raise SystemExit('no voice in remotion/src/timeline.json yet: make the voice, then align.py and timeline.py')
    os.makedirs('out', exist_ok=True)
    # voice
    vox = np.zeros((N, 2), dtype=np.float32)
    for p in TL['parts']:
        src = f"voice/{p['n']:02d}.mp3"; g = voice_lufs - lufs(src)[0]
        a = _dec(src, f'volume={g:.2f}dB,highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120'); _put(vox, a, p['start'])
    # the chain above changes the level, so set the voice bus itself to the target, measured where the voice speaks
    sp0 = np.concatenate([np.arange(int((p['start'] + 0.3) * SR), int((p['start'] + p['dur'] - 0.3) * SR)) for p in TL['parts']])
    vox *= db(voice_lufs - _lufs_arr(vox[sp0[sp0 < N]]))
    # voice activity -> duck curve (0..1), fast down, slow up
    m = np.abs(vox).mean(axis=1); w = int(0.02 * SR); e = np.sqrt(np.convolve(m ** 2, np.ones(w) / w, 'same'))
    act = (e > db(-45)).astype(np.float32)
    hold = int(0.35 * SR); act = np.minimum(1, np.convolve(act, np.ones(hold), 'same'))  # bridge the gaps between words
    k = int(0.25 * SR); duck = np.convolve(act, np.hanning(k) / np.hanning(k).sum(), 'same').astype(np.float32)
    # music
    mus = np.zeros((N, 2), dtype=np.float32)
    for s in MUSIC:
        d = s['t1'] - s['t0']; a = _dec(_find('music', s['name']), 'highpass=f=38', ss=s['src'], t=d)
        a *= db(s['level'] - _lufs_arr(a)); a = _fade(a, s['fin'], s['fout'])
        i = int(round(s['t0'] * SR)); n = min(len(a), N - i); a = a[:n]
        a *= _env(s['keys'], n, s['t0'])[:, None]; a *= db(-s['duck'] * duck[i:i + n])[:, None]; mus[i:i + n] += a
    # ambience beds
    amb = np.zeros((N, 2), dtype=np.float32)
    for b in BEDS:
        d = b['t1'] - b['t0']; a = _dec(_find('sfx', b['name']), ss=b['src'], t=d)
        while len(a) < int(d * SR) - 10 and len(a) > SR: a = np.concatenate([a, a])[: int(d * SR)]
        a *= db(b['level'] - rms_db(a)); a = _fade(a, b['fin'], b['fout']); a *= db(amb_bus) * _env(b['keys'], len(a), b['t0'])[:, None]
        i = max(0, int(round(b['t0'] * SR))); a = a[: N - i]; a *= db(-bed_duck * duck[i:i + len(a)])[:, None]; _put(amb, a, b['t0'])
    # effects
    fxb = np.zeros((N, 2), dtype=np.float32)
    for c in sorted(FX, key=lambda c: c['t']):
        nm, ratio, dl = _pick(c); a, pk, on = _load_fx(nm, ratio); off = {'peak': pk, 'onset': on, 'start': 0}[c['anchor']]
        a = a * db(c['level'] + fx_bus + dl)
        if c['dur']:
            n = off + int(c['dur'] * SR); a = a[:n].copy(); a = _fade(a, 0, min(c['fade'], c['dur']))
        if c['pan']: a = a * np.array([1 - max(0, c['pan']), 1 + min(0, c['pan'])], dtype=np.float32)
        _put(fxb, a, c['t'] - off / SR)
    n = int(END * SR)
    for name, x in (('voice', vox), ('music', mus), ('fx', fxb + amb)): _wav(f'out/stem-{name}.wav', x[:n])
    pre = (vox + mus + fxb + amb)[:n]; _wav('out/pre.wav', pre)
    g = target - lufs('out/pre.wav')[0]
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'out/pre.wav', '-af', f'volume={g:.2f}dB,aresample=192000,alimiter=limit=0.84:level=false:attack=3:release=60,aresample=48000', 'out/mix.wav'], check=True)
    if not report: return
    L, pk = lufs('out/mix.wav'); mins = END / 60
    sp = np.concatenate([np.arange(int((p['start'] + 0.3) * SR), int((p['start'] + p['dur'] - 0.3) * SR)) for p in TL['parts']]); sp = sp[sp < n]
    gap = np.setdiff1d(np.arange(n), np.concatenate([np.arange(int(p['start'] * SR), int((p['start'] + p['dur']) * SR)) for p in TL['parts']]))
    # K-weighted (what the ear hears), not plain RMS: a bass-heavy bed reads far too loud in RMS
    v = _lufs_arr(vox[sp]); mv = _lufs_arr(mus[sp]); fv = _lufs_arr((fxb + amb)[sp]); mg = _lufs_arr(mus[gap]) if len(gap) > SR else -99
    print(f'mix {L} LUFS, peak {pk} dBFS, {END:.1f} s')
    print(f'voice over music while speaking: {v - mv:.1f} dB | over effects and ambience: {v - fv:.1f} dB (want 15 to 18, and 11 to 15: measured on five reference videos, Dec 7)')
    print(f'music in the gaps (no voice): {mg - v:+.1f} dB against the voice | plain RMS, voice over music: {rms_db(vox[sp]) - rms_db(mus[sp]):.1f} dB')
    kinds = {}
    for c in FX: kinds[c['kind']] = kinds.get(c['kind'], 0) + 1
    hits = sum(v for k, v in kinds.items() if k in ('hit', 'braam', 'subdrop')); wh = sum(v for k, v in kinds.items() if k in ('whoosh', 'riser', 'revcym'))
    print(f'{len(FX)} effects, {len(BEDS)} beds, {len(MUSIC)} music pieces | low hits {hits / mins:.1f} a minute, whooshes and risers {wh / mins:.1f} a minute')
    print(' '.join(f'{k}:{v}' for k, v in sorted(kinds.items())))
    # the longest stretch with no effect at all
    ts = sorted(c['t'] for c in FX); gaps = [(b - a, a) for a, b in zip([0] + ts, ts + [END])]; g0 = max(gaps)
    print(f'longest stretch without an effect: {g0[0]:.1f} s from {g0[1]:.1f} s')
