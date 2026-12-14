// Parallax kit film: plays shots one after another. A scene change is never a plain cut: the camera of the old
// shot speeds up into the change, the pictures pass each other, and the camera of the new shot is still moving
// the same way when it arrives and lands softly (useFlow, applied by <Stage> automatically).
// A shot is a component; inside it, useShot() gives f (frames since the shot's start, negative while it is still
// arriving under a transition) and at(sec) (an absolute time in the video as a frame of this shot).
import React, { createContext, useContext } from 'react';
import { AbsoluteFill, Sequence, useCurrentFrame } from 'remotion';
import { clamp, CURVE, E, W, H } from './core';

type Dir = 'left' | 'right' | 'up' | 'down';
export type Trans =
  | { type: 'cut' }
  | { type: 'push'; dur?: number; dir?: Dir }               // both pictures travel as one strip, with motion blur. dir = the way the pictures move
  | { type: 'zoom'; dur?: number; dir?: 1 | -1 }            // fly into the old picture and land in the new one (-1: pull back out of it)
  | { type: 'bloom'; dur?: number; color?: string }         // light swallows the old picture and lets go of the new one
  | { type: 'melt'; dur?: number }                          // both pictures go soft and blend
  | { type: 'wipe'; dur?: number; dir?: 1 | -1; color?: string } // a dark out-of-focus shape passes the lens
  | { type: 'dip'; dur?: number; color?: string }           // through black (or a colour)
  | { type: 'fall'; dur?: number }                          // the old picture drops away like a print
  // older names, kept so old shot lists still run
  | { type: 'whip'; dur?: number; dir?: 1 | -1 } | { type: 'flash'; dur?: number; color?: string } | { type: 'blur'; dur?: number };

export type ShotDef = { C: React.FC; at: number; tin?: Trans; id?: string };

/** normalise old names */
const norm = (t?: Trans): Trans | undefined => {
  if (!t) return t;
  if (t.type === 'whip') return { type: 'push', dur: t.dur, dir: (t.dir ?? 1) === 1 ? 'left' : 'right' };
  if (t.type === 'flash') return { type: 'bloom', dur: t.dur, color: t.color };
  if (t.type === 'blur') return { type: 'melt', dur: t.dur };
  return t;
};
const DUR: Record<string, number> = { push: 18, zoom: 18, bloom: 14, melt: 18, wipe: 18, dip: 18, fall: 14 };
const D = (t?: Trans) => (!t || t.type === 'cut' ? 0 : (t as any).dur ?? DUR[t.type] ?? 0);
const vec = (d: Dir = 'left'): [number, number] => (d === 'left' ? [1, 0] : d === 'right' ? [-1, 0] : d === 'up' ? [0, 1] : [0, -1]);

type Ctx = { start: number; dur: number; pre: number; tin?: Trans; tout?: Trans; din: number; dout: number };
const ShotCtx = createContext<Ctx>({ start: 0, dur: 0, pre: 0, din: 0, dout: 0 });
/** f = frames since this shot's start; at(sec) = absolute video time as a frame of this shot; dur = its length in frames */
export const useShot = () => {
  const c = useContext(ShotCtx);
  const f = useCurrentFrame() - c.pre;
  return { f, at: (sec: number) => Math.round(sec * 30) - c.start, dur: c.dur, pre: c.pre };
};

/** what the scene change adds to the shot's camera at shot frame f: still travelling on arrival (it starts at
 *  full speed and lands softly), speeding up before it leaves. Camera units: x, y in px at the picture plane, z depth. */
export const useFlow = () => {
  const c = useContext(ShotCtx);
  return (f: number, amount = 1) => {
    let x = 0, y = 0, z = 0;
    const rest = Math.exp(-Math.max(0, f + c.pre) / 12);
    const tin = c.tin;
    if (!tin || tin.type === 'cut') z -= 150 * rest;
    else if (tin.type === 'push') { const [ax, ay] = vec(tin.dir); x -= ax * 330 * rest; y -= ay * 210 * rest; z -= 60 * rest; }
    else if (tin.type === 'zoom') z -= (tin.dir ?? 1) * 400 * rest;
    else z -= 170 * rest;
    const tout = c.tout;
    if (tout && tout.type !== 'cut') {
      const lead = 10, a = c.dur - c.dout / 2 - lead;
      const g = Math.pow(clamp((f - a) / (c.dout + lead)), 2.6);
      if (tout.type === 'push') { const [ax, ay] = vec(tout.dir); x += ax * 460 * g; y += ay * 280 * g; }
      else if (tout.type === 'zoom') z += (tout.dir ?? 1) * 560 * g;
      else z += 120 * g;
    }
    return { x: x * amount, y: y * amount, z: z * amount };
  };
};

