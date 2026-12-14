"""plan.py: the engine that turns film.py into the film (made for 027, Rolex: 213 shots, 189 pictures). film.py holds the characters and one
S() line per shot: the words it covers, the picture, the camera, the label. Writes art-src/queue.json (prompts), shots.md (readable plan) and remotion/src/specs.json (the edit).
Run after any change:  python3 plan.py && node remotion/dump-shots.mjs"""
import json, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
TL = {p['n']: p for p in json.load(open('remotion/src/timeline.json'))['parts']}; END = json.load(open('remotion/src/timeline.json'))['end']
pe = lambda n: TL[n]['start'] + TL[n]['dur']

# ---------------------------------------------------------------- picture prompts
STYLE = ("bright cinematic painted realism, like a still from a prestige period film: photoreal faces, clear natural light, rich varied colors, "
 "crisp detail everywhere. DEEP FOCUS: the foreground, the people AND the background are all sharp, no background blur, no heavy darkness, no vignette")
CLEAN = "Correct hands and faces. No readable text, no letters, no numbers, no logos, no brand marks, no watermark, no border."
# film.py adds what this film's object must look like, for example: CLEAN += " Every watch is plain and unbranded: a blank dial with simple stick markers and two hands."
NP = 'art-src/numbers.json'; NUMS = json.load(open(NP)) if os.path.exists(NP) else {}
def num(scene):
    """a picture keeps its number for good, so a finished image is never renamed by a later edit"""
    if scene not in NUMS: NUMS[scene] = max(NUMS.values(), default=0) + 1
    return f'{NUMS[scene]:03d}-scene-{scene}'

Q = {}; ROWS = []; SPECS = []
BUTTER, SKY, SALMON, PEACH, GREEN, LAV, PINK = 'BUTTER SKY SALMON PEACH GREEN LAV PINK'.split()
ACC = [BUTTER]; CYC = [('push', 'left'), ('zoom', None), ('push', 'up'), ('cut', None), ('push', 'left'), ('melt', None), ('push', 'right'), ('cut', None)]
st = {'i': 0, 'prev': None, 'x': 1}
C = dict(ap=0, amp=4); LOOK = dict(vig=.22, grain=.07, flow=.2)

def img(name, prompt, people=True):
    lead = "the people are the subject, their faces clearly visible and large enough to read the emotion. Leave a little space above every head. " if people else ""
    Q[name] = f"Create one wide landscape image (3:2). A complete film scene, {lead}Style: {STYLE}. {CLEAN} Scene: {prompt}"
    # OBJ (set in film.py and added to CLEAN) describes the film's object; it is left out of prompts that do not show it,
    # or ChatGPT puts the object into every scene (026: trunks everywhere)
    if OBJ and not any(w in prompt.lower() for w in OBJ_WORDS): Q[name] = Q[name].replace(OBJ, '')
    # ERA: what the period must and must not show (026: oil and gas lamps only, no Sacre-Coeur, no Eiffel Tower before 1889).
    # A string, or a function of the prompt that returns one. Left out of prompts that say "today".
    era = ERA(prompt) if callable(ERA) else ERA
    if era and 'today' not in prompt: Q[name] = Q[name].replace(' Scene: ', f' True to its year: {era}. Scene: ', 1)

def full(n, fy=.2, fx=None, s=1.1, d=170):
    r = {'fy': fy};
    if fx is not None: r['fx'] = fx
    return [dict(k='plate', src=f'art/{n}.jpg', z=0, s=s, **r), dict(k='plate', src=f'art/{n}-fg.png', z=-d, s=s, **r)]

def tagi(text, at, x=960, y=905, size=None, bg=None):
    return dict(k='tag', text=text, x=x, y=y, at=at, size=size or max(58, min(140, round(2300 / len(text)))), bg=bg or ACC[0])

def S(id, p, at, line, scene, prompt=None, key=None, tag=None, fy=.2, fx=None, s=None, tin=None, z=None, x=None, y=None, air='dust', people=True, extra=(), d=170):
    """scene = picture name (number added), prompt None = the picture is used again"""
    i0, i1 = find(p, line); W = TL[p]['words']; at = round(W[i0]['s'] - .2, 3) if SPECS else 0
    if prompt: scene = num(scene); img(scene, prompt, people)
    else:
        m = [n for n in Q if n.split('-scene-')[1] == scene]; assert m, scene; scene = m[0]
    if tin is None:
        while True:
            t = CYC[st['i'] % len(CYC)]; st['i'] += 1
            if t != st['prev']: break
        tin = t
    st['prev'] = tin
    inside = [norm(w['w']) for w in W[i0:i1]]
    for k in ([key] if isinstance(key, str) else key or []): assert norm(k.split('#')[0]) in inside, f'{id}: glide word {k!r} is not in the line'
    for t in ([tag] if isinstance(tag, dict) else tag or []) + list(extra):
        r = t.get('at')
        if isinstance(r, str): assert norm(re.split('[#+-]', r)[0]) in inside, f'{id}: label word {r!r} is not in the line'
    T = {'type': tin[0]}
    if tin[0] in ('push',): T.update(dir=tin[1], dur=12)
    elif tin[0] == 'zoom': T.update(dur=14)
    elif tin[0] == 'melt': T.update(dur=14)
    elif tin[0] == 'bloom': T.update(dur=12, color='#ffe9c0')
    st['x'] *= -1
    keys = [key] if isinstance(key, str) else (key or [])
    cam = {'z': z or ([55, 38] + [[f'{k}-4' if k[-1].isalpha() or '#' in k else k, 68 if i == 0 else 38] for i, k in enumerate(keys)] if keys else [55, 50]),
           'x': x or [24 * st['x'], -12 * st['x']], **C}
    if y: cam['y'] = y
    items = full(scene, fy, fx, s or (1.14 if tin == ('push', 'up') else 1.1), d)
    if air == 'dust': items.append(dict(k='dust', z=-250, n=34, o=.3))
    elif air == 'fog': items.append(dict(k='fog', z=-300, color='#ffffff', o=.08, y=900))
    elif air == 'rain': items.append(dict(k='rain', o=.2, z=200))
    elif air == 'snow': items.append(dict(k='dust', z=-250, n=90, o=.8, color='#ffffff'))
    if tag: items += tag if isinstance(tag, list) else [tag]
    items += list(extra)
    spec = dict(id=id, p=p, at=at, cam=cam, items=items, **LOOK)
    if SPECS: spec['tin'] = T
    SPECS.append(spec); ROWS.append((id, p, at, line, scene, bool(prompt), tin, tag))

