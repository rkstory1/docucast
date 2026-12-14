// Parallax kit core: easing, keyframes, seeded noise. Everything is frame based (30 fps), design size 1920x1080.
export const FPS = 30;
export const W = 1920, H = 1080;
export const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const s2f = (s: number) => Math.round(s * FPS);

export type Ease = (t: number) => number;
export const E = {
  lin: (t: number) => t,
  in: (t: number) => t * t * t,
  out: (t: number) => 1 - Math.pow(1 - t, 3),
  out5: (t: number) => 1 - Math.pow(1 - t, 5),
  inOut: (t: number) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2),
  // overshoot and settle: the classic cartoon "pop"
  back: (t: number) => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2); },
  backBig: (t: number) => { const c1 = 2.6, c3 = c1 + 1; return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2); },
  // anticipation: dips the other way first
  antic: (t: number) => { const c1 = 1.70158, c3 = c1 + 1; return c3 * t * t * t - c1 * t * t; },
  anticBack: (t: number) => { const c2 = 1.70158 * 1.525; return t < 0.5 ? (Math.pow(2 * t, 2) * ((c2 + 1) * 2 * t - c2)) / 2 : (Math.pow(2 * t - 2, 2) * ((c2 + 1) * (t * 2 - 2) + c2) + 2) / 2; },
  elastic: (t: number) => (t === 0 || t === 1 ? t : Math.pow(2, -10 * t) * Math.sin((t * 10 - 0.75) * ((2 * Math.PI) / 3)) + 1),
  bounce: (t: number) => { const n = 7.5625, d = 2.75; if (t < 1 / d) return n * t * t; if (t < 2 / d) return n * (t -= 1.5 / d) * t + 0.75; if (t < 2.5 / d) return n * (t -= 2.25 / d) * t + 0.9375; return n * (t -= 2.625 / d) * t + 0.984375; },
  step: (t: number) => (t < 1 ? 0 : 1),
};

// Keyframes: [[frame, value, ease?], ...]; the ease on a key shapes the move that ARRIVES at it.
export type Key = [number, number, Ease?];
export function kf(f: number, keys: Key[], def: Ease = E.inOut): number {
  if (f <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) {
    if (f <= keys[i][0]) {
      const [f0, v0] = keys[i - 1], [f1, v1, e] = keys[i];
      return lerp(v0, v1, (e || def)(clamp((f - f0) / Math.max(1e-6, f1 - f0))));
    }
  }
  return keys[keys.length - 1][1];
}
// 0 -> 1 between two frames
export const ramp = (f: number, a: number, b: number, e: Ease = E.inOut) => e(clamp((f - a) / Math.max(1e-6, b - a)));
// pop in at frame a (scale 0 -> 1 with overshoot)
export const pop = (f: number, a: number, d = 12) => (f < a ? 0 : E.back(clamp((f - a) / d)));

// Pose keyframes: numeric fields interpolate, missing fields carry over from the earlier key.
export type P = Record<string, number>;
export type PKey = [number, P, Ease?];
export function kfPose(f: number, keys: PKey[], def: Ease = E.inOut): P {
  const filled: PKey[] = []; let acc: P = {};
  for (const [t, p, e] of keys) { acc = { ...acc, ...p }; filled.push([t, acc, e]); }
  if (f <= filled[0][0]) return filled[0][1];
  for (let i = 1; i < filled.length; i++) {
    if (f <= filled[i][0]) {
      const [f0, p0] = filled[i - 1], [f1, p1, e] = filled[i];
      const t = (e || def)(clamp((f - f0) / Math.max(1e-6, f1 - f0)));
      const out: P = {};
      for (const k of Object.keys(p1)) out[k] = lerp(p0[k] ?? p1[k], p1[k], t);
      return out;
    }
  }
  return filled[filled.length - 1][1];
}

