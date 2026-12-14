// Parallax kit type: words that live inside the scene (put them in an <L> behind the subject so the person
// covers part of the letters), each arriving on its spoken word.
//
// Fonts (Almarai, Geist, both SIL OFL) and colours are one small design system, chosen on
// Dec 7, 2026: Almarai 400 for headlines and labels (never bold), Geist 300 for numbers, text only ever white
// or ink #0E1E1D. Emphasis is size, position, or a partner-colour block behind a word with ink text on it;
// never coloured letters, never a glow. Sharp corners.
import React from 'react';
import { staticFile, useCurrentFrame } from 'remotion';
import { loadFont } from '@remotion/fonts';
import { clamp, CURVE, E, W } from './core';

for (const [file, w] of [['Almarai-Light', '300'], ['Almarai-Regular', '400'], ['Almarai-Bold', '700']] as const) loadFont({ family: 'Almarai', url: staticFile(`fonts/${file}.woff2`), weight: w });
for (const [file, w] of [['Geist-Light', '300'], ['Geist-Regular', '400']] as const) loadFont({ family: 'Geist', url: staticFile(`fonts/${file}.woff2`), weight: w });

export const INK = '#0E1E1D', WHITE = '#FFFFFF';
/** colour families: tint = card fill, partner = accents (blocks behind words, rules, rings), deep = a stronger accent */
export const FAM = {
  sky: { pale: '#F1FAFF', tint: '#D8F1FF', partner: '#A8DEFF', deep: '#80CEFF' },
  green: { pale: '#F6FFF1', tint: '#EBFFE0', partner: '#ABFFA8', deep: '#8CFFA7' },
  peach: { pale: '#FFF8F2', tint: '#FFF1DF', partner: '#FFD9A8', deep: '#FFC98A' },
  lavender: { pale: '#F3F1FF', tint: '#ECE6FF', partner: '#D4D5FF', deep: '#B5A8FF' },
  butter: { pale: '#FFFBDD', tint: '#FFFBDD', partner: '#FFE8A8', deep: '#FFE8A8' },
  pink: { pale: '#FEF2FF', tint: '#FFE5F9', partner: '#FFA8F6', deep: '#FF8FEF' },
  salmon: { pale: '#FFF2F2', tint: '#FFE8E6', partner: '#FFB1A8', deep: '#FF9C90' },
} as const;
export type Fam = keyof typeof FAM;
export const HEAD = 'Almarai, system-ui, sans-serif', NUM = 'Geist, system-ui, sans-serif';
export const DISPLAY = HEAD, LABEL = HEAD, SERIF = HEAD, HAND = NUM; // older names
// a soft ink halo so white type stays readable on a bright picture (a reading aid, not a glow)
const HALO = '0 2px 34px rgba(14,30,29,.55), 0 1px 4px rgba(14,30,29,.35)';
const txt = (c?: string) => (c && c.toUpperCase() === INK ? INK : c === 'ink' ? INK : WHITE);

