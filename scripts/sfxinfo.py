"""sfxinfo.py: for every file in sfx/ print length, loudness, where its loudest moment is (the anchor), the spectral
centroid (dark or bright), crest factor (peaky or flat), and for families with several takes (whoosh, whoosh_v1 ...) how
different the takes are. Writes sfx/anchors.json. "Not robotic" is measured here: takes of one family must differ in
centroid and shape, and no file may clip or sit silent."""
import subprocess, glob, json, os, re, numpy as np
out = {}; fam = {}
for f in sorted(glob.glob('sfx/*.mp3') + glob.glob('sfx/*.wav')):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 's16le', '-ac', '1', '-ar', '48000', '-'], capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768; n = len(x); w = 480
    e = np.sqrt(np.mean(x[: n // w * w].reshape(-1, w) ** 2, axis=1) + 1e-12); pk = int(np.argmax(e)); thr = e.max() * 0.1
    on = int(np.argmax(e > thr)); name = os.path.basename(f).rsplit('.', 1)[0]
    S = np.abs(np.fft.rfft(x[: 48000 * 8] * np.hanning(min(n, 48000 * 8)))); fq = np.fft.rfftfreq(min(n, 48000 * 8), 1 / 48000)
    cen = float((S * fq).sum() / (S.sum() + 1e-9)); rms = float(np.sqrt(np.mean(x ** 2)) + 1e-9); crest = float(20 * np.log10(np.abs(x).max() / rms))
    out[name] = {'len': round(n / 48000, 2), 'peak': round(pk * w / 48000, 2), 'onset': round(on * w / 48000, 2), 'rms': round(float(20 * np.log10(rms)), 1), 'max': round(float(20 * np.log10(np.abs(x).max() + 1e-9)), 1), 'centroid': round(cen), 'crest': round(crest, 1)}
    o = out[name]; print('%-12s len %6.2f  onset %5.2f  peak %5.2f  rms %6.1f  max %6.1f  centroid %5d Hz  crest %4.1f dB' % (name, o['len'], o['onset'], o['peak'], o['rms'], o['max'], o['centroid'], o['crest']))
    fam.setdefault(re.sub(r'(_v)?\d*$', '', name), []).append(name)
json.dump(out, open('sfx/anchors.json', 'w'), indent=1)
print('\nfamilies with several takes (a spread of 15 percent or more in length and centroid means they sound different):')
for k, v in fam.items():
    if len(v) < 2 or k.startswith(('riser', 'braam')): continue
    L = np.array([out[i]['len'] for i in v]); C = np.array([out[i]['centroid'] for i in v])
    print('  %-9s %2d takes  length %.2f-%.2f s (spread %3.0f%%)  centroid %d-%d Hz (spread %3.0f%%)' % (k, len(v), L.min(), L.max(), 100 * (L.max() - L.min()) / L.mean(), C.min(), C.max(), 100 * (C.max() - C.min()) / C.mean()))
bad = [k for k, v in out.items() if v['max'] > -0.2 or v['max'] < -30]
print('clipping or silent:', bad or 'none')
