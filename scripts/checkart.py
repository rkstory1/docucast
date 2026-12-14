"""checkart.py [names...]: machine checks of finished ChatGPT images in art-src/ (all px-*.png when no name is given).
Run it after every import, BEFORE looking at the contact sheet. Exit 1 when something must be made again.

  cut-outs  must be RGBA with a real transparent area (alpha minimum 0, at least 8% of the pixels see-through). An image with no
            alpha, or a grey and white checkerboard baked into the pixels, is a failed cut-out: make it again with
            "fully transparent background (PNG with alpha channel)". Also flagged: subject touching the image edge (cropped).
  plates    must be wide (about 3:2), opaque, with detail in most of the frame (a flat or empty plate is made again) and
            not too dark.
Uses PIL and numpy (./py has both). It cannot see wrong hands, faces or stray writing: that is the contact sheet (sheet.py)."""
import glob, os, sys, site
sys.path.append(site.getusersitepackages())
import numpy as np
from PIL import Image

D = os.path.dirname(os.path.abspath(__file__))
names = [n if n.endswith('.png') else n + '.png' for n in sys.argv[1:]] or sorted(os.path.basename(f) for f in glob.glob(f'{D}/px-*.png'))
bad = 0


def detail(a):
    g = np.asarray(a.convert('L').resize((384, 256)), float)
    gx = np.abs(np.diff(g, axis=1))[:-1, :]; gy = np.abs(np.diff(g, axis=0))[:, :-1]
    e = (gx + gy)[:248, :376].reshape(31, 8, 47, 8).mean(axis=(1, 3))
    return float((e > 4.0).mean())


def checker(rgb, alpha):
    """a baked-in checkerboard: opaque corner pixels made of two light greys"""
    for sl in ((slice(0, 96), slice(0, 96)), (slice(0, 96), slice(-96, None)), (slice(-96, None), slice(0, 96)), (slice(-96, None), slice(-96, None))):
        c = rgb[sl].reshape(-1, 3).astype(int); aa = alpha[sl].reshape(-1)
        if (aa > 250).mean() < 0.9: continue
        if (np.abs(c[:, 0] - c[:, 1]).max() < 10) and c.min() > 170:
            v = np.unique((c[:, 0] // 8)); 
            if len(v) <= 4: return True
    return False


for n in names:
    p = f'{D}/{n}'
    if not os.path.exists(p): print('MISSING', n); bad += 1; continue
    im = Image.open(p); w, h = im.size; msg = []
    if '-cut-' in n:
        if im.mode != 'RGBA': msg.append('FAIL no alpha channel (mode ' + im.mode + ')')
        else:
            a = np.asarray(im.getchannel('A')); rgb = np.asarray(im.convert('RGB'))
            lo = int(a.min()); clear = float((a < 10).mean())
            if lo != 0: msg.append(f'FAIL alpha minimum {lo}: nothing is transparent')
            elif clear < 0.08: msg.append(f'FAIL only {clear:.0%} transparent')
            if checker(rgb, a): msg.append('FAIL a checkerboard is baked into the pixels')
            op = a > 40
            if op.any():
                ys, xs = np.where(op); edge = []
                if op[0].mean() > 0.03: edge.append('top')
                if op[-1].mean() > 0.03: edge.append('bottom')
                if op[:, 0].mean() > 0.03: edge.append('left')
                if op[:, -1].mean() > 0.03: edge.append('right')
                if edge: msg.append('WARN subject touches the ' + ' and '.join(edge) + ' edge (cropped?)')
                msg.append(f'info {w}x{h} alpha 0..{int(a.max())}, {clear:.0%} clear, subject {xs.max() - xs.min()}x{ys.max() - ys.min()} px')
    else:
        d = detail(im)
        if w / h < 1.3: msg.append(f'WARN not wide ({w}x{h}): a plate is 3:2')
        if im.mode == 'RGBA' and np.asarray(im.getchannel('A')).min() < 250: msg.append('WARN the plate has transparent parts')
        if d < 0.55: msg.append(f'FAIL only {d:.0%} of the frame has detail: flat or empty plate, make it again ("rich, dense, full of detail")')
        lum = float(np.asarray(im.convert('L')).mean())
        if lum < 35: msg.append(f'WARN very dark (mean {lum:.0f}/255)')
        msg.append(f'info {w}x{h}, detail {d:.0%}, brightness {lum:.0f}')
    bad += any(m.startswith(('FAIL', 'MISSING')) for m in msg)
    print(n, '|', '; '.join(msg))
print('\n' + (f'{bad} image(s) to make again' if bad else 'all passed the machine checks (now look at the contact sheet)'))
sys.exit(1 if bad else 0)