// deterministic random
export const rnd = (seed: number) => { const x = Math.sin(seed * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
// smooth 1D noise, -1..1
export const noise = (t: number, seed = 0) => {
  const i = Math.floor(t), fr = t - i, u = fr * fr * (3 - 2 * fr);
  return lerp(rnd(i + seed * 57.3), rnd(i + 1 + seed * 57.3), u) * 2 - 1;
};
// soft follow-through: a value that lags and overshoots (cheap spring), driven by a function of frame
export const wiggle = (f: number, hz: number, amp: number, seed = 0) => noise((f / FPS) * hz, seed) * amp;


export const smooth = (t: number) => { const x = clamp(t); return x * x * (3 - 2 * x); };
// a value that eases from a to b between frames f0 and f1 and holds outside
export const mv = (f: number, f0: number, f1: number, a: number, b: number, e: Ease = E.inOut) => lerp(a, b, e(clamp((f - f0) / Math.max(1e-6, f1 - f0))));
// hex colour with alpha
export const rgba = (hex: string, a: number) => { const h = hex.replace('#', ''); const n = parseInt(h.length === 3 ? h.split('').map((c) => c + c).join('') : h, 16); return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${a})`; };

// ---------------------------------------------------------------------------------------------------------
// Smooth motion (Dec 7, 2026, after a first look test that did not move smoothly).
// Measured on the references: a move starts fast and lands softly over 1 to 2 seconds, then the camera keeps
// drifting; it is never still, and it never eases in and out between keys (that gives stop and go motion).

/** css cubic-bezier as an easing function */
export const bez = (x1: number, y1: number, x2: number, y2: number): Ease => (t: number) => {
  if (t <= 0) return 0; if (t >= 1) return 1;
  const cx = 3 * x1, bx = 3 * (x2 - x1) - cx, ax = 1 - cx - bx, cy = 3 * y1, by = 3 * (y2 - y1) - cy, ay = 1 - cy - by;
  let u = t;
  for (let i = 0; i < 8; i++) { const x = ((ax * u + bx) * u + cx) * u - t; const d = (3 * ax * u + 2 * bx) * u + cx; if (Math.abs(x) < 1e-6 || Math.abs(d) < 1e-6) break; u -= x / d; }
  return ((ay * u + by) * u + cy) * u;
};
/** the curves used everywhere: swift = fast start, long soft landing; pass = slow, fast, slow (transitions) */
export const CURVE = { swift: bez(0.16, 1, 0.3, 1), pass: bez(0.76, 0, 0.24, 1), enter: bez(0.2, 0.8, 0.2, 1), leave: bez(0.6, 0, 0.9, 0.3) };

/** critically damped glide, 0 -> 1: starts from rest without a jolt, is fastest after one tau, then lands softly.
 *  u = (frame - start) / tau. 90% of the way after about 3.9 tau. */
export const spring = (u: number) => (u <= 0 ? 0 : 1 - (1 + u) * Math.exp(-u));

/** one moving value: v0 at frame 0, a constant drift (units per second) that never stops, plus glides.
 *  moves: [frame, delta, tau?] ; each adds delta, arriving softly. tau in frames (default 11: fastest after
 *  0.37 s, 90% there after 1.4 s). A move with a negative frame is already under way when the shot starts. */
export type Move = [number, number, number?];
export const glide = (f: number, v0: number, rate = 0, moves: Move[] = [], tau = 11) => {
  let v = v0 + (rate * f) / FPS;
  for (const [t, d, k] of moves) v += d * spring((f - t) / (k ?? tau));
  return v;
};
/** endless smooth wander, -1..1: three sines that never line up (no stops, no corners) */
export const sway = (f: number, period = 180, seed = 0) => {
  const p = (2 * Math.PI * f) / period, s = seed * 1.7;
  return (Math.sin(p + s) + 0.6 * Math.sin(p * 0.618 + s * 2.3 + 1.3) + 0.4 * Math.sin(p * 1.414 + s * 3.1 + 4.1)) / 2;
};
