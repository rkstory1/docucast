# The px kit (remotion/src/px)

A small film camera for flat pictures, written for Remotion 4. Design size 1920x1080, 30 fps, rendered at
scale 2 for 4K. Every shot is a React component. Nothing in the kit knows about a story: the shots do.

## The idea

Layers sit at a depth `z` in pixels. `z = 0` is the picture plane, positive is farther away, negative is closer
to the lens. You place every layer as it looks when the camera is at rest. When the camera moves, near layers
shift and grow more than far ones, and layers away from the focus distance go soft. That is what stops a still
image from looking flat.

Typical depths: plate 600 to 900, far pieces 300 to 500, subject 0, type in the scene -40 to -160, foreground
shapes -500 to -700 (always blurred), dust and embers anywhere from -150 to -700.

## How things move (read this before writing a shot)

The first look test moved with ease in and out keyframes: every move started from zero and stopped at zero, so
the picture kept stalling and looked "not smooth". The reference channels never do that. Measured on
four of their videos (scripts/motion.py): the camera is never still, the usual zoom speed is 4 to 8 percent a
second, the usual pan is 20 to 50 px a second, and each beat starts fast and settles into a slow drift.
The kit is built for that:

1. **A camera track is a start value, a steady drift, and glides.** `camT(f, { z: [start, driftPerSecond,
   [frame, delta, tau?], ...] })`. The drift never stops. A glide adds `delta` starting at `frame`: it leaves
   at once, moves fastest after `tau` frames and lands softly with no stop and no overshoot (a critically damped
   spring). Glides add up, so a second one can start while the first is still settling.
2. **No ease in and out keys on the camera.** `camKF` is still there for a rare locked move, but a shot made of
   it will stall. Use `camT`.
3. **Put a glide on the words that matter**, 3 to 6 frames before the word: a push in on a name, a pull back
   when a second thing arrives, a slide to the thing just named. `tau` 9 to 12 for a normal beat, 5 to 6 for a
   punch.
4. **Sizes that match the references**: drift on z 25 to 60 a second (with the plate at z 800 that is about 2
   to 4 percent a second), drift on x 6 to 30. Glides of 80 to 300 on z and 100 to 350 on x.
5. **The scene change carries the camera.** `Stage` adds the transition's travel by itself (`useFlow`): the new
   shot arrives already moving and slows down over half a second, the old shot speeds up into the change.
   For a shot that pulls back, pass `flow={-1}` so the arrival runs the same way as the shot.
6. **Fast moves are blurred.** Pass the camera as a function, `cam={(ff) => ...}`, and `Stage` draws several
   moments of the same frame on top of each other when the camera is fast (a real shutter, about half a
   frame). Slow frames cost nothing extra.
7. **Everything else moves with transforms only**, never `left` or `top` (those snap to whole pixels and
   shimmer at slow speeds). `Cut` and `Photo` take `move={[pxPerSecRight, pxPerSecDown, percentPerSec]}`, so a
   cut-out keeps sliding and growing a little for as long as it is on screen. `sway(f, period, seed)` is the
   slow life signal (a sum of sines, no jitter); `noise` is only for flicker.
8. **Curves for things that arrive**: `CURVE.swift` (fast out, long soft landing: entrances), `CURVE.pass`
   (slow, fast, slow: a push from one scene to the next), `CURVE.enter`, `CURVE.leave`. `bez(x1,y1,x2,y2)`
   makes any other.

Check it with numbers, not by eye: `./py motion.py out/docucast-NNN-1080p.mp4` prints the zoom, pan
and parallax speeds and how often the camera is still. Targets are in SKILL.md.

## core.ts

`clamp, lerp, s2f`, `bez`, `CURVE`, `spring`, `glide(f, start, rate, moves, tau)`, `sway`, the older easings
`E.lin in out out5 inOut back ...` and `kf(f, [[frame, value, ease?], ...])` for small things like opacity,
`rnd`, `noise`, `rgba`.

## time.ts: every action sits on a spoken word

