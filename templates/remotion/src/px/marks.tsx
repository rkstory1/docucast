// Parallax kit marks: the editor's hand on the picture. A photo print with a white border, tape crosses,
// hand-drawn circles and arrows, counters. Put them inside an <L> so they sit at a depth like everything else.
import React from 'react';
import { Img, staticFile, useCurrentFrame } from 'remotion';
import { clamp, CURVE, E, rnd } from './core';
import { HEAD, NUM, INK, WHITE, FAM } from './type';

/** a photo print: white border, soft shadow, a tilt, sliding or dropping in. cx, cy = centre. Its own slow
 *  travel (move: px a second right and down, % of size a second) keeps it alive on the table. */
export const Photo: React.FC<{ src?: string; cx: number; cy: number; w: number; h: number; r?: number; at?: number; from?: 'left' | 'right' | 'top' | 'bottom' | 'drop'; dur?: number; border?: number; paper?: string; label?: string; children?: React.ReactNode; filter?: string; out?: number; pos?: string; seed?: number; move?: [number, number, number?]; zoom?: number }> =
  ({ src, cx, cy, w, h, r = 0, at = -999, from = 'drop', dur = 16, border = 18, paper = WHITE, label, children, filter, out, pos = '50% 50%', seed = 1, move, zoom = 0.9 }) => {
    const f = useCurrentFrame();
    const a = clamp((f - at) / dur);
    const b = out === undefined ? 0 : clamp((f - out) / 11);
    if (a <= 0 || b >= 1) return null;
    const e = CURVE.swift(a);
    let dx = 0, dy = 0, sc = 1, rr = r;
    if (from === 'left') dx = -(1 - e) * 1400; if (from === 'right') dx = (1 - e) * 1400;
    if (from === 'top') dy = -(1 - e) * 1000; if (from === 'bottom') dy = (1 - e) * 1000;
    if (from === 'drop') { sc = 1 + (1 - e) * 0.55; rr = r + (1 - e) * (rnd(seed) > 0.5 ? 9 : -9); }
    dy += E.in(b) * 1200; rr += b * 12;
    const t = Math.max(0, f - Math.max(0, at)) / 30;
    dx += (move?.[0] ?? 0) * t; dy += (move?.[1] ?? 0) * t; sc *= 1 + ((move?.[2] ?? 0) * t) / 100;
    const lift = from === 'drop' ? (1 - e) : 0;
    return (
      <div style={{ position: 'absolute', left: cx - w / 2, top: cy - h / 2, width: w, height: h + (label ? border * 2.6 : 0), transform: `translate(${dx.toFixed(3)}px, ${dy.toFixed(3)}px) rotate(${rr.toFixed(3)}deg) scale(${sc.toFixed(5)})`, opacity: clamp(a * 4), background: paper, boxShadow: `0 ${18 + lift * 60}px ${40 + lift * 80}px rgba(0,0,0,${0.55 - lift * 0.25})`, padding: border, boxSizing: 'border-box' }}>
        <div style={{ position: 'relative', width: '100%', height: h - border * 2, overflow: 'hidden', background: '#111' }}>
          {/* the picture inside the print keeps pushing in slowly, so even a print on a table is never a still */}
          {src ? <Img src={staticFile(src)} style={{ width: '100%', height: '100%', objectFit: 'cover', objectPosition: pos, filter, transform: `scale(${(1.04 + (zoom * t) / 100).toFixed(5)})` }} /> : null}
          {children}
        </div>
        {label ? <div style={{ fontFamily: NUM, fontWeight: 300, fontSize: border * 1.55, color: INK, textAlign: 'center', lineHeight: 1.7, letterSpacing: '-0.01em' }}>{label}</div> : null}
      </div>
    );
  };

/** two strips of tape slapped on as a cross (rejected, destroyed, gone) */
export const TapeX: React.FC<{ cx: number; cy: number; size?: number; at: number; color?: string; w?: number }> = ({ cx, cy, size = 420, at, color = FAM.salmon.deep, w = 46 }) => {
  const f = useCurrentFrame();
  return <>{[45, -45].map((ang, i) => {
    const a = clamp((f - at - i * 4) / 5);
    if (a <= 0) return null;
    return <div key={i} style={{ position: 'absolute', left: cx - size / 2, top: cy - w / 2, width: size, height: w, transform: `rotate(${ang}deg)`, transformOrigin: '50% 50%' }}>
      <div style={{ width: '100%', height: '100%', background: color, transform: `scaleX(${CURVE.swift(a).toFixed(4)})`, transformOrigin: i ? '100% 50%' : '0 50%' }} /></div>;
  })}</>;
};

/** a hand-drawn ring around a detail */
export const Ring: React.FC<{ cx: number; cy: number; rx: number; ry: number; at: number; color?: string; sw?: number; dur?: number }> = ({ cx, cy, rx, ry, at, color = FAM.sky.partner, sw = 8, dur = 16 }) => {
  const f = useCurrentFrame();
  const a = E.out(clamp((f - at) / dur));
  if (a <= 0) return null;
  const len = 2 * Math.PI * Math.max(rx, ry) * 1.15;
  const d = `M ${cx - rx * 0.96} ${cy - ry * 0.25} C ${cx - rx * 0.9} ${cy - ry * 1.25}, ${cx + rx * 1.15} ${cy - ry * 1.2}, ${cx + rx} ${cy} C ${cx + rx * 0.9} ${cy + ry * 1.25}, ${cx - rx * 1.2} ${cy + ry * 1.15}, ${cx - rx * 1.02} ${cy - ry * 0.05} C ${cx - rx * 0.98} ${cy - ry * 0.5}, ${cx - rx * 0.8} ${cy - ry * 0.8}, ${cx - rx * 0.5} ${cy - ry * 0.98}`;
  return <svg width={1920} height={1080} style={{ position: 'absolute', overflow: 'visible' }}><path d={d} fill="none" stroke={color} strokeWidth={sw} strokeLinecap="round" strokeDasharray={len} strokeDashoffset={len * (1 - a)} /></svg>;
};

