// The film as a list of shot specs, drawn by scene.tsx (one Spec per shot: a plate, cut-outs, a blurred foreground piece, air, words).
// Starter: two shots with no images and no voice, so `./at.sh test 2 1 4.5` works in a new folder. Replace them.
// The worked example is references/example-film in the skill (shots.tsx, prompts.py, script.md, facts.md, mix.py); split a long film
// into shots1.tsx, shots2.tsx ... by chapter and join them in Video.tsx.
//
// A Spec: id (mix.py and qc-events.py use it), p (the script part it belongs to), at (its first word, or seconds),
// tin (the transition in: push, zoom, bloom, melt, dip; a plain cut is rare), cam (camT tracks: [start, drift per
// second, [word, delta, tau?], ...]; glides sit 3 to 6 frames before their word), items (back to front: plate, far
// pieces, cut-outs, type, a blurred foreground piece, air). Every `in`/`at` is a spoken word (see kit.ts, scene.tsx).
// The camera never stands still and never eases from a stop to a stop: read references/kit.md "How things move".
import type { Spec } from './scene';
import { glow, fog, dust, emb, wash, kin, yr, FIRE, SALMON } from './kit';

export const SPECS: Spec[] = [
  // 01 a year in the dark (no voice yet, so frames are used instead of words: a number is a frame of the shot)
  { id: 'open', p: 0, at: 0, bg: '#0a0705',
    cam: { z: [-200, 60, [30, 120, 10]], y: [20, -4], ap: 4, focus: 0 },
    items: [glow(960, 700, FIRE, { r: 1100, o: 0.35, flicker: 0.8, z: 500 }), fog({ color: '#3a2c26', o: 0.35, y: 520, z: 400 }),
      yr(1924, 6, { from: 1960, dur: 40, x: 960, y: 520, size: 520, z: 0, color: 'rgba(255,255,255,.9)' }),
      ...emb({ n: 60 }), dust({ z: -420, n: 30, o: 0.4 })], vig: 0.9 },
  // 02 a title: a partner colour label and a big Almarai title over a glow; kin words timed by frame with @N
  { id: 'title', p: 0, at: 3.0, tin: { type: 'bloom', dur: 16, color: '#ffb060' }, bg: '#050302',
    cam: { z: [-260, 46], y: [-40, 7], ap: 5, focus: 0 },
    items: [glow(960, 560, FIRE, { r: 1200, o: 0.5, flicker: 1, z: 600 }),
      { k: 'chap', n: 'A true story', title: 'First Story', at: 8, y: 420, size: 250, accent: SALMON, z: -40 },
      kin('One@20 *rule.@28', 960, 760, 110, { hi: SALMON }),
      ...emb({ n: 80, seed: 5 }), wash(FIRE, 0.15, { flicker: 0.8, blend: 'overlay' })], vig: 0.95 },
];