`cue(part, 'word', k?)` gives the absolute time in seconds of a word of the voice (lower case, as written in the
script, k = which occurrence). `ps(n)`, `pe(n)` are a part's start and end, `END` the end of the video. A cue
that is not in timeline.json throws, so a typo fails the render instead of drifting.

Inside a shot:
```tsx
const { f, at, dur } = useShot();          // from px/film: f = frames since the shot started
const c = (w: string, k = 0) => at(cue(3, w, k));   // a word of part 3 as a frame of this shot
```

## stage.tsx: the camera

```tsx
const cam = (ff: number) => drift(camT(ff, {
  z: [-150, 30, [c('one') - 5, 120, 10], [c('four') - 6, -190, 11]],   // push 30 a second; in on "one", back on "four"
  x: [-130, 12, [c('four') - 6, 200, 11]],                              // slow slide, then over to the sons
  y: [16, -2],
}, { ap: 5, focus: 0 }), ff, 5, seed);      // ap = aperture (0 = everything sharp), focus = the z that is sharp
<Stage cam={cam} bg="#0b0d10"> ...layers... </Stage>
```
- `L` is one layer: `z, x, y, s, r, o, blur, filter, blend, origin`, and `fixed` to ignore the camera.
- `drift(cam, f, amp, seed)` adds a slow hand-held wander on top (amp 4 to 6).
- Draw plates at `s` 1.4 to 1.6: the camera now travels far, and an edge of the plate must never show.
  Check the frames where the camera is at its extremes.
- `zoom` on the camera is a lens zoom (no parallax). Use `z` for moves.
- A layer the camera passes through fades out by itself, so the lens can fly through type.
- `Stage` props: `flow` (1, 0 to switch the transition travel off, -1 for pull-back shots), `mb` (motion blur,
  on by default).

## cut.tsx: pictures

- `Plate`: a background, drawn bigger than the frame. `fx, fy` set the point that stays centred.
- `Cut`: a transparent cut-out standing in the scene. `x, y` = where its bottom centre stands, `h` = height.
  `in`, `out` are frames, `enter` and `exit` are `rise left right drop fall fade grow none`. `move` keeps it
  travelling. `shadow`, `rim`, `grade` seat it in the light of the plate. `breathe` gives it slow life.
  `anchor="center"` for hung things.
- `Pic`: any image in a box.

## type.tsx: words on the picture

The type and colours of this style are one small design system.
- Fonts: `HEAD` Almarai 400 for every word (never bold, tracking -0.02 to -0.04em, sentence case), `NUM`
  Geist 300 for numbers and years, with the unit at 45 percent. The woff2 files are in `public/fonts`.
