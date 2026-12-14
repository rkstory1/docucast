"""qc-events.py: checks the edit from remotion/src/events.json (node remotion/dump-shots.mjs writes it) before any stills.
Every rule here is a mistake that reached the still sheets of 023 at least once:
  BARE    a shot whose first arrival (cut-out, word, tag, caption, photo, year, counter) comes more than 1.8 s after
          the shot starts and nothing stands in it from the start: the viewer sees an empty plate
  EARLY   an event before its shot starts (a cue on a word of the sentence before)
  LATE    an event after its shot has ended (never seen, or seen for a few frames)
  ORDER   a word of a kinetic line spoken more than 0.15 s before the word in front of it, or more than 6 s after it:
          usually a ref like 'the@the#2' that counts from the wrong place, so a word shows early or never
  SHORT   an arrival with less than 0.4 s of screen time before its shot ends
  LENGTH  a shot shorter than 2 s or longer than 16 s (chapter cards and the end screen are skipped)
Usage: ./py qc-events.py        (prints nothing but the summary when the edit is clean)"""
import json, re

E = json.load(open('remotion/src/events.json'))
TL = json.load(open('remotion/src/timeline.json'))
END = TL['end']
TIMED = ('cut', 'word', 'tag', 'cap', 'photo', 'year', 'count', 'quote', 'chap')
out = []
for i, s in enumerate(E):
    t0 = s['start']; t1 = E[i + 1]['start'] if i + 1 < len(E) else END
    sid = s['id']; card = bool(re.fullmatch(r'ch\d', sid)) or sid in ('title', 'end screen')
    ev = s['events']
    standing = any(e['k'] == 'cut' and e.get('t') is None and not e.get('blur') for e in ev) or \
        any(e['k'] in ('word', 'cap', 'tag', 'year', 'chap') and e.get('t') is not None and e['t'] - t0 < 0.4 for e in ev)
    arrivals = sorted(e['t'] for e in ev if e['k'] in TIMED and e.get('t') is not None and not (e['k'] == 'cut' and e.get('blur')))
    if not card and not standing and arrivals and arrivals[0] - t0 > 1.8:
        out.append(f'BARE   {sid!r} at {t0:.2f}: first arrival {arrivals[0] - t0:.1f} s in')
    for e in ev:
        t = e.get('t')
        if t is None: continue
        what = e.get('text') or e.get('src') or e['k']
        if t < t0 - 0.25: out.append(f'EARLY  {sid!r}: {e["k"]} {what!r} at {t:.2f}, shot starts {t0:.2f}')
        elif t > t1: out.append(f'LATE   {sid!r}: {e["k"]} {what!r} at {t:.2f}, shot ends {t1:.2f}')
        elif e['k'] in TIMED and t1 - t < 0.4 and not card: out.append(f'SHORT  {sid!r}: {e["k"]} {what!r} on screen {t1 - t:.2f} s')
    kins = {}
    for e in ev:
        if e['k'] == 'word': kins.setdefault(e.get('kin'), []).append(e)
    for ws in kins.values():
        for a, b in zip(ws, ws[1:]):
            if b['t'] < a['t'] - 0.15 or b['t'] - a['t'] > 6:
                out.append(f'ORDER  {sid!r}: {a["text"]!r} {a["t"]:.2f} then {b["text"]!r} {b["t"]:.2f}')
    if not card and not (2 <= t1 - t0 <= 16): out.append(f'LENGTH {sid!r}: {t1 - t0:.1f} s')
print('\n'.join(out))
print(f"{len(E)} shots, {sum(len(s['events']) for s in E)} events, {len(out)} to look at in stills (some may be meant: an empty plate held on purpose)")
