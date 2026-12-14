// Parallax kit stage: a real perspective camera over flat layers.
// Every layer sits at a depth z (0 = the picture plane, positive = farther away, negative = closer to the lens).
// Layers are authored as they look when the camera is at rest; when the camera moves, near layers move and grow
// more than far ones, and layers away from the focus distance blur. That is the whole "not a flat image" effect.
//
// Smooth motion rules built in here (Dec 7, 2026):
// - the camera is written with camT: a start value, a drift that never stops, and glides that start fast and
//   land softly. Never ease in and out between keys (stop and go motion).
// - the scene change adds its own travel to the camera (useFlow), so a shot arrives moving and leaves moving.
// - fast moves get real motion blur: the stage draws the scene several times inside one frame's shutter.
import React, { createContext, useContext } from 'react';
import { AbsoluteFill, Freeze, useCurrentFrame } from 'remotion';
import { clamp, glide, kf, Key, Move, sway, W, H } from './core';
import { useFlow, useShot } from './film';

export type Cam = { x: number; y: number; z: number; zoom: number; roll: number; focus: number; ap: number };
export const CAM0: Cam = { x: 0, y: 0, z: 0, zoom: 1, roll: 0, focus: 0, ap: 0 };
export const FOCAL = 1400; // lens length in px: smaller = stronger perspective

/** where a layer at depth z lands for a camera: scale, shift, blur and a fade as the lens passes through it */
export const project = (c: Cam, z: number) => {
  const d = Math.max(40, FOCAL + z - c.z);
  const k = ((FOCAL + z) / d) * c.zoom;
  const m = (FOCAL / d) * c.zoom;
  const blur = c.ap > 0 ? Math.min(22, (c.ap * Math.abs(z - c.focus)) / 1000) : 0;
  const pass = clamp((FOCAL + z - c.z - 60) / 220);
  return { k, tx: -c.x * m, ty: -c.y * m, blur, pass };
};

/** THE way to write a camera. Per property: [start, drift per second, ...glides], a glide = [frame, delta, tau?].
 *  camT(f, { z: [-120, 40, [c('fire'), 220]], x: [-40, 18], y: [10, -4] }, { ap: 5, focus: 0 })
 *  z 40 a second is about 3% of zoom a second at the picture plane; x 20 to 40 a second is a slow travelling pan. */
export type Track = [number, number, ...Move[]];
export const camT = (f: number, tracks: Partial<Record<keyof Cam, Track>>, base: Partial<Cam> = {}): Cam => {
  const c: Cam = { ...CAM0, ...base };
  (Object.keys(tracks) as (keyof Cam)[]).forEach((p) => { const [v0, rate, ...moves] = tracks[p]!; c[p] = glide(f, v0, rate, moves as Move[]); });
  return c;
};
type CamKeys = Partial<Record<keyof Cam, Key[]>>;
/** older keyframe camera (eases in and out between keys, so it stops at every key). Prefer camT. */
export const camKF = (f: number, keys: CamKeys, base: Partial<Cam> = {}): Cam => {
  const c: Cam = { ...CAM0, ...base };
  (Object.keys(keys) as (keyof Cam)[]).forEach((p) => { c[p] = kf(f, keys[p]!); });
  return c;
};
/** hand-held life: an endless smooth wander added to any camera (amp in px at the picture plane) */
export const drift = (c: Cam, f: number, amp = 6, seed = 1): Cam => ({
  ...c,
  x: c.x + sway(f, 230, seed) * amp,
  y: c.y + sway(f, 290, seed + 9) * amp * 0.6,
  roll: c.roll + sway(f, 370, seed + 17) * amp * 0.012,
});

const CamCtx = createContext<Cam>(CAM0);
export const useCam = () => useContext(CamCtx);

// how far the picture moves between two cameras, in px, at the frame corner, for a near, middle and far layer
const travel = (a: Cam, b: Cam) => {
  let m = 0;
  for (const z of [-500, 0, 800]) {
    const p = project(a, z), q = project(b, z);
    m = Math.max(m, Math.hypot(p.tx - q.tx + (p.k - q.k) * 960, p.ty - q.ty + (p.k - q.k) * 540) + Math.abs(a.roll - b.roll) * 19);
  }
  return m;
};
const SHUTTER = 0.55;   // part of a frame the shutter is open (0.5 = 180 degrees)
const MAXS = 7;         // most copies drawn for one frame

