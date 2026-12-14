"""pieces.py: do the shots and the image list agree?  Run in the video folder:  ./py pieces.py
Reads every pl('..'), cut('..'), fg('..'), ph('..') in remotion/src/shots*.tsx and compares it with art-src/queue.json and
the images made. Prints what a shot uses that nobody asked ChatGPT for (MISSING), images asked for that no shot uses (UNUSED),
how many times each piece appears, and the image count per minute of film (plan 8 to 15)."""
import glob, json, os, re, collections
Q = [n for p, n in json.load(open('art-src/queue.json'))] if os.path.exists('art-src/queue.json') else []
used = collections.Counter()
for f in sorted(glob.glob('remotion/src/shots*.tsx')):
    for m in re.finditer(r"\b(?:pl|cut|fg|ph)\(\s*'([^']+)'", open(f).read()):
        n = m.group(1); used[n if n.startswith('art/') else f'px-{n}.png'] += 1
used = collections.Counter({k.replace('art/', ''): v for k, v in used.items()})
made = {os.path.basename(f) for f in glob.glob('art-src/px-*.png')}
miss = [n for n in used if n not in Q and n not in made]
unused = [n for n in Q if n not in used]
for n in sorted(used): print(f'{used[n]:2d}x', n, '' if n in made else ('(queued)' if n in Q else ''))
print('\nMISSING (used in a shot, not in queue.json):', miss or 'none')
print('UNUSED (in queue.json, no shot uses it):', unused or 'none')
try:
    end = json.load(open('remotion/src/timeline.json'))['end']; print(f'{len(Q)} images / {end / 60:.1f} min = {len(Q) / (end / 60):.1f} a minute')
except Exception: pass