export type Word = { t: string; at: number; hi?: string; color?: string };
type KProps = {
  lines: Word[][];          // lines of words, each with the frame it arrives. hi = a partner colour block behind the word
  x: number; y: number;     // centre of the block (or left edge with align 'left')
  size?: number; color?: string; align?: 'center' | 'left' | 'right';
  lead?: number;            // line height factor
  track?: number;           // letter spacing in em
  out?: number;             // frame the whole block leaves
  o?: number; halo?: boolean;
  glow?: string; font?: string; stroke?: string; // ignored, kept so older shots still compile
};
/** big words, one by one: each lands with a short rise and a soft focus pull, then holds. Sentence case. */
export const Kinetic: React.FC<KProps> = ({ lines, x, y, size = 150, color, align = 'center', lead = 1.06, track = -0.035, out, o = 1, halo = true }) => {
  const f = useCurrentFrame();
  const leave = out === undefined ? 0 : clamp((f - out) / 9);
  if (leave >= 1) return null;
  const tx = align === 'center' ? '-50%' : align === 'right' ? '-100%' : '0';
  const base = txt(color);
  return (
    <div style={{ position: 'absolute', left: x, top: y, transform: `translate(${tx}, -50%) translateY(${(-E.in(leave) * size * 0.25).toFixed(2)}px)`, textAlign: align, fontFamily: HEAD, fontWeight: 400, fontSize: size, lineHeight: lead, letterSpacing: `${track}em`, whiteSpace: 'nowrap', opacity: o * (1 - leave), filter: leave > 0 ? `blur(${(leave * 12).toFixed(1)}px)` : undefined }}>
      {lines.map((ln, i) => (
        <div key={i}>
          {ln.map((w, j) => {
            const a = clamp((f - w.at) / 11);
            const e = CURVE.swift(a);
            const block = w.hi || (w.color && w.color.toUpperCase() !== INK && w.color.toUpperCase() !== WHITE && w.color !== 'ink' ? w.color : undefined);
            return <span key={j} style={{
              display: 'inline-block', marginRight: j < ln.length - 1 ? '0.24em' : 0, opacity: a <= 0 ? 0 : clamp(a * 3),
              color: block ? INK : base, background: block, padding: block ? '0 0.16em 0.08em' : undefined, marginTop: block ? '0.04em' : undefined, marginBottom: block ? '0.04em' : undefined,
              transform: `translateY(${((1 - e) * size * 0.3).toFixed(2)}px)`,
              clipPath: block ? `inset(0 ${((1 - CURVE.swift(clamp((f - w.at) / 14))) * 100).toFixed(1)}% 0 0)` : undefined,
              filter: a < 1 ? `blur(${((1 - e) * 8).toFixed(1)}px)` : undefined,
              textShadow: !block && halo && base === WHITE ? HALO : undefined,
            }}>{w.t}</span>;
          })}
        </div>
      ))}
    </div>
  );
};

/** a huge year that counts to its value as it arrives (sits in the sky behind people). Geist light. */
export const Year: React.FC<{ value: number; from?: number; at: number; dur?: number; x: number; y: number; size?: number; color?: string; o?: number; out?: number; outline?: boolean; glow?: string; font?: string }> =
  ({ value, from, at, dur = 18, x, y, size = 420, color, o = 1, out, outline }) => {
    const f = useCurrentFrame();
    const a = clamp((f - at) / dur);
    const leave = out === undefined ? 0 : clamp((f - out) / 9);
    if (a <= 0 || leave >= 1) return null;
    const e = CURVE.swift(a);
    const v = Math.round((from ?? value - 18) + (value - (from ?? value - 18)) * e);
    const c = color && color.startsWith('rgba') ? color : txt(color);
    return <div style={{ position: 'absolute', left: x, top: y, transform: `translate(-50%, -50%) scale(${(1.1 - 0.1 * e).toFixed(4)})`, fontFamily: NUM, fontWeight: 300, fontSize: size, lineHeight: 1, letterSpacing: '-0.045em', color: outline ? 'transparent' : c, WebkitTextStroke: outline ? `2px ${c}` : undefined, opacity: o * clamp(a * 3) * (1 - leave), fontVariantNumeric: 'tabular-nums', whiteSpace: 'nowrap' }}>{v}</div>;
  };

/** place and date line: small uppercase label that types on, after a short partner-colour rule */
export const Caption: React.FC<{ text: string; at: number; x: number; y: number; size?: number; color?: string; accent?: string; out?: number; align?: 'left' | 'center' }> =
  ({ text, at, x, y, size = 40, color, accent = FAM.sky.partner, out, align = 'left' }) => {
    const f = useCurrentFrame();
    const a = clamp((f - at) / 12);
    const leave = out === undefined ? 0 : clamp((f - out) / 9);
    if (a <= 0 || leave >= 1) return null;
    const n = Math.round(clamp((f - at - 4) / (text.length * 0.55)) * text.length);
    return <div style={{ position: 'absolute', left: x, top: y, transform: align === 'center' ? 'translateX(-50%)' : undefined, opacity: 1 - leave, display: 'flex', alignItems: 'center', gap: size * 0.5 }}>
      <div style={{ width: size * 0.42, height: size * 0.42 * CURVE.swift(a), background: accent }} />
      <div style={{ fontFamily: HEAD, fontWeight: 400, fontSize: size, letterSpacing: '0.06em', color: txt(color), textTransform: 'uppercase', textShadow: txt(color) === WHITE ? HALO : undefined, whiteSpace: 'nowrap' }}>
        {text.slice(0, n)}<span style={{ opacity: 0 }}>{text.slice(n)}</span>
      </div>
    </div>;
  };

