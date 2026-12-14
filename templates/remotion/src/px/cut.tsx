// Parallax kit pictures: Plate (a background, bigger than the frame so the camera can move), Cut (a transparent
// cut-out that stands in the scene, arrives and leaves on a word), Pic (any image in a box).
import React from 'react';
import { Img, staticFile, useCurrentFrame } from 'remotion';
import { clamp, CURVE, E, sway, W, H } from './core';
import { L } from './stage';

const src = (s: string) => (s.startsWith('http') || s.startsWith('data:') ? s : staticFile(s));

/** background plate. s = how much bigger than the frame it is drawn (room for the camera), fx/fy = focus point 0..1 */
export const Plate: React.FC<{ src: string; z?: number; s?: number; o?: number; blur?: number; fx?: number; fy?: number; filter?: string; x?: number; y?: number; flip?: boolean }> =
  ({ src: file, z = 600, s = 1.18, o = 1, blur = 0, fx = 0.5, fy = 0.5, filter, x = 0, y = 0, flip }) => (
    <L z={z} s={s} o={o} blur={blur} filter={filter} x={x} y={y} origin={`${fx * 100}% ${fy * 100}%`}>
      <Img src={src(file)} style={{ width: W, height: H, objectFit: 'cover', objectPosition: `${fx * 100}% ${fy * 100}%`, transform: flip ? 'scaleX(-1)' : undefined }} />
    </L>
  );

export type Enter = 'rise' | 'left' | 'right' | 'drop' | 'fall' | 'fade' | 'grow' | 'none';
type CutProps = {
  src: string;
  x: number; y: number;   // where the bottom centre of the cut-out stands (px in the 1920x1080 frame)
  h: number;              // height in px
  z?: number;
  flip?: boolean;
  in?: number; out?: number;             // frame it arrives / leaves (out optional)
  enter?: Enter; exit?: Enter;
  dur?: number;                          // frames the arrival takes
  o?: number; blur?: number;
  breathe?: number;                      // slow life: scale drift in % (default 1.2)
  move?: [number, number, number?];      // its own steady travel: px a second right, px a second down, % of size a second
  shadow?: string;                       // css drop-shadow value, e.g. '0 30px 60px rgba(0,0,0,.6)'
  rim?: string;                          // a thin light edge colour
  grade?: string;                        // css filter to seat the cut-out in the scene's light
  r?: number;                            // tilt (deg)
  seed?: number;
  anchor?: 'bottom' | 'center';
};
/** a cut-out standing in the scene. Everything that moves is a transform (never left/top: those snap to whole
 *  pixels and a slow move turns into a shiver). */
export const Cut: React.FC<CutProps> = ({ src: file, x, y, h, z = 0, flip, in: fin = -999, out: fout, enter = 'rise', exit = 'drop', dur = 16, o = 1, blur = 0, breathe = 1.2, move, shadow, rim, grade, r = 0, seed = 1, anchor = 'bottom' }) => {
  const f = useCurrentFrame();
  const a = enter === 'none' ? 1 : clamp((f - fin) / dur);
  const b = fout === undefined ? 0 : clamp((f - fout) / (dur * 0.8));
  if (a <= 0 || b >= 1) return null;
  const ea = CURVE.swift(a), eb = E.in(b);
  let dx = 0, dy = 0, sc = 1, op = 1, bl = 0;
  const enterMove = (kind: Enter, t: number) => {
    if (kind === 'rise') { dy += (1 - t) * (h * 0.55 + 120); bl += (1 - t) * 6; }
    if (kind === 'drop') { dy += (1 - t) * (h * 0.9 + 200); }
    if (kind === 'fall') { dy -= (1 - t) * (h + 700); sc *= 1 + (1 - t) * 0.35; }
    if (kind === 'left') { dx -= (1 - t) * 520; bl += (1 - t) * 8; }
    if (kind === 'right') { dx += (1 - t) * 520; bl += (1 - t) * 8; }
    if (kind === 'fade') { op *= t; }
    if (kind === 'grow') { sc *= 0.82 + 0.18 * t; op *= t; }
  };
  enterMove(enter, ea);
  if (b > 0) enterMove(exit, 1 - eb);
  op *= clamp(a * 3);
  const t = Math.max(0, f - Math.max(0, fin)) / 30;
  const life = (1 + (breathe / 100) * (0.5 + 0.5 * sway(f, 260, seed))) * (1 + ((move?.[2] ?? 0) * t) / 100);
  dx += sway(f, 330, seed + 5) * 3 + (move?.[0] ?? 0) * t;
  dy += (move?.[1] ?? 0) * t;
  const fl = [bl + blur > 0.2 ? `blur(${(bl + blur).toFixed(1)}px)` : '', grade || '', shadow ? `drop-shadow(${shadow})` : '', rim ? `drop-shadow(0 0 2px ${rim}) drop-shadow(0 0 14px ${rim})` : ''].join(' ').trim();
  return (
    <L z={z}>
      <div style={{ position: 'absolute', left: x, top: y, width: 0, height: 0, opacity: op * o, transform: `translate(${dx.toFixed(3)}px, ${dy.toFixed(3)}px)` }}>
        <Img src={src(file)} style={{
          position: 'absolute', height: h, left: 0, top: 0,
          transform: `translate(-50%, ${anchor === 'bottom' ? '-100%' : '-50%'}) scale(${((flip ? -1 : 1) * sc * life).toFixed(5)}, ${(sc * life).toFixed(5)}) rotate(${r}deg)`,
          transformOrigin: anchor === 'bottom' ? '50% 100%' : '50% 50%', filter: fl || undefined,
        }} />
      </div>
    </L>
  );
};

/** any image in a box (x, y = top left; w, h in px), with object-fit cover */
export const Pic: React.FC<{ src: string; x: number; y: number; w: number; h: number; fit?: 'cover' | 'contain'; pos?: string; style?: React.CSSProperties; filter?: string }> =
  ({ src: file, x, y, w, h, fit = 'cover', pos = '50% 50%', style, filter }) => (
    <Img src={src(file)} style={{ position: 'absolute', left: x, top: y, width: w, height: h, objectFit: fit, objectPosition: pos, filter, ...style }} />
  );
