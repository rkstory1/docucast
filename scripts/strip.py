"""strip.py: dark strips along an edge that last, with the shot they sit in (edge.py lists single frames, which are mostly the next
scene sliding in). Run in remotion/:  ../py ../strip.py            every finished 4K segment in out/seg
                                      ../py ../strip.py file.mp4   one whole film
A hit of more than about 4 samples is real: raise that shot's s or camera z, or lower x, then render its segment again (027)."""
import cv2, glob, json, re, sys
S = json.load(open('src/shots.json'))
F = [(f, 0) for f in sys.argv[1:]] or [(f, int(re.search(r's(\d+)\.mp4$', f)[1]) * 100) for f in sorted(glob.glob('out/seg/s[0-9][0-9].mp4'))]
for f, off in F:
    c = cv2.VideoCapture(f); i = 0; H = {}
    while c.grab():
        if i % 4 == 0:
            _, im = c.retrieve(); t = off + i / 30
            for k, a, b in (('left', im[:, :3], im[:, 12:30]), ('right', im[:, -3:], im[:, -30:-12]), ('top', im[:3], im[12:30]), ('bottom', im[-3:], im[-30:-12])):
                if a.mean() < 9 and b.mean() > 25: H.setdefault((k, ([s['id'] for s in S if s['at'] <= t] or ['?'])[-1]), []).append(round(t, 1))
        i += 1
    hits = {f'{k[0]}, shot "{k[1]}"': f'{v[0]} to {v[-1]} s, {len(v)} samples' for k, v in H.items() if len(v) > 2}
    print(f, hits or 'clean', flush=True)
