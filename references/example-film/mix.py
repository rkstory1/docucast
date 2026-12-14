"""mix.py: the sound cue sheet (from 023, LEGO: 13 minutes, 116 shots). Most effects come straight from the edit: remotion/dump-shots.mjs writes src/events.json (every transition, arrival, highlighted word, tag,
caption, year, counter and photo with its time), and the rules below turn each one into its sound. The music and the
big moments (title sting, the three fires, the chapter cards) are placed by hand.
node remotion/dump-shots.mjs (after any edit change)  then  ./py mix.py  ->  out/mix.wav (and the three stems)"""
from sound import *

E = json.load(open('remotion/src/events.json'))
S = {s['id']: s['start'] for s in E}
c = cue


def cut(t, w='whoosh1', level=-12, hit=None, hl=-9):
    """a transition: the whoosh peaks on the cut, an optional low hit lands just after it"""
    fx(w, t, level)
    if hit: fx(hit, t + 0.04, hl)


def drop(t, paper='paper1', thud=-13):
    """a print lands on the table"""
    fx(paper, t + 0.1, -9, anchor='onset'); fx('woodblock', t + 0.3, thud - 4, anchor='onset')


def ticks(t0, t1, level=-21, step=0.085):
    """a counter rolling"""
    many('typekey', t0, step, max(2, int((t1 - t0) / step)), level, kind='tick')


def label(t, level=-15):
    """a name tag or a caption arriving"""
    fx('paper2', t, level, anchor='onset'); many('typekey', t + 0.08, 0.07, 3, level - 4, kind='tick')


def near(t, kinds, w=0.35):
    return any(abs(f['t'] - t) < w and f['kind'] in kinds for f in FX)


# ------------------------------------------------------------------ music: the generated beds of music.py (no track of our own for this demo)
# music(name, src, t0, t1, level, fin, fout, duck, keys): the file's second `src` plays at video second t0 until t1; keys lift or drop it.
BED = -30.5
T = lambda i: S[i]
card = lambda t: [(t - 0.3, 0), (t + 0.1, 8), (t + 2.1, 8), (t + 2.6, 0)]
music('bed-calm', 2.0, 0.0, T('next in line') + 0.8, BED, fin=0.4, fout=1.6, duck=3, keys=[(T('his name') - 0.2, 0), (T('his name'), 5), (T('his name') + 1.8, 1)])
music('bed-tense', 6.0, T('next in line') - 0.8, T('stands') + 0.6, BED - 0.5, fin=1.6, fout=1.2, duck=3,
      keys=[(T('throws') - 0.1, 3), (T('throws') + 2.0, 0), (T('hospital'), -2)])
music('bed-drama', 100.0 - (T('fires') - T('stands')), T('stands') - 0.4, END, BED + 0.5, fin=1.2, fout=3.0, duck=3,
      keys=[(T('bullets'), 0), (T('stay alive') - 0.4, -6), (T('both gone') - 0.2, -3), (T('both gone') + 1.0, 0)])

# ------------------------------------------------------------------ the big moments, by hand (the story's own sounds)
fx('riser1', c(1, 'his', 0) + 0.0, -9, dur=2.4)                          # climbs into the name
fx('hit4', c(1, 'franz'), -4); fx('braam', c(1, 'franz'), -10, anchor='onset'); fx('subdrop', c(1, 'franz') + 0.05, -7, anchor='onset')
fx('hit2', c(1, 'dead'), -8); fx('subdrop', c(1, 'dead'), -10, anchor='onset')
fx('hit3', c(1, 'war'), -11)
fx('bomb', c(4, 'bomb') - 0.05, -7); fx('hit1', c(4, 'bomb') + 0.02, -8)
fx('bomb', c(4, 'explodes') + 0.1, -2); fx('hit4', c(4, 'explodes') + 0.12, -8); fx('gasp', c(4, 'hurt') - 0.25, -12, anchor='onset')
fx('gasp', c(4, 'bounces') + 0.7, -16, anchor='onset')
fx('shutter', c(3, 'bombs') - 0.05, -22, anchor='onset'); fx('woodblock', c(3, 'pistols'), -12, anchor='onset')
fx('hit2', c(3, 'youngest') - 0.2, -11); fx('hit4', c(3, 'princip'), -8)
fx('hit1', c(6, 'princip') - 0.1, -9)
for k, dt in enumerate((0.0, 0.52)):                                     # two shots
    fx('gunshot' if k == 0 else 'gunshot_v1', c(6, 'twice') + 0.05 + dt, -3 - 2 * k); fx('hit2', c(6, 'twice') + 0.07 + dt, -9 - k)
fx('gasp', c(6, 'neck') + 0.3, -13, anchor='onset')
fx('hit1', c(6, 'neck'), -10); fx('hit3', c(6, 'wife') - 0.2, -11)
fx('hit4', c(6, 'gone') - 0.05, -9); fx('subdrop', c(6, 'gone'), -8, anchor='onset')
fx('hit1', END - 1.6, -10); fx('bell', c(6, 'children') + 0.3, -21, anchor='onset'); fx('paper', c(6, 'hears') - 0.1, -22)
fx('cheer', S['sarajevo morning'] + 0.6, -22, anchor='onset')
fx('cheer', S['europe at war'] + 0.4, -20, anchor='onset')

