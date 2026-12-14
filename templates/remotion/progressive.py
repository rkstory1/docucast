"""progressive.py: render the 4K segment by segment as soon as every picture a segment uses is real (not a placeholder).
Each run imports new ChatGPT images, renders the FIRST ready segment that is not done yet, then exits, so the session
can look at the new images and that segment's stills before the next one. Exits early (code 3) when nothing is ready
for 40 minutes, and prints ALL DONE (and joins out/video-2x.mp4) when every segment is rendered.
Run from remotion/:  python3 progressive.py"""
import json, math, os, subprocess, sys, time

os.chdir(os.path.dirname(os.path.abspath(__file__)))
SEG = 100.0
END = math.ceil(json.load(open('src/timeline.json'))['end'] * 30) / 30
E = json.load(open('src/events.json'))
starts = [s['start'] for s in E] + [END]


def needs(a, b):
    """art files used by shots that overlap [a, b), with a 1 s margin for transitions"""
    out = set()
    for i, s in enumerate(E):
        if starts[i + 1] + 1 < a or starts[i] - 1 > b: continue
        for e in s['events']:
            src = e.get('src') or ''
            if src.startswith('art/'): out.add(src[4:])   # a full scene shows up as NN-scene-X.jpg and NN-scene-X-fg.png
    return out


def missing(names):
    ph = set(l.strip() for l in open('public/art/.placeholders') if l.strip())
    q = lambda n: 'px-' + n.replace('-fg.png', '').replace('.jpg', '') + '.png' if '-scene-' in n else n   # its name in the ChatGPT queue
    return sorted(n for n in names if q(n) in ph or not os.path.exists('public/art/' + n))


segs = []
a, i = 0.0, 0
while a < END:
    b = min(a + SEG, END); segs.append((i, a, b)); a = b; i += 1

t0 = time.time()
while True:
    subprocess.run(['bash', '../import-art.sh'], capture_output=True)
    todo = [s for s in segs if not os.path.exists(f'out/seg/s{s[0]:02d}.mp4')]
    if not todo:
        open('out/seg/list.txt', 'w').write(''.join(f"file 's{s[0]:02d}.mp4'\n" for s in segs))
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'out/seg/list.txt', '-c', 'copy', 'out/video-2x.mp4'], check=True)
        print('ALL DONE, joined out/video-2x.mp4'); sys.exit(0)
    ready = [s for s in todo if not missing(needs(s[1], s[2]))]
    if ready:
        n, a, b = ready[0]
        print(time.strftime('%H:%M'), f'segment s{n:02d} {a:.1f}-{b:.1f}', flush=True)
        os.makedirs('out/seg', exist_ok=True)
        env = dict(os.environ, GL=os.environ.get('GL', 'angle'), CONC=os.environ.get('CONC', '6'))
        r = subprocess.run(['node', 'render.mjs', '2', str(a), str(b), f'seg/s{n:02d}.tmp'], env=env, capture_output=True, text=True)
        open(f'out/seg/s{n:02d}.log', 'w').write(r.stdout + r.stderr)
        if r.returncode: print('FAILED', r.stderr[-800:]); sys.exit(1)
        os.rename(f'out/seg/s{n:02d}.tmp.mp4', f'out/seg/s{n:02d}.mp4')
        left = [f's{s[0]:02d}:{len(missing(needs(s[1], s[2])))}' for s in todo if s[0] != n]
        print(time.strftime('%H:%M'), f'rendered s{n:02d}; still waiting (segment:missing images):', ' '.join(left)); sys.exit(0)
    if time.time() - t0 > 2400:
        print('nothing ready for 40 min:', ' '.join(f's{s[0]:02d}:{",".join(missing(needs(s[1], s[2]))[:4])}' for s in todo[:4])); sys.exit(3)
    time.sleep(90)
