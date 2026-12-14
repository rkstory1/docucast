# Sound: the half of the style people do not notice

The references sound full because nearly every visual beat has a sound, not because the sound is loud. The
first look test put the music 11 dB and the effects 7 dB under the voice, and it was heard at once as too high. Measured again on Dec 7, 2026, the fair way: the first two minutes of five reference videos
and our own mix were each split into voice and everything else with demucs (htdemucs, two stems), and the two
stems compared in the moments someone speaks (`scripts/audiomeasure.py`). The references keep everything else
11 to 18 dB under the voice (median 16.5); our first mix was at 10.2. The loudest 5 percent of their effect
moments still sit about 5 to 7 dB under the voice. Targets:

| What | Target |
|---|---|
| Voice over music while speaking (mix.py report) | 15 to 18 dB |
| Voice over effects and ambience (mix.py report) | 11 to 15 dB, also in fire and crowd scenes (022: 12.7) |
| Voice over everything else, demucs check (audiomeasure.py `gap`) | 15 to 18 dB (022: 17.8) |
| Voice over the loudest effect moments (audiomeasure.py `hit gap`) | 3 to 7 dB |
| Music where nobody speaks (title sting, chapter cards) | about 5 dB under the voice level |
| Low hits | about 12 a minute |
| Whooshes and risers | one per picture change: 15 to 20 a minute at a new picture every 2.8 s (the old 7 to 10 was for slower films) |
| Longest stretch with no effect at all | under 6 s |
| Master | -14 LUFS, peak about -1.5 dBFS |

`mix.py` prints most of these after each run. For the demucs check:
```bash
~/.claude/skills/docucast/scripts/setup.sh install-demucs        # once per Mac
~/.docucast/demucs/bin/python -m demucs --two-stems vocals -n htdemucs -o out/sep out/mix.wav
./py audiomeasure.py out/sep/htdemucs                                 # add reference clips to out/sep the same way to compare
```
Tune by the numbers, then say honestly to the user that the mix was balanced by measurement and they should check
it on headphones. If in doubt, quieter: a bed that is too low is not noticed, one that is too high is.

## The engine (sound.py) and the cue sheet (mix.py)

`mix.py` does `from sound import *`, lists the cues and ends with `render(fx_bus=-4.5, amb_bus=-3)` for a short film (set it by the measured 11 to 15 dB over effects). Everything is placed
on the same word times and shot starts the picture uses, so sound and picture cannot drift apart.

Since 023 most effects come from the edit itself: `node remotion/dump-shots.mjs` writes `remotion/src/events.json`,
and the "every shot, from the edit" loop in mix.py turns each event into its sound (transition: a whoosh by type;
cut-out arriving late in a shot: a soft whoosh; highlighted word: a low hit, bigger for big type; tag or caption:
paper and three key ticks; photo: paper and a thud; counter and year: ticks and a rewind; ring and arrow: pencil),
skipping any hit within 1.6 s of another. Ambience beds come from the plate names (fire, workshop, village ...)
merged into runs. Only the music, the title sting, the chapter cards and the story's own big moments are placed by
hand. A whole sheet: references/example-film/mix.py. Rerun dump-shots.mjs then mix.py after
any change to the edit.

```python
S = shots()                  # {id: seconds} from remotion/src/shots.json (or read from Video.tsx in a 022-style edit)
c = cue                      # c(part, 'word', k) -> seconds, the same cue() the picture uses
fx('hit3', c(2, 'dead'), -12)                       # peak of the file lands on the word, peak level -12 dBFS
fx('paper1', t, -9, anchor='onset')                 # first sound lands on t (paper, clicks, ticks)
many('typekey', t0, 0.085, 12, -21, kind='tick')    # a run of ticks (a counter, a year rolling)
bed('crackle', t0, t1, -38, fin=1.5, fout=2.0)      # ambience under a scene, RMS level
music('onestep', src_start, t0, t1, -26, fin=.4, fout=.14, duck=3, keys=[(t, gain_db), ...])
render(fx_bus=-4.5, amb_bus=-3)   # one trim for all effects, one for all ambience beds
```
- Every effect file is normalised to a 0 dB peak when loaded, so `level` is its real peak. Typical: whoosh
  -12, low hit -9 to -12, the title hit -5, paper -9, ticks -21, shimmer -14.
- `anchor='peak'` (default) puts the loudest moment of the file on the cue. That is what makes a riser end
  exactly on a title and a whoosh peak exactly on a cut. `sfxinfo.py` measures peak and onset for every file
  into `sfx/anchors.json`; run it after adding an effect.