const MBlur: React.FC<{ id: string; x: number; y: number }> = ({ id, x, y }) => (
  <svg width="0" height="0" style={{ position: 'absolute' }}><defs><filter id={id} x="-25%" y="-25%" width="150%" height="150%" colorInterpolationFilters="sRGB"><feGaussianBlur stdDeviation={`${x.toFixed(1)} ${y.toFixed(1)}`} /></filter></defs></svg>
);
// speed of an easing at p (per unit p)
const slope = (e: (t: number) => number, p: number) => (e(Math.min(1, p + 0.01)) - e(Math.max(0, p - 0.01))) / 0.02;

/** style of the INCOMING shot at progress p (0..1) of a transition */
const inStyle = (t: Trans, p: number, id: string): React.CSSProperties => {
  switch (t.type) {
    case 'push': { const e = CURVE.pass(p); const [ax, ay] = vec(t.dir); return { transform: `translate(${(1 - e) * W * ax}px, ${(1 - e) * H * ay}px)`, filter: p < 1 ? `url(#${id})` : undefined }; }
    case 'zoom': { const a = clamp((p - 0.36) / 0.3); const e = CURVE.swift(clamp((p - 0.36) / 0.64)); return { opacity: a * a * (3 - 2 * a), filter: e < 0.995 ? `blur(${((1 - e) * 16).toFixed(2)}px)` : undefined }; }
    case 'bloom': return { opacity: p >= 0.5 ? 1 : 0, filter: p < 1 ? `brightness(${1 + (1 - E.out(clamp((p - 0.5) / 0.5))) * 1.6})` : undefined };
    case 'melt': { const e = E.inOut(p); return { opacity: e, filter: `blur(${((1 - e) * 26).toFixed(2)}px)`, transform: `scale(${1.07 - 0.07 * e})` }; }
    case 'wipe': { const e = CURVE.pass(p); const d = t.dir ?? 1; return { clipPath: d === 1 ? `inset(0 ${(1 - e) * 100}% 0 0)` : `inset(0 0 0 ${(1 - e) * 100}%)` }; }
    case 'dip': return { opacity: p >= 0.5 ? 1 : 0 };
    default: return {};
  }
};
/** style of the OUTGOING shot at progress p */
const outStyle = (t: Trans, p: number, id: string): React.CSSProperties => {
  switch (t.type) {
    case 'push': { const e = CURVE.pass(p); const [ax, ay] = vec(t.dir); return { transform: `translate(${-e * W * ax}px, ${-e * H * ay}px)`, filter: p > 0 ? `url(#${id})` : undefined }; }
    case 'zoom': { const e = E.in(clamp(p / 0.66)); return { filter: `blur(${(e * 20).toFixed(2)}px)`, opacity: p >= 0.66 ? 0 : 1 }; }
    case 'bloom': return { opacity: p >= 0.5 ? 0 : 1, filter: `brightness(${1 + E.in(clamp(p / 0.5)) * 1.6})` };
    case 'melt': { const e = E.inOut(p); return { filter: `blur(${(e * 26).toFixed(2)}px)`, transform: `scale(${1 + 0.07 * e})` }; }
    case 'dip': return { opacity: p >= 0.5 ? 0 : 1 };
    case 'fall': { const e = E.in(p); return { transform: `translateY(${e * H * 1.15}px) rotate(${e * 7}deg) scale(${1 - e * 0.12})`, boxShadow: '0 40px 120px rgba(0,0,0,.8)' }; }
    default: return {};
  }
};
/** what is drawn on top during the transition */
const Over: React.FC<{ t: Trans; p: number; id: string }> = ({ t, p, id }) => {
  if (t.type === 'bloom') { const o = p < 0.5 ? E.in(p / 0.5) : 1 - E.out((p - 0.5) / 0.5); return <AbsoluteFill style={{ background: t.color || '#fff6e0', opacity: clamp(o), mixBlendMode: 'screen' }} />; }
  if (t.type === 'dip') { const o = 1 - Math.abs(p - 0.5) * 2; return <AbsoluteFill style={{ background: t.color || '#000', opacity: clamp(E.out(o) * 1.25) }} />; }
  if (t.type === 'wipe') { const e = CURVE.pass(p); const d = t.dir ?? 1; const bw = 620; const x = d === 1 ? e * (W + bw) - bw : W - e * (W + bw); return <div style={{ position: 'absolute', left: 0, top: -40, width: bw, height: H + 80, transform: `translateX(${x}px)`, background: `linear-gradient(90deg, transparent, ${t.color || '#050505'} 35%, ${t.color || '#050505'} 65%, transparent)`, filter: 'blur(22px)' }} />; }
  if (t.type === 'push') {
    // blur along the travel, as long as the picture moves in about half a frame
    const [ax, ay] = vec(t.dir); const dur = D(t); const v = slope(CURVE.pass, p) / dur;
    return <MBlur id={id} x={Math.abs(ax) * v * W * 0.17} y={Math.abs(ay) * v * H * 0.17} />;
  }
  return null;
};