- Colours: text is only `WHITE` or `INK` (#0E1E1D). Emphasis is size, or a block of a family's partner colour
  behind a word with ink text on it: `FAM.sky.partner` (home), `green, peach, lavender, butter, pink, salmon`.
  No glows, no outlines, no gradients on type, sharp corners. Light in the pictures (fire, lamps) stays natural.
- `Kinetic`: words that arrive one by one on their frames. `lines={[[{t:'Three', at}, {t:'fires', at,
  hi: FAM.salmon.partner}]]}`. One to three words per beat. `color={INK}` on light pictures.
- `Year`: a huge Geist year that can roll from another year (`from`). Semi-transparent white works behind a
  subject: `color="rgba(255,255,255,.34)"`.
- `Counter` (in marks.tsx): a number that counts up, with `pre` and `post` units.
- `Caption`: a small uppercase place or date line after a partner colour square. Use 50 to 58 px; 40 is too
  small on a phone. `ChapterTitle`: a partner colour label block over a big title. `Quote`.

## marks.tsx: the editor's hand

`Photo` (a white print that drops or slides in, `label`, `move`, `zoom` = a slow push inside the print, and
children drawn on top of it), `TapeX` (salmon tape cross), `Ring` and `Arrow` (drawn on over `dur` frames, sky
by default), `Counter`, `Tag` (a white or partner colour label with ink text that wipes in; names 46 to 58 px,
notes 34 to 42).

## atmos.tsx: air

`Dust`, `Embers`, `Fog`, `Rays`, `Glow`, `Wash` (a colour flood over the whole frame), `Streak` (lens streak),
`Rain`, and `Finish` (vignette plus grain, last child of every Stage). All are drawn in code and seeded, so
they never repeat between shots and cost no image.

## scene.tsx and kit.ts: shots as data

A 13 minute film has 100 or more shots, so each shot is a **Spec**, a few lines of data, and one renderer (`scene.tsx`) draws them
all with the kit. Shots stay short to write, easy to fix, and every cue is checkable before a single frame is rendered.
The pieces of a shot are ChatGPT images: `pl()` a plate, `cut()` a transparent cut-out, `fg()` a blurred foreground piece.

```ts
{ id: 'alone with four sons', p: 1, at: 'and', tin: { type: 'melt', dur: 20 },
  cam: { z: [-300, 36, ['wife-4', 110], ['four-6', -180, 11], ['broke-4', 150, 7]], x: [-120, 12, ['four-6', 160, 11]], focus: 0 },
  items: [pl('57-plate-kitchen-table', { filter: 'saturate(.8) brightness(.82)' }), rays({ color: '#cfdcee', o: 0.12 }),
    cut('09-cut-portrait', 900, 560, 380, 'wife-2', { z: 220, enter: 'grow', anchor: 'center', grade: 'grayscale(.6) brightness(.85)' }),
    cut('ole', 520, 1200, 1080, undefined, { move: [6, 0, 0.8] }),            // there from the start
    cut('08-cut-sons', 1420, 1190, 860, 'four-3', { z: -60, move: [-8, 0, 1] }),
    kin('*Broke.', 960, 880, 150, { hi: SALMON, fixed: true }),
    dust(), wash(COLD, 0.2)], vig: 0.9 },
```
- `p` is the script part the shot belongs to; `at` is the word it starts on (the shot starts 0.2 s before it is
  spoken) or seconds. Camera tracks are the camT tracks with words in place of frames: `[start, drift a second,
  [ref, delta, tau?], ...]`.
- **A Ref** (every `in`, `at`, `out`, glide) is a spoken word of the shot's part: `'four'` the first "four" at or
  after the shot start, `'four#1'` the second one from there, `'16:four'` in part 16, `'four-6'` 6 frames before
  it, or a number = a frame of the shot. A word that is not found stops the render with its name: fix it, never
  guess it.
- **kin text**: lines split by `|`, `*word` gets the partner colour block, `word@ref` sets that word's own cue.
  A word without `@` arrives when it is spoken after the word before it; if it is never spoken there it arrives
  with the word before. **Gotcha:** a ref inside a kin line counts from the PREVIOUS word of the line, not
  from the shot start: in "Back@back to@to the@the brick@brick" the second "the" of the part is already `'the'`,
  so `'the@the#2'` skipped past it and "brick" never showed. Write the plain word and check with qc-events.py.
- `kit.ts` holds the short builders: `pl` (plate), `cut` (x, y = bottom centre, h = height, the word it arrives
  on), `fg` (blurred foreground piece), `kin`, `tag`, `cap`, `yr`, `cnt`, `ph` (photo print), `dust`, `emb`,
  `glow`, `rays`, `fog`, `wash`, `fire`, and `chapter()` (a 2.6 s card with music only after a part; a dark plate under a dip, then a title). Light
  colours of the story are constants at its top. For something the builders cannot do, an item
  `{ k: 'node', node: (f, R) => <jsx/> }` draws any kit component with the frame and the ref resolver.
- `node dump-shots.mjs` writes `src/shots.json` and `src/events.json` (every arrival, word and mark with its
  absolute time). mix.py places most effects from it, and `./py qc-events.py` checks it. Run both after every
  change to a shot or to timeline.json.
- Split a long film by chapter: `shots1.tsx` (hook, ch1, ch2), `shots2.tsx`, ... joined in `Video.tsx`.
  The worked example is `references/example-film` (shots.tsx).

## film.tsx: shots and transitions

The spec system builds `SHOTS` for you (Video.tsx). Written by hand, as in 022:

```tsx
export const SHOTS: ShotDef[] = [
  { C: S1, at: 0, id: 'bricks' },
  { C: S2, at: 9.0, tin: { type: 'zoom', dur: 18 }, id: 'three fires' },
  { C: S3, at: 30.35, tin: { type: 'push', dur: 20, dir: 'up' }, id: 'before the empire' },
];
export const Video = () => <Film shots={SHOTS} end={END} />;
```
`at` is seconds, placed a few frames before the first word of the shot. The transition is centred on `at`
(half before, half after), both shots run under it, and `f` is negative while a shot is still arriving.
The `id` is read by mix.py, so the sound of a change sits on the change.

In the reference videos a scene change "doesn't seem cut, it seems like blending". So a plain `cut` is rare
(a hard beat only). The transitions, all with movement carried through:
- `push` (`dir` left, right, up, down): both scenes slide as one strip, slow, fast, slow, with motion blur in
  the direction of travel. The workhorse.
- `zoom` (`dir` 1 in, -1 out): the old scene rushes at the lens and blurs, the new one settles out of it.
- `bloom` (`color`): the picture burns up to a light colour (fire, a lamp, a white sky) and the next one comes
  out of it. Use the colour of the light in the scene.
- `melt`: a soft blur dissolve, for a quiet change inside one place.
- `wipe`, `dip`, `fall`: a bar, a dip to black, a drop. Rare.
Mix them: never the same one twice in a row, and pick the direction the story moves (down into a village, in
toward a detail, sideways along a bench or a timeline).

## Checking

```bash
node dump-shots.mjs && ../py ../qc-events.py   # cues before stills: bare openings, words early, late or out of order
./at.sh name 4 2.5 5.6 8.0 31.5        # stills at these seconds, tiled 4 wide into out/sheets/name.jpg
./sheet.sh 0 30 1 first30              # one still a second from 0 to 30 s
node render.mjs 0.5 0 104 half         # a quick half-size preview to judge the motion
node render.mjs 1 0 30 part            # a muted 1080p piece, 0 to 30 s
```
Look at the frames just before and after every transition, and at the frames where the camera is farthest
from rest (plate edges, type running off the picture, a word hidden behind a cut-out).

For a whole film, sheets of one still every 2 s, about 100 s per sheet (`./sheet.sh 0 120 2 fullA 6`, then
fullB ...), and read every frame. The stills go into `out/sheets/_name/` named by their time, so to find the time
of a frame in a sheet, list that folder in name order. What such sheets catch that nothing else did: a plate
shown alone for 2 to 3 s before the first arrival, a word cued on the same word in the sentence before, a page
capture cut off at its heading once the camera zoomed in, a caption under a busy page, British spelling on screen.
A dark frame right before a chapter card is the intended `dip`, not a fault.

## Camera and framing rules learned on the plate and cut-out look
- Aperture `ap: 2` (a higher value blurs the plate too much); `focus: 0`; `amp: 5` hand-held wander.
- Camera z starts between -240 and -330 and drifts up; x starts at +-120 to 190 and drifts the other way; y 20 to 28 down to -5.
- A plate at `z: 850` to `900` and `s` (scale) left at its default is drawn bigger than the frame; check the frames where the camera
  is farthest from rest for plate edges (`edge.py`, `strip.py`).
- Cut-outs: standing people 900 to 1000 px tall with their feet at y 1230 to 1260 (below the frame bottom is fine), objects 430 to 760 px
  at their own y. Foreground pieces 1200 to 1500 px, x under 0 or over 1920, blur 9 to 11.
- Light the cut-out like the plate: `shadow`, `rim` in the plate's light colour, and one `glow` and one `wash` for the scene's light.
- kin text: size 90 to 130, `align: 'left'` for stacked lines, each line's right end inside 1920 - 120 px; one line in `fixed` at the
  bottom for the final line. Captions (`cap`) at x 130, y 110 (top left) when people stand low.