- `keys` on a music piece are gain changes over time: lift the bed where the voice rests, drop it for a
  quiet line.
- The voice bus is levelled by its loudness inside the speech windows AFTER the compressor. (First version
  levelled before it and the voice ended 5.7 dB too quiet: every balance number was wrong.)
- The report is K-weighted (LUFS). Plain RMS over-reads bass-heavy music by several dB.

## The effects library: made by sfx.py, nothing downloaded

`sfx.py` writes every effect and bed from noise and sine waves (numpy), so the repo carries no audio files and the user owns
every sound. `setup.sh new` runs it into the video's `sfx/`. Several families come in takes (`whoosh1 ... whoosh6`,
`whoosh_v1 ... v6`, `hit1 ... hit4`, `hit_v1 ... v6`, `paper1 ... paper4`, `typekey_v1 ... v4`, `woodblock`, `gunshot`):
sound.py picks a different take for every cue, never the same one twice in a row, and moves its pitch by up to 6 percent
and its level by about 2 dB, so a film of 200 cues never plays one sound twice the same way (`VARY = False` turns it off).

Moves: `whoosh1`..`whoosh6` (each glides a band of noise up or down and pans across; some airy, some big and low).
Weight: `hit1`..`hit4` (a falling sine, a thump and a click in a room; `hit4` is the big one), `subdrop`, `braam` (a low brass chord).
Build: `riser1` (2.5 s to the peak), `riser2` (3.3 s), `revcym` (reverse cymbal, 3.2 s).
Editor's hand: `paper1`..`paper4`, `tape`, `pencil`, `typekey`, `shutter`, `rewind`, `woodblock`, `brick`, `shimmer`, `match`.
Fire: `fireburst`, `firegasp`, beds `firebed`, `crackle`. Story: `gunshot`, `bomb`, `bell`, `splash`, `cheer`, `gasp`.
Beds (loop, 16 to 40 s): `wind`, `birds`, `clock`, `crowd`, `street`, `engine`, `room`.

`./py sfxinfo.py` measures them: length, loudness, the loudest moment, spectral centroid (dark or bright), crest factor, and for
each family how far its takes differ in length and centroid. Use it as the "listen by measuring" check after changing a sound:
takes of one family should differ by 15 percent or more in centroid, nothing may clip (max over -0.2 dB) or sit silent.
To add a sound the story needs (a train, coins, rain), write a function in sfx.py, add it to `library()`, rerun it.
A real recording the user owns or a CC0 file (note its licence in upload.md) can simply be dropped into `sfx/` under any name.

Pairs that work: a cut = whoosh + low hit 40 ms later. A photo dropping on a desk = paper (onset) + woodblock
0.2 s later. A label = paper2 + three key ticks. A big word = low hit on the word. A reveal = shimmer + soft
hit. The title = riser and reverse cymbal peaking on the title frame, then braam + biggest hit + sub drop on it.

## Music: yours first, a generated bed if you have none

The user's own tracks (or any track they are licensed to use) always beat a generated one: put the files in `music/` and name
them in mix.py. List every track in upload.md with its source and licence. Free libraries to point the user to: YouTube Audio
Library (check each track's terms), Free Music Archive and Pixabay Music (check the licence on every track), Incompetech (CC BY,
credit required). Never put a track in the repo or in a video that the user is not allowed to use.

If there is none, `music.py` makes three beds from code (`bed-calm`, `bed-tense`, `bed-drama`: pad, drone, pulse,
ostinato, a few plucks, a hall, a build). They are a bed, not a score: say so to the user. Use them cut into arcs: calm under the
start, tense when the story closes in, drama for the climax.

1. **Measure the track before placing it**: RMS over 4 s windows shows the build, the break and the climax;
   spectral-flux onsets give the tempo and the exact time of the big downbeats.
2. **Cut it to the story, on bar lines.** Play the build under the hook so its swell arrives as the narrator turns the
   corner, then jump straight to the climax for the title or the big moment. Hide the splice under a riser, a braam or a hit.
3. **Arcs of 15 to 25 s.** Music builds under a passage, hits on the turn, drops or stops for the next line.
   A new track for each mood, cross-faded over 1 to 2.5 s under an ambience bed.
4. Bed level -32 LUFS before ducking (the voice is at -17), duck 3 dB under the voice, and a key of +11 dB
   where the music plays alone.