/** the film: shots in order, each with the transition that brings it in */
export const Film: React.FC<{ shots: ShotDef[]; end: number; bg?: string; children?: React.ReactNode }> = ({ shots, end, bg = '#000', children }) => {
  const f = useCurrentFrame();
  const S = shots.map((s0, i) => {
    const s = { ...s0, tin: norm(s0.tin) };
    const start = Math.round(s.at * 30);
    const next = i < shots.length - 1 ? Math.round(shots[i + 1].at * 30) : Math.round(end * 30);
    const din = D(s.tin), dout = i < shots.length - 1 ? D(norm(shots[i + 1].tin)) : 0;
    const pre = Math.ceil(din / 2), post = Math.ceil(dout / 2);
    return { ...s, i, start, next, din, dout, pre, post, tout: i < shots.length - 1 ? norm(shots[i + 1].tin) : undefined };
  });
  return (
    <AbsoluteFill style={{ background: bg }}>
      {S.map((s) => {
        const from = s.start - s.pre, to = s.next + s.post;
        if (f < from || f >= to) return null;
        const pin = s.din ? clamp((f - (s.start - s.din / 2)) / s.din) : 1;
        const nx = S[s.i + 1];
        const pout = nx && nx.din ? clamp((f - (nx.start - nx.din / 2)) / nx.din) : 0;
        const st: React.CSSProperties = { ...(pin < 1 && s.tin ? inStyle(s.tin, pin, `tr${s.i}`) : {}), ...(pout > 0 && nx?.tin ? outStyle(nx.tin, pout, `tr${nx.i}`) : {}) };
        return (
          <Sequence key={s.i} from={from} durationInFrames={to - from} name={s.id || `shot ${s.i}`} layout="none">
            <AbsoluteFill style={{ zIndex: pout > 0 && nx?.tin?.type === 'fall' ? 50 : s.i, overflow: 'hidden', ...st }}>
              <ShotCtx.Provider value={{ start: s.start, dur: s.next - s.start, pre: s.pre, tin: s.tin, tout: s.tout, din: s.din, dout: s.dout }}><s.C /></ShotCtx.Provider>
            </AbsoluteFill>
          </Sequence>
        );
      })}
      {S.map((s) => { if (!s.din || !s.tin) return null; const a = s.start - s.din / 2; if (f < a || f > a + s.din) return null; return <AbsoluteFill key={`o${s.i}`} style={{ zIndex: 200, pointerEvents: 'none' }}><Over t={s.tin} p={clamp((f - a) / s.din)} id={`tr${s.i}`} /></AbsoluteFill>; })}
      <AbsoluteFill style={{ zIndex: 300, pointerEvents: 'none' }}>{children}</AbsoluteFill>
    </AbsoluteFill>
  );
};
