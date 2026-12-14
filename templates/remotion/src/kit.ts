// kit.ts: short builders for shot specs (scene.tsx draws them), from 023. Positions are the 1920x1080 frame at rest.
// A Ref (where an `in`/`at` points) is a spoken word: 'word', 'word#1' (the second one from the shot start),
// '16:word' (in part 16), 'word-5' / 'word+6' (frames), or a number (a frame of the shot). See scene.tsx.
// Light colours in the pictures are constants here (change them per story); type colours come from FAM only.
import { FAM } from './px/type';
import type { Item, Spec } from './scene';
import { pe } from './px/time';

/** an image by its short name: '07-plate-workshop' -> art/px-07-plate-workshop.png ('art/...' is used as it is) */
export const A = (n: string) => (n.startsWith('art/') ? n : `art/px-${n}.png`);
export const SKY = FAM.sky.partner, SALMON = FAM.salmon.partner, BUTTER = FAM.butter.partner, PEACH = FAM.peach.partner,
  GREEN = FAM.green.partner, LAV = FAM.lavender.partner, PINK = FAM.pink.partner;
export const FIRE = '#ff7a1a', EMBER = '#ffb347', LAMP = '#ffcf8a', COLD = '#3a5578';   // 023's light: fire, embers, oil lamp, cold night

type O = Record<string, any>;
/** THE MAIN BUILDER since Dec 12: a full scene (px-NN-scene-x.png) in two layers made by layers.py, the picture and its
 *  people a little closer to the lens. fx, fy = the point kept in view (0 to 1; fy under 0.15 keeps a tall head in),
 *  s = size (1.1; 1.15 when the camera pans), d = how far the people stand in front. Use with CAM and LOOK:
 *  { id, p, at, cam: { z: [55, 40, ['word-4', 80]], x: [-20, 10], ...CAM }, items: [...full('01-scene-boy', { fy: 0.3 })], ...LOOK }
 *  Camera z starts at 55 or more and only rises, x stays within about 100, or the picture's edge shows (edge.py). */
export const full = (n: string, o: O = {}): Item[] => {
  const { d = 170, s = 1.1, ...r } = o;
  return [{ k: 'plate', src: `art/${n}.jpg`, z: 0, s, ...r }, { k: 'plate', src: `art/${n}-fg.png`, z: -d, s, ...r }];
};
/** no lens blur; a hint of vignette and grain. The picture is never blurred or darkened. */
export const CAM = { ap: 0, amp: 4 };
export const LOOK = { vig: 0.22, grain: 0.07, flow: 0.2 };
export const pl = (n: string, o: O = {}): Item => ({ k: 'plate', src: A(n), ...o });
/** a cut-out: x, y = bottom centre, h = height; inRef = the word it arrives on (omit = there from the start) */
export const cut = (n: string, x: number, y: number, h: number, inRef?: string | number, o: O = {}): Item =>
  ({ k: 'cut', src: A(n), x, y, h, ...(inRef === undefined ? { enter: 'none' } : { in: inRef }), ...o });
/** a blurred foreground piece close to the lens */
export const fg = (n: string, x: number, y: number, h: number, o: O = {}): Item =>
  ({ k: 'cut', src: A(n), x, y, h, z: -620, enter: 'none', blur: 11, breathe: 0, shadow: undefined, ...o });
export const kin = (text: string, x: number, y: number, size = 130, o: O = {}): Item => ({ k: 'kin', text, x, y, size, ...o });
export const tag = (text: string, x: number, y: number, at: string | number, o: O = {}): Item => ({ k: 'tag', text, x, y, at, size: 46, ...o });
export const cap = (text: string, at: string | number, o: O = {}): Item => ({ k: 'cap', text, at, x: 130, y: 920, size: 54, ...o });
export const yr = (value: number, at: string | number, o: O = {}): Item =>
  ({ k: 'year', value, at, x: 1450, y: 250, size: 360, color: 'rgba(255,255,255,.42)', z: 520, fixed: true, ...o });
export const cnt = (to: number, at: string | number, x: number, y: number, size = 220, o: O = {}): Item => ({ k: 'count', to, at, x, y, size, z: -60, fixed: true, ...o });
export const ph = (src: string, at: string | number, cx: number, cy: number, w: number, h: number, o: O = {}): Item =>
  ({ k: 'photo', src: A(src), at, cx, cy, w, h, z: -90, zoom: 1.2, move: [0, 0, 0.6], ...o });
export const dust = (o: O = {}): Item => ({ k: 'dust', z: -250, n: 40, o: 0.45, ...o });
export const emb = (o: O = {}): Item[] => [{ k: 'embers', z: -300, n: 70, ...o }, { k: 'embers', z: -760, n: 22, size: 10, seed: 9, ...o }];
export const glow = (x: number, y: number, color: string, o: O = {}): Item => ({ k: 'glow', x, y, r: 900, color, o: 0.3, z: 600, ...o });
export const rays = (o: O = {}): Item => ({ k: 'rays', x: -120, y: 120, angle: 22, spread: 32, n: 6, color: '#ffe6b5', o: 0.2, z: 450, ...o });
export const fog = (o: O = {}): Item => ({ k: 'fog', z: 420, color: '#9aa8b8', o: 0.16, y: 700, ...o });
export const wash = (color: string, o = 0.2, x: O = {}): Item => ({ k: 'wash', color, o, ...x });
export const fire = (o: O = {}): Item[] => [glow(960, 1100, FIRE, { r: 1300, o: 0.5, flicker: 0.9, fixed: true, z: undefined, ...o }), wash(FIRE, 0.2, { flicker: 0.8, blend: 'overlay', ...o }), ...emb(o)];

/** a chapter card: a bright full scene of the new place with two solid labels, 2 s of music after part n (give that part
 *  BREATH 2.0 in timeline.py). The labels are readable because of their colour block, not because the picture is dark. */
export const chapter = (id: string, afterPart: number, n: string, title: string, scene: string, accent: string, extra: Item[] = [], o: O = {}): Spec => ({
  id, p: afterPart, at: pe(afterPart) + 0.1, tin: { type: 'zoom', dur: 14 },
  cam: { z: [55, 46], x: [-30, 18], ...CAM },
  items: [...full(scene), ...extra, tag(n, 960, 720, 4, { size: 64, bg: '#ffffff' }), tag(title, 960, 905, 8, { size: Math.min(170, Math.round(2600 / title.length)), bg: accent })],
  ...LOOK, ...o,
});