/** a hand-drawn arrow from (x1, y1) to (x2, y2) with a bend */
export const Arrow: React.FC<{ x1: number; y1: number; x2: number; y2: number; at: number; bend?: number; color?: string; sw?: number; dur?: number }> = ({ x1, y1, x2, y2, at, bend = 0.25, color = FAM.sky.partner, sw = 8, dur = 14 }) => {
  const f = useCurrentFrame();
  const a = E.out(clamp((f - at) / dur));
  if (a <= 0) return null;
  const mx = (x1 + x2) / 2 - (y2 - y1) * bend, my = (y1 + y2) / 2 + (x2 - x1) * bend;
  const len = Math.hypot(x2 - x1, y2 - y1) * 1.3;
  const ang = Math.atan2(y2 - my, x2 - mx);
  const hd = 34;
  const head = `M ${x2 - hd * Math.cos(ang - 0.5)} ${y2 - hd * Math.sin(ang - 0.5)} L ${x2} ${y2} L ${x2 - hd * Math.cos(ang + 0.5)} ${y2 - hd * Math.sin(ang + 0.5)}`;
  return <svg width={1920} height={1080} style={{ position: 'absolute', overflow: 'visible' }}>
    <path d={`M ${x1} ${y1} Q ${mx} ${my} ${x2} ${y2}`} fill="none" stroke={color} strokeWidth={sw} strokeLinecap="round" strokeDasharray={len} strokeDashoffset={len * (1 - a)} />
    {a > 0.9 ? <path d={head} fill="none" stroke={color} strokeWidth={sw} strokeLinecap="round" strokeLinejoin="round" /> : null}
  </svg>;
};

/** a number that counts to its value (money, people, years). Geist light, white; the unit before or after it
 *  is drawn at 45% of the size, as in the Docu system. */
export const Counter: React.FC<{ to: number; from?: number; at: number; dur?: number; x: number; y: number; size?: number; color?: string; pre?: string; post?: string; glow?: string; font?: string; align?: 'center' | 'left' }> =
  ({ to, from = 0, at, dur = 26, x, y, size = 200, color, pre = '', post = '', align = 'center' }) => {
    const f = useCurrentFrame();
    const a = clamp((f - at) / dur);
    if (f < at) return null;
    const v = Math.round(from + (to - from) * CURVE.swift(a));
    const c = color && color.toUpperCase() === INK ? INK : WHITE;
    const unit: React.CSSProperties = { fontSize: size * 0.45, letterSpacing: '-0.02em' };
    return <div style={{ position: 'absolute', left: x, top: y, transform: `translate(${align === 'center' ? '-50%' : '0'}, -50%) translateY(${((1 - CURVE.swift(clamp((f - at) / 12))) * size * 0.18).toFixed(2)}px)`, fontFamily: NUM, fontWeight: 300, fontSize: size, color: c, lineHeight: 1, letterSpacing: '-0.045em', whiteSpace: 'nowrap', fontVariantNumeric: 'tabular-nums', opacity: clamp((f - at) / 5), textShadow: c === WHITE ? '0 2px 34px rgba(14,30,29,.5)' : undefined }}>{pre ? <span style={{ ...unit, verticalAlign: '0.62em', marginRight: '0.04em' }}>{pre}</span> : null}{v.toLocaleString('en-US')}{post ? <span style={{ ...unit, marginLeft: '0.12em' }}>{post}</span> : null}</div>;
  };

/** a small label (a name under a face, a price): a white box with ink text, or a partner colour box (bg).
 *  It wipes in from the left like the Docu chips. Text with digits is set in Geist light. */
export const Tag: React.FC<{ text: string; x: number; y: number; at: number; size?: number; bg?: string; color?: string; r?: number; out?: number }> = ({ text, x, y, at, size = 36, bg = WHITE, out }) => {
  const f = useCurrentFrame();
  const a = clamp((f - at) / 12);
  const leave = out === undefined ? 0 : clamp((f - out) / 8);
  if (a <= 0 || leave >= 1) return null;
  const e = CURVE.swift(a);
  const num = /\d/.test(text);
  return <div style={{ position: 'absolute', left: x, top: y, transform: `translate(-50%, -50%) translateX(${((1 - e) * -24).toFixed(2)}px)`, opacity: 1 - leave, clipPath: `inset(0 ${((1 - e) * 100).toFixed(1)}% 0 0)`, background: bg, color: INK, fontFamily: num ? NUM : HEAD, fontWeight: num ? 300 : 400, fontSize: size, letterSpacing: '-0.01em', padding: `${size * 0.2}px ${size * 0.5}px ${size * 0.28}px`, whiteSpace: 'nowrap' }}>{text}</div>;
};
