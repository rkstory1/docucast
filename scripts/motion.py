# motion.py <video> [seconds] : per-frame camera motion (zoom %/s, pan px/s at 1920 wide), parallax spread and
# smoothness, measured inside shots. Prints a summary and writes <video>.motion.json
import sys, json, cv2, numpy as np
path = sys.argv[1]; maxs = float(sys.argv[2]) if len(sys.argv) > 2 else 120
cap = cv2.VideoCapture(path); fps = cap.get(cv2.CAP_PROP_FPS) or 30
SW, SH = 640, 360; K = 1920 / SW
prev = None; rows = []; i = 0
while True:
    ok, fr = cap.read()
    if not ok or i / fps > maxs: break
    g = cv2.cvtColor(cv2.resize(fr, (SW, SH), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    if prev is not None:
        diff = float(np.mean(cv2.absdiff(g, prev)))
        row = {'f': i, 'diff': diff, 'cut': False, 'zoom': 0.0, 'tx': 0.0, 'ty': 0.0, 'par': 0.0, 'ok': False}
        pts = cv2.goodFeaturesToTrack(prev, 400, 0.01, 8)
        if pts is not None and len(pts) > 30:
            nxt, st, err = cv2.calcOpticalFlowPyrLK(prev, g, pts, None, winSize=(21, 21), maxLevel=3)
            a = pts[st[:, 0] == 1].reshape(-1, 2); b = nxt[st[:, 0] == 1].reshape(-1, 2)
            if len(a) > 30:
                M, inl = cv2.estimateAffinePartial2D(a, b, method=cv2.RANSAC, ransacReprojThreshold=1.0)
                if M is not None:
                    s = float(np.hypot(M[0, 0], M[1, 0]))
                    # translation of the frame centre
                    c = np.array([SW / 2, SH / 2]); c2 = M[:, :2] @ c + M[:, 2]
                    flow = np.linalg.norm(b - a, axis=1)
                    # residual motion after removing the global (camera) model = things moving differently = parallax
                    pred = (M[:, :2] @ a.T).T + M[:, 2]
                    res = np.linalg.norm(b - pred, axis=1)
                    row.update(ok=True, zoom=(s - 1) * 100 * fps, tx=float(c2[0] - c[0]) * K * fps, ty=float(c2[1] - c[1]) * K * fps,
                               par=float(np.percentile(res, 90)) * K * fps, inl=float(inl.mean()), mflow=float(np.median(flow)) * K * fps)
        rows.append(row)
    prev = g; i += 1
# cuts: big frame difference spikes
d = np.array([r['diff'] for r in rows]); med = np.median(d)
for k, r in enumerate(rows):
    if r['diff'] > max(12, med * 6): r['cut'] = True
# shots
shots = []; cur = []
for r in rows:
    if r['cut']:
        if len(cur) > 8: shots.append(cur)
        cur = []
    elif r['ok']: cur.append(r)
if len(cur) > 8: shots.append(cur)
def stat(v): v = np.array(v); return [round(float(np.percentile(np.abs(v), p)), 2) for p in (25, 50, 75, 90)]
allr = [r for s in shots for r in s[2:-2]]
zoom = [r['zoom'] for r in allr]; pan = [np.hypot(r['tx'], r['ty']) for r in allr]; par = [r['par'] for r in allr]
still = np.mean([(abs(r['zoom']) < 0.25 and np.hypot(r['tx'], r['ty']) < 3 and r['par'] < 6) for r in allr])
camstill = np.mean([(abs(r['zoom']) < 0.25 and np.hypot(r['tx'], r['ty']) < 3) for r in allr])
# smoothness: frame to frame change of zoom speed and pan speed inside shots (jerkiness), relative to the speed
jz = []; jp = []
for s in shots:
    z = np.array([r['zoom'] for r in s[2:-2]]); x = np.array([r['tx'] for r in s[2:-2]]); y = np.array([r['ty'] for r in s[2:-2]])
    if len(z) < 6: continue
    jz += list(np.abs(np.diff(z))); jp += list(np.hypot(np.diff(x), np.diff(y)))
print(path.split('/')[-1], f'{fps:.0f} fps, {len(rows)/fps:.0f} s, {len(shots)} shots, mean shot {np.mean([len(s) for s in shots])/fps:.1f} s')
print('  zoom speed %/s   p25 p50 p75 p90:', stat(zoom))
print('  pan speed px/s   p25 p50 p75 p90:', stat(pan))
print('  parallax px/s    p25 p50 p75 p90:', stat(par))
print(f'  frames with nothing moving: {still*100:.0f}% | camera still: {camstill*100:.0f}%')
print('  zoom jitter (%/s change per frame) p50 p90:', [round(float(np.percentile(jz, p)), 2) for p in (50, 90)], '| pan jitter px/s p50 p90:', [round(float(np.percentile(jp, p)), 1) for p in (50, 90)])
json.dump({'fps': fps, 'rows': rows}, open(path + '.motion.json', 'w'))