/** the scene: a background colour, a camera, layers inside.
 *  cam: a camera, or better a function of the shot frame (f) => Cam, which lets the stage blur fast moves.
 *  flow: how much of the scene change's travel to add (1 = all, 0 = none). mb: false turns motion blur off. */
export const Stage: React.FC<{ cam?: Cam | ((f: number) => Cam); bg?: string; children: React.ReactNode; style?: React.CSSProperties; flow?: number; mb?: boolean }> = ({ cam = CAM0, bg = '#000', children, style, flow = 1, mb = true }) => {
  const { f } = useShot();
  const raw = useCurrentFrame();
  const fl = useFlow();
  const at = (ff: number): Cam => {
    const c = typeof cam === 'function' ? cam(ff) : cam;
    if (!flow) return c;
    const d = fl(ff, flow);
    return { ...c, x: c.x + d.x, y: c.y + d.y, z: c.z + d.z };
  };
  const c0 = at(f);
  const speed = mb && typeof cam === 'function' ? travel(at(f + 0.25), at(f - 0.25)) * 2 : 0; // px per frame
  const n = clamp(Math.ceil((speed * SHUTTER) / 3.2), 1, MAXS);
  if (n <= 1) return (
    <AbsoluteFill style={{ background: bg, overflow: 'hidden', ...style }}>
      <CamCtx.Provider value={c0}>{children}</CamCtx.Provider>
    </AbsoluteFill>
  );
  return (
    <AbsoluteFill style={{ background: bg, overflow: 'hidden', ...style }}>
      {Array.from({ length: n }, (_, i) => {
        const dt = SHUTTER * ((i + 0.5) / n - 0.5);
        return (
          <AbsoluteFill key={i} style={{ opacity: 1 / (i + 1), background: i === 0 ? bg : undefined }}>
            <Freeze frame={raw + dt}><CamCtx.Provider value={at(f + dt)}>{children}</CamCtx.Provider></Freeze>
          </AbsoluteFill>
        );
      })}
    </AbsoluteFill>
  );
};

type LProps = {
  z?: number;            // depth
  x?: number; y?: number; // shift in px at rest
  s?: number;            // extra scale
  r?: number;            // extra rotation (deg)
  o?: number;            // opacity
  blur?: number;         // extra blur (px), added to the depth of field blur
  fixed?: boolean;       // ignore the camera (type that must stay put, vignette, grain)
  blend?: React.CSSProperties['mixBlendMode'];
  filter?: string;       // extra css filter (grade)
  origin?: string;       // transform origin, default the frame centre
  children?: React.ReactNode;
  style?: React.CSSProperties;
};
/** one layer. Children are placed in a 1920x1080 box. */
export const L: React.FC<LProps> = ({ z = 0, x = 0, y = 0, s = 1, r = 0, o = 1, blur = 0, fixed, blend, filter, origin, children, style }) => {
  const cam = useCam();
  const p = fixed ? { k: 1, tx: 0, ty: 0, blur: 0, pass: 1 } : project(cam, z);
  const roll = fixed ? 0 : cam.roll;
  const b = p.blur + blur;
  const op = o * p.pass;
  if (op <= 0.001) return null;
  const fl = [b > 0.15 ? `blur(${b.toFixed(2)}px)` : '', filter || ''].join(' ').trim();
  return (
    <div style={{
      position: 'absolute', left: 0, top: 0, width: W, height: H, transformOrigin: origin || '50% 50%',
      transform: `rotate(${roll.toFixed(4)}deg) translate(${(p.tx + x * p.k).toFixed(3)}px, ${(p.ty + y * p.k).toFixed(3)}px) scale(${(p.k * s).toFixed(5)}) rotate(${r}deg)`,
      opacity: op, filter: fl || undefined, mixBlendMode: blend, willChange: 'transform', ...style,
    }}>{children}</div>
  );
};
