"""overlap.py: (1) words, tags, captions and counters of one shot on top of each other at the same time; (2) a kin word that arrives long before the rest of its line. Reads remotion/src/events.json (run dump-shots.mjs first). Cross-fades under 0.5 s and stacked counters ("21" over "more years") are fine."""
import json
E = json.load(open('remotion/src/events.json'))
for n, s in enumerate(E):
    end = E[n + 1]['start'] if n + 1 < len(E) else 1e9
    words = {}
    for e in s['events']:
        if e['k'] == 'word': words.setdefault(e['kin'], []).append(e['t'])
    boxes = []
    for e in s['events']:
        if e['k'] != 'span': continue
        t0 = min(words.get(e['i'], [e.get('t') or s['start']])) if e['kind'] == 'kin' else (e.get('t') or s['start'])
        t1 = (e['out'] + 0.45) if e.get('out') else end
        size = e.get('size') or 46; txt = e.get('text') or ''
        lines = txt.split('|'); L = max(len(l) for l in lines)
        w = L * size * (0.5 if e['kind'] != 'count' else 0.62) + (30 if e['kind'] == 'tag' else 0); h = size * 1.15 * len(lines)
        x = e.get('x') if e.get('x') is not None else 130; y = e.get('y') if e.get('y') is not None else 920
        if e['kind'] == 'cap' or e.get('align') == 'left': x0 = x
        else: x0 = x - w / 2
        boxes.append((e['kind'], txt, t0, t1, x0, y - h / 2, x0 + w, y + h / 2))
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            a, b = boxes[i], boxes[j]
            ot = min(a[3], b[3]) - max(a[2], b[2])
            ox = min(a[6], b[6]) - max(a[4], b[4]); oy = min(a[7], b[7]) - max(a[5], b[5])
            if ot > 0.15 and ox > 10 and oy > 8:
                print(f"{s['id']:22} {max(a[2], b[2]):7.1f}s  {a[0]} '{a[1][:28]}'  x  {b[0]} '{b[1][:28]}'  ({ot:.1f} s)")
# a word of a kin line that arrives long before the next word of the same line: it matched an earlier spoken word
# ("His", "A", "The" said earlier in the shot); anchor it with word@nextword
for s in E:
    g = {}
    for e in s['events']:
        if e['k'] == 'word': g.setdefault(e['kin'], []).append(e)
    for l in g.values():
        for a, b in zip(l, l[1:]):
            if b['t'] - a['t'] > 1.3: print(f"{s['id']:22} {a['t']:7.1f}s  EARLY WORD '{a['text']}' then '{b['text']}' {b['t'] - a['t']:.1f} s later")