# ------------------------------------------------------------------ every shot, from the edit
WH = ['whoosh1', 'whoosh2', 'whoosh3']
for i, s in enumerate(E):
    t0, tin = s['start'], s['tin']
    if s['id'] in ('title',) or re.fullmatch(r'ch\d', s['id']): pass
    elif tin == 'cut': cut(t0, 'whoosh2', -11, 'hit3', -9)
    elif tin == 'bloom': fx('whoosh1', t0, -14); fx('shimmer', t0 + 0.05, -17, anchor='onset', dur=1.6)
    elif tin == 'melt': fx('whoosh3', t0, -16)
    elif tin == 'zoom': cut(t0, 'whoosh2', -13)
    elif len(E) > 100 and i % 2 and not near(t0, ('hit', 'braam', 'subdrop'), 1.6): fx('hit1', t0 + 0.04, -12)   # many short scenes (027: 213): every second change is a low hit, not a whoosh
    else: fx(WH[(i // 2) % 2 if len(E) > 100 else i % 2], t0, -13)
    firstword = True
    for e in s['events']:
        k, t = e['k'], e.get('t')
        if t is None: continue
        if k == 'cut' and not e.get('blur'):
            if t - t0 > 0.8 and not near(t, ('whoosh', 'riser', 'paper'), 3.0): fx('whoosh1', t, -21, dur=0.55)
        elif k == 'word':
            if e['hi'] and not near(t, ('hit', 'braam', 'subdrop'), 1.6): fx('hit2' if e.get('size', 0) >= 150 else 'hit1', t, -9 if e.get('size', 0) >= 150 else -11)
        elif k in ('tag', 'cap'): label(t, -16 if k == 'tag' else -17)
        elif k == 'photo': drop(t)
        elif k == 'count':
            d = (e.get('dur') or 24) / 30; ticks(t, t + d, -22)
        elif k == 'year':
            d = min(1.0, (e.get('dur') or 26) / 30); fx('rewind', t, -18, anchor='onset', dur=d, fade=0.1); ticks(t, t + d, -23, 0.07)
        elif k == 'tape': fx('tape', t, -8, anchor='onset'); fx('tape', t + 0.13, -9, anchor='onset')
        elif k in ('ring', 'arrow'): fx('pencil', t, -9, anchor='onset')
        elif k == 'quote': fx('paper2', t, -13, anchor='onset')

# ------------------------------------------------------------------ ambience beds: the place of each shot (written by hand)
def span(a, b): return S[a], (S[b] if b in S else END)
bed('street', *span('sarajevo morning', 'europe at war'), -37, fin=0.6, fout=0.8, src=2)
bed('birds', *span('sarajevo morning', 'rides'), -42, fin=0.8, fout=0.8, src=10)
bed('engine', *span('rides', 'europe at war'), -38, fin=0.5, fout=0.8, src=1)
bed('crowd', *span('europe at war', 'his name'), -33, fin=0.3, fout=0.6, src=4)
bed('street', *span('his name', 'next in line'), -39, fin=0.5, fout=0.8, src=9)
bed('room', *span('next in line', 'empire rules bosnia'), -40, fin=0.6, fout=0.6)
bed('street', *span('empire rules bosnia', 'treaties'), -38, fin=0.5, fout=0.6, src=5)
bed('room', *span('treaties', 'pulled in'), -39, fin=0.5, fout=0.6)
bed('wind', *span('pulled in', 'along the river'), -40, fin=0.6, fout=0.8)
bed('street', *span('along the river', 'bosnian serbs'), -38, fin=0.6, fout=0.8, src=12)
bed('clock', *span('bosnian serbs', 'princip'), -34, fin=0.6, fout=0.8)
bed('street', *span('princip', 'bounces'), -38, fin=0.5, fout=0.5, src=3)
bed('crowd', *span('bounces', 'hospital'), -32, fin=0.3, fout=1.2, src=8)
bed('room', *span('hospital', 'changes route'), -40, fin=0.6, fout=0.6)
bed('engine', *span('changes route', 'stands'), -37, fin=0.5, fout=0.4, src=3)
bed('street', *span('stands', 'fires'), -40, fin=0.4, fout=0.3, src=14)
bed('wind', *span('fires', 'both gone'), -41, fin=0.3, fout=0.6, src=3)
bed('room', S['both gone'] - 0.2, END, -38, fin=0.6, fout=2.5)
bed('crowd', S['both gone'], END - 0.5, -42, fin=1.0, fout=2.5, src=15)

render(fx_bus=-9.5, amb_bus=-3)     # music and effects were heard as too high at first; the reference videos measured 16 dB under the voice
