"""look.py: does the film look like the ones people stay for? One frame a second, the the method of references/retention-study.md.
  ./py look.py remotion/out/half.mp4 [from=0] [seconds=60]
Targets for the first 60 s (in brackets the three reference films of the study: A / B / C): face on screen over 55% (23 / 55 / 37), a face at least a tenth of the frame tall over 55%,
sharp detail over 60% (49 / 53 / 25), brightness over 90 (115 / 71 / 71), no frame under 25% detail."""
import cv2, sys, os, subprocess, tempfile, numpy as np
f = sys.argv[1]; t0 = float(sys.argv[2]) if len(sys.argv) > 2 else 0; n = int(sys.argv[3]) if len(sys.argv) > 3 else 60
c = cv2.VideoCapture(f); d = tempfile.mkdtemp(); R = []; P = []
for i in range(n):
    c.set(cv2.CAP_PROP_POS_MSEC, (t0 + i) * 1000); ok, im = c.read()
    if not ok: break
    g = cv2.cvtColor(cv2.resize(im, (640, 360), interpolation=cv2.INTER_LINEAR), cv2.COLOR_BGR2GRAY).astype(float)
    e = np.zeros((360, 640)); e[:, 1:] += abs(np.diff(g, axis=1)); e[1:, :] += abs(np.diff(g, axis=0))
    R.append((g.mean(), (e.reshape(9, 40, 16, 40).mean((1, 3)) > 6).mean() * 100))
    p = f'{d}/{i:04d}.jpg'; cv2.imwrite(p, cv2.resize(im, (960, 540))); P.append(p)
R = np.array(R); out = []
for k in range(0, len(P), 100):
    out += subprocess.run([os.path.expanduser('~/.docucast/bin/faces')] + P[k:k + 100], capture_output=True, text=True).stdout.split('\n')
F = np.array([float(l.split()[1]) for l in out if l.strip()])
row = [('face on screen %', (F > 0).mean() * 100, 55), ('face a tenth of the frame or more %', (F >= .10).mean() * 100, 55),
       ('sharp detail, median %', np.median(R[:, 1]), 60), ('brightness, mean', R[:, 0].mean(), 90)]
for k, v, t in row: print(f'{"ok  " if v >= t else "LOW "} {k}: {v:.0f} (want {t} or more)')
bad = [round(t0 + i) for i in range(len(R)) if R[i, 1] < 25]; print('frames under 25% detail at s:', bad or 'none')
run = []; s = None
for i, x in enumerate(list(F > 0) + [True]):
    if not x and s is None: s = i
    if x and s is not None:
        if i - s >= 6: run.append((round(t0 + s), round(t0 + i)))
        s = None
print('stretches of 6 s or more with no face:', run or 'none')