def CARD(id, after, n, title, scene, prompt, accent, people=True, fy=.2):
    ACC[0] = accent; scene = num(scene); img(scene, prompt, people); st['prev'] = ('zoom', None)
    SPECS.append(dict(id=id, p=after, at=round(pe(after) + .1, 3), tin=dict(type='zoom', dur=14), cam=dict(z=[55, 46], x=[-30, 18], **C),
        items=full(scene, fy) + [dict(k='tag', text=n, x=960, y=720, at=4, size=64, bg='#ffffff'), dict(k='tag', text=title, x=960, y=905, at=8, size=min(150, round(2500 / len(title))), bg=accent)], **LOOK))
    ROWS.append((id, after, 'card', title, scene, True, 'zoom', None))

import re
def norm(t): return re.sub(r"[^a-z0-9']", '', t.lower())
POS = {}
def find(p, line):
    """the index of the line's first word in part p, searched after the previous shot of the same part"""
    ws = [norm(w['w']) for w in TL[p]['words']]; L = [norm(x) for x in line.split() if norm(x)]
    for i in range(POS.get(p, 0), len(ws)):
        if ws[i:i + min(4, len(L))] == L[:4]: POS[p] = i + 1; return i, i + len(L)
    raise SystemExit(f'part {p}: not found in order: {line!r}')

def PH(src, at, cx, cy, w, h, **o): return {**dict(k='photo', src=f'art/{src}', at=at, cx=cx, cy=cy, w=w, h=h, z=-90, zoom=1.12, move=[0, 0, .6]), **o}
def END_SCREEN(scene, prompt, sec_after=.5, fy=.9):
    """the last shot: music only, small people at the bottom, open sky above for YouTube's two video cards"""
    n = max(TL); scene = num(scene); img(scene, prompt, False)
    SPECS.append(dict(id='end screen', p=n, at=round(pe(n) + sec_after, 3), tin=dict(type='bloom', dur=20, color='#ffe9c0'), cam=dict(z=[55, 12], x=[-20, 3], **C),
        items=full(scene, fy) + [dict(k='dust', z=-250, n=40, o=.35)], **LOOK))
    ROWS.append(('end screen', n, 'end', 'music only', scene, True, 'bloom', None))
OBJ, OBJ_WORDS, ERA = '', (), ''   # film.py may set these (see img)
exec(open('film.py').read())


json.dump(NUMS, open(NP, 'w'), indent=0)
json.dump([[p, f'px-{n}.png'] for n, p in Q.items()], open('art-src/queue.json', 'w'), indent=0)
json.dump(SPECS, open('remotion/src/specs.json', 'w'), indent=0)
with open('shots.md', 'w') as f:
    f.write(f'# Shot plan\n\n{len(SPECS)} shots, {len(Q)} pictures. Made by plan.py from film.py (edit film.py, not this file).\n\n| # | Part | Starts on | Words | Picture | Label |\n|---|---|---|---|---|---|\n')
    for i, (id, p, at, line, sc, new, tin, tag) in enumerate(ROWS, 1):
        lab = ', '.join(t.get('text', t.get('src', '')) for t in ([tag] if isinstance(tag, dict) else tag or []))
        f.write(f'| {i} | {p} | {at} | {line} | {sc}{"" if new else " (again)"} | {lab} |\n')
open('remotion/src/shots.tsx', 'w').write('''// the shots are data, written by ../../plan.py from ../../film.py. Edit film.py and run plan.py, never this file.
import type { Spec } from './scene';
import S from './specs.json';
import { SKY, SALMON, BUTTER, PEACH, GREEN, LAV, PINK } from './kit';
const COL: Record<string, string> = { SKY, SALMON, BUTTER, PEACH, GREEN, LAV, PINK };
export const SPECS: Spec[] = (S as any[]).map((s) => ({ ...s, items: s.items.map((i: any) => (i.bg && COL[i.bg] ? { ...i, bg: COL[i.bg] } : i)) }));
''')
print(len(SPECS), 'shots,', len(Q), 'pictures,', round((END - 20) / len(SPECS), 2), 's a shot')