/** a quote that appears word by word (words: [text, frame]); the source sits in a small white tag */
export const Quote: React.FC<{ words: [string, number][]; x: number; y: number; w?: number; size?: number; color?: string; accent?: string; by?: string; byAt?: number }> =
  ({ words, x, y, w = 900, size = 64, color, accent = FAM.sky.partner, by, byAt = 0 }) => {
    const f = useCurrentFrame();
    return <div style={{ position: 'absolute', left: x, top: y, width: w, fontFamily: HEAD, fontWeight: 400, fontSize: size, lineHeight: 1.22, letterSpacing: '-0.02em', color: txt(color), textShadow: txt(color) === WHITE ? HALO : undefined }}>
      <div style={{ width: size * 0.9, height: size * 0.16, background: accent, marginBottom: size * 0.45, transform: `scaleX(${CURVE.swift(clamp((f - words[0][1] + 8) / 12))})`, transformOrigin: '0 50%' }} />
      {words.map(([t, at], i) => { const a = clamp((f - at) / 10); return <span key={i} style={{ display: 'inline-block', marginRight: '0.26em', opacity: clamp(a * 2), transform: `translateY(${((1 - CURVE.swift(a)) * 16).toFixed(2)}px)`, filter: a < 1 ? `blur(${((1 - a) * 5).toFixed(1)}px)` : undefined }}>{t}</span>; })}
      {by ? <div style={{ marginTop: size * 0.5 }}><span style={{ display: 'inline-block', background: WHITE, color: INK, fontFamily: NUM, fontWeight: 300, fontSize: size * 0.42, padding: `${size * 0.1}px ${size * 0.24}px`, textShadow: 'none', opacity: clamp((f - byAt) / 10) }}>{by}</span></div> : null}
    </div>;
  };

/** chapter card type: a small partner-colour label over a title whose letters arrive one by one */
export const ChapterTitle: React.FC<{ n: string; title: string; at: number; x?: number; y: number; size?: number; color?: string; accent?: string; glow?: string }> =
  ({ n, title, at, x = W / 2, y, size = 150, color, accent = FAM.sky.partner }) => {
    const f = useCurrentFrame();
    const a = clamp((f - at) / 14);
    if (a <= 0) return null;
    return <div style={{ position: 'absolute', left: x, top: y, transform: 'translate(-50%, -50%)', textAlign: 'center', whiteSpace: 'nowrap' }}>
      <div style={{ display: 'inline-block', background: accent, color: INK, fontFamily: HEAD, fontWeight: 400, fontSize: size * 0.2, letterSpacing: '0.08em', textTransform: 'uppercase', padding: `${size * 0.05}px ${size * 0.13}px ${size * 0.065}px`, marginBottom: size * 0.16, clipPath: `inset(0 ${((1 - CURVE.swift(a)) * 100).toFixed(1)}% 0 0)` }}>{n}</div>
      <div style={{ fontFamily: HEAD, fontWeight: 400, fontSize: size, lineHeight: 1.02, color: txt(color), letterSpacing: '-0.04em', textShadow: txt(color) === WHITE ? HALO : undefined }}>
        {title.split('').map((ch, i) => { const b = clamp((f - at - 6 - i * 1.4) / 13); const e = CURVE.swift(b); return <span key={i} style={{ display: 'inline-block', whiteSpace: 'pre', opacity: clamp(b * 2.5), transform: `translateY(${((1 - e) * size * 0.35).toFixed(2)}px)`, filter: b < 1 ? `blur(${((1 - e) * 8).toFixed(1)}px)` : undefined }}>{ch}</span>; })}
      </div>
    </div>;
  };
