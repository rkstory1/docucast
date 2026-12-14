"""mix.py: the sound cue sheet (template, runs as it is; the worked example is references/example-film/mix.py). Most effects come straight from the edit: remotion/dump-shots.mjs writes src/events.json (every transition, arrival, highlighted word, tag,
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


# ------------------------------------------------------------------ music
# Your own track: put an mp3 or wav in music/ (any name not starting with "bed-") and it plays under the whole film, ducked
# under the voice. List its source and licence in upload.md. With none, the generated beds music/bed-*.wav are used (made by
# ./py music.py music 120 when the folder was created): calm, then tense, then drama. They are beds, not a score.
# music(name, src, t0, t1, level, fin, fout, duck, keys): the file's second `src` plays at video second t0 until t1;
# keys = [(t, dB), ...] lifts the bed where the voice rests (title sting, chapter cards). Cut tracks on shot starts.
import glob, os
BED = -30.5
TITLE = S.get('title')
CH = {s['id']: s['start'] for s in E if re.fullmatch(r'ch\d', s['id'])}
card = lambda t: [(t - 0.3, 0), (t + 0.1, 8), (t + 2.1, 8), (t + 2.6, 0)]       # the music plays alone under a chapter card
BEDLEN = 120                                                                       # seconds in each generated bed


def bedmusic(name, t0, t1, level=BED, fin=1.2, fout=1.2, src=2.0, **k):
    """a generated bed from t0 to t1, chained in pieces when the bed file is shorter than the stretch"""
    first = True
    while t0 < t1 - 0.05:
        piece = min(t1 - t0, BEDLEN - src - 2); last = t0 + piece >= t1 - 0.05
        music(name, src, t0, t0 + piece + (0 if last else 0.8), level, fin=fin if first else 0.8, fout=fout if last else 0.8, duck=3, **k)
        t0 += piece; first = False


mine = [os.path.basename(f).rsplit('.', 1)[0] for f in sorted(glob.glob('music/*.mp3') + glob.glob('music/*.wav')) if not os.path.basename(f).startswith('bed-')]
if mine:
    music(mine[0], 0.0, 0.0, END, BED - 0.5, fin=0.4, fout=1.6, duck=3)                      # your track under the whole film
elif END < 90:
    bedmusic('bed-calm', 0.0, END, BED, fin=0.4, fout=1.6)                                    # a short film: one calm bed
else:
    bedmusic('bed-calm', 0.0, END * 0.40 + 1.5, BED, fin=0.4, fout=1.5)                       # calm, then tense, then drama
    bedmusic('bed-tense', END * 0.40, END * 0.78 + 1.5, BED - 0.5, fin=1.5, fout=1.5)
    bedmusic('bed-drama', END * 0.78, END, BED + 0.5, fin=1.5, fout=3.0)

# ------------------------------------------------------------------ the big moments, by hand (the story's own sounds)
if TITLE is not None:
    fx('riser2', TITLE, -5); fx('revcym', TITLE, -6)
    fx('braam', TITLE, -2, anchor='onset'); fx('hit4', TITLE, 0); fx('subdrop', TITLE + 0.05, -4, anchor='onset'); fx('shimmer', TITLE + 0.4, -12, anchor='onset', dur=3)
fx('hit1', END - 1.2, -10)

# ------------------------------------------------------------------ the chapter cards
for k, t in CH.items():
    fx('riser1', t + 0.35, -11); fx('braam', t + 0.35, -9, anchor='onset'); fx('hit2', t + 0.35, -7); fx('shimmer', t + 0.5, -16, anchor='onset', dur=2)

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

# ------------------------------------------------------------------ ambience beds: the place of each shot, merged into runs
def place(s):
    names = ' '.join(e.get('src', '') or '' for e in s['events'] if e['k'] == 'plate') + ' ' + ' '.join(e['k'] for e in s['events'])
    if any(w in names for w in ('fire', 'burn', 'embers', 'flame')): return 'fire'
    if any(w in names for w in ('crowd', 'market', 'square', 'rally', 'parade', 'stadium')): return 'crowd'
    if any(w in names for w in ('street', 'city', 'road', 'traffic', 'sidewalk')): return 'street'
    if any(w in names for w in ('factory', 'machine', 'engine', 'ship', 'train', 'mill')): return 'engine'
    if 'rain' in names: return 'wind'
    if any(w in names for w in ('workshop', 'bench', 'office', 'kitchen', 'basement', 'kiln', 'room', 'table', 'shop', 'study')): return 'clock'
    if any(w in names for w in ('village', 'farm', 'park', 'field', 'garden', 'meadow')): return 'birds'
    return 'wind'

runs = []
for i, s in enumerate(E):
    if re.fullmatch(r'ch\d', s['id']) or s['id'] == 'title': continue
    p = place(s); t1 = E[i + 1]['start'] if i + 1 < len(E) else END
    if runs and runs[-1][0] == p and abs(runs[-1][2] - s['start']) < 0.5: runs[-1][2] = t1
    else: runs.append([p, s['start'], t1])
LV = {'fire': -36, 'clock': -40, 'birds': -42, 'wind': -43, 'crowd': -41, 'street': -41, 'engine': -41}
for j, (p, a, b) in enumerate(runs):
    if p == 'fire': bed('firebed', a, b + 0.6, LV[p], fin=0.4, fout=1.2, src=(j * 7) % 30); bed('crackle', a, b + 0.6, -36, fin=0.4, fout=1.2, src=(j * 5) % 20)
    else: bed(p, a, b + 0.6, LV[p], fin=0.8, fout=1.2, src=(j * 11) % 40)

render(fx_bus=-4.5, amb_bus=-3)     # start here for a short film (about 25 shots), then set it by the measured 11 to 15 dB over effects
