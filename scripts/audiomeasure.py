# audiomeasure.py <sep dir> : voice level against everything else (music + effects), same method for every video.
# Uses the demucs two-stem split: vocals.wav and no_vocals.wav. Levels are RMS in dBFS over 400 ms windows.
import sys, os, numpy as np, soundfile as sf
root = sys.argv[1]
def db(x): return 20 * np.log10(np.maximum(x, 1e-7))
def win(x, sr, w=0.4, hop=0.1):
    n = int(w * sr); h = int(hop * sr); m = x.mean(axis=1) if x.ndim > 1 else x
    return np.array([np.sqrt(np.mean(m[i:i + n] ** 2)) for i in range(0, len(m) - n, h)])
print(f'{"video":14s} {"voice":>6s} {"bed@speech":>10s} {"gap":>6s} {"bed@pause":>9s} {"duck":>5s} {"hits p95":>8s} {"hit gap":>7s} {"speech%":>7s}')
for name in sorted(os.listdir(root)):
    d = os.path.join(root, name)
    if not os.path.exists(os.path.join(d, 'vocals.wav')): continue
    v, sr = sf.read(os.path.join(d, 'vocals.wav')); b, _ = sf.read(os.path.join(d, 'no_vocals.wav'))
    V = db(win(v, sr)); B = db(win(b, sr))
    top = np.percentile(V, 90); speech = V > top - 14; pause = V < top - 30
    vs = np.median(V[speech]); bs = np.median(B[speech]); bp = np.median(B[pause]) if pause.sum() > 5 else float('nan')
    # short windows for hits: 60 ms peaks of the bed, compared with the voice level
    Bh = db(win(b, sr, 0.06, 0.03)); hp = np.percentile(Bh, 95)
    print(f'{name[:14]:14s} {vs:6.1f} {bs:10.1f} {vs - bs:6.1f} {bp:9.1f} {bp - bs:5.1f} {hp:8.1f} {vs - hp:7.1f} {speech.mean() * 100:6.0f}%')
print('gap = voice minus bed while speaking (dB, bigger = quieter music/effects); duck = how much the bed rises in pauses;')
print('hit gap = voice minus the loudest 5% of bed moments (dB, smaller or negative = hits as loud as the voice)')
