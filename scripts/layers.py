"""layers.py: turn every full scene (art-src/px-NN-scene-*.png) into two layers, so a finished picture still has depth:
  remotion/public/art/NN-scene-X.jpg      the sharp scene with its people painted out (only a thin edge ever shows)
  remotion/public/art/NN-scene-X-fg.png   the people, same frame, soft edge
full('NN-scene-X') in kit.ts draws both. 2880 px wide (Lanczos plus a light unsharp) so the 4K stays crisp.
People are found by macOS Vision (~/.docucast/bin/mask, built by setup.sh install). import-art.sh runs this.
Usage: ./py layers.py [name ...]   (no names = every scene whose layers are missing or older than its picture)"""
import cv2, numpy as np, subprocess, glob, os, sys, tempfile
os.chdir(os.path.dirname(os.path.abspath(__file__)))
MASK = os.path.expanduser('~/.docucast/bin/mask'); only = sys.argv[1:]; tmp = tempfile.mkdtemp() + '/m.png'
os.makedirs('remotion/public/art', exist_ok=True)
for f in sorted(glob.glob('art-src/px-*-scene-*.png')):
    n = os.path.basename(f)[3:-4]; out = f'remotion/public/art/{n}'
    if only and not any(o in n for o in only): continue
    if not only and os.path.exists(out + '-fg.png') and os.path.getmtime(out + '-fg.png') > os.path.getmtime(f): continue
    im = cv2.imread(f)[:, :, :3]; h, w = im.shape[:2]
    r = subprocess.run([MASK, f, tmp], capture_output=True, text=True)
    m = cv2.imread(tmp, 0) if 'ok' in r.stdout else np.zeros((h, w), np.uint8)
    if m.shape != (h, w): m = cv2.resize(m, (w, h))
    W = 2880; H = round(h * W / w)
    def up(x):
        y = cv2.resize(x, (W, H), interpolation=cv2.INTER_LANCZOS4); b = cv2.GaussianBlur(y, (0, 0), 2.2)
        return cv2.addWeighted(y, 1.45, b, -0.45, 0)
    s = w / 768; sm = cv2.resize(im, (768, round(h / s)))
    mm = cv2.dilate((cv2.resize(m, (sm.shape[1], sm.shape[0])) > 40).astype(np.uint8) * 255, np.ones((11, 11)))
    ip = cv2.inpaint(sm, mm, 5, cv2.INPAINT_TELEA) if mm.any() else sm
    big = up(im); ipb = cv2.resize(ip, (W, H), interpolation=cv2.INTER_CUBIC)
    a = cv2.GaussianBlur(cv2.resize(cv2.dilate((m > 60).astype(np.uint8) * 255, np.ones((9, 9))), (W, H)), (0, 0), 4)[..., None] / 255.
    cv2.imwrite(out + '.jpg', (big * (1 - a) + ipb * a).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 94])
    mu = cv2.resize(cv2.erode(m, np.ones((2, 2))), (W, H), interpolation=cv2.INTER_CUBIC)
    cv2.imwrite(out + '-fg.png', np.dstack([big, mu]), [cv2.IMWRITE_PNG_COMPRESSION, 3])
    print(n, (w, h), 'people', round((m > 128).mean() * 100), '%')
