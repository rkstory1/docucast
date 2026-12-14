// Parallax kit air: everything between the lens and the picture. All of it is drawn in code and is the same on
// every render (seeded), so nothing flickers between frames of a 4K render.
import React from 'react';
import { staticFile, useCurrentFrame } from 'remotion';
import { clamp, noise, rnd, W, H } from './core';
import { L } from './stage';

/** floating dust or pollen: slow, soft, twinkling. Put one far (z 300) and one near (z -300) for depth. */
export const Dust: React.FC<{ n?: number; z?: number; seed?: number; color?: string; size?: number; speed?: number; o?: number; blur?: number }> =
  ({ n = 60, z = -200, seed = 1, color = '#ffe2b0', size = 5, speed = 1, o = 0.55, blur = 0 }) => {
    const f = useCurrentFrame();
    return (
      <L z={z} blur={blur}>
        <svg width={W} height={H} style={{ position: 'absolute', overflow: 'visible' }}>
          {Array.from({ length: n }, (_, i) => {
            const s = seed * 100 + i;
            const r = (0.35 + rnd(s) * 1) * size;
            const x = ((rnd(s + 1) * (W + 400) + f * speed * (0.15 + rnd(s + 2) * 0.5) + noise(f / 60, s) * 40) % (W + 400)) - 200;
            const y = ((rnd(s + 3) * (H + 300) - f * speed * (0.08 + rnd(s + 4) * 0.25) + noise(f / 75, s + 7) * 30 + 9000 * (H + 300)) % (H + 300)) - 150;
            const tw = 0.35 + 0.65 * (0.5 + 0.5 * Math.sin(f / (14 + rnd(s + 5) * 30) + s));
            return <circle key={i} cx={x} cy={y} r={r} fill={color} opacity={o * tw * (0.3 + rnd(s + 6) * 0.7)} />;
          })}
        </svg>
      </L>
    );
  };

/** sparks rising from a fire: fast, bright, swaying, dying as they climb */
export const Embers: React.FC<{ n?: number; z?: number; seed?: number; x?: number; y?: number; w?: number; rise?: number; color?: string; size?: number; o?: number }> =
  ({ n = 70, z = -100, seed = 3, x = W / 2, y = H + 40, w = W, rise = H * 1.1, color = '#ffb347', size = 4, o = 1 }) => {
    const f = useCurrentFrame();
    return (
      <L z={z} blend="screen">
        <svg width={W} height={H} style={{ position: 'absolute', overflow: 'visible' }}>
          {Array.from({ length: n }, (_, i) => {
            const s = seed * 131 + i;
            const life = 50 + rnd(s) * 90;
            const t = ((f + rnd(s + 1) * life) % life) / life;
            const k = Math.floor((f + rnd(s + 1) * life) / life);
            const x0 = x + (rnd(s + 2 + k * 3) - 0.5) * w;
            const px = x0 + noise(f / 18, s) * 60 * t + (rnd(s + 4) - 0.5) * 220 * t;
            const py = y - rise * (0.25 + rnd(s + 5 + k) * 0.75) * Math.pow(t, 0.8);
            const r = size * (0.4 + rnd(s + 6) * 0.9) * (1 - t * 0.6);
            const a = o * Math.min(1, t * 8) * Math.pow(1 - t, 1.3);
            return <g key={i}>
              <circle cx={px} cy={py} r={r * 3.2} fill={color} opacity={a * 0.18} />
              <circle cx={px} cy={py} r={r} fill="#fff3d0" opacity={a} />
            </g>;
          })}
        </svg>
      </L>
    );
  };

/** drifting fog or smoke: a few huge soft blobs. dir 1 = to the right, -1 = left; up > 0 makes it climb (smoke) */
export const Fog: React.FC<{ z?: number; seed?: number; color?: string; o?: number; n?: number; y?: number; h?: number; speed?: number; up?: number; blend?: any }> =
  ({ z = 100, seed = 5, color = '#c9d6e8', o = 0.22, n = 5, y = H * 0.62, h = H * 0.6, speed = 1, up = 0, blend }) => {
    const f = useCurrentFrame();
    return (
      <L z={z} blend={blend}>
        {Array.from({ length: n }, (_, i) => {
          const s = seed * 17 + i;
          const bw = 900 + rnd(s) * 900;
          const x = ((rnd(s + 1) * (W + bw * 2) + f * speed * (0.35 + rnd(s + 2) * 0.5)) % (W + bw * 2)) - bw * 1.5;
          const yy = y + (rnd(s + 3) - 0.5) * h * 0.6 - ((f * up * (0.3 + rnd(s + 4) * 0.5)) % (H * 1.4)) * (up ? 1 : 0) + noise(f / 90, s) * 30;
          return <div key={i} style={{ position: 'absolute', left: x, top: yy - h / 2, width: bw, height: h, borderRadius: '50%', background: `radial-gradient(ellipse at center, ${color} 0%, transparent 68%)`, opacity: o * (0.5 + rnd(s + 5) * 0.5), filter: 'blur(30px)' }} />;
        })}
      </L>
    );
  };

/** light shafts fanning out from a point (a window, a lamp, a fire) */
export const Rays: React.FC<{ x: number; y: number; z?: number; n?: number; color?: string; o?: number; len?: number; spread?: number; angle?: number; seed?: number }> =
  ({ x, y, z = 50, n = 7, color = '#ffd9a0', o = 0.2, len = 1800, spread = 70, angle = 90, seed = 2 }) => {
    const f = useCurrentFrame();
    return (
      <L z={z} blend="screen">
        <svg width={W} height={H} style={{ position: 'absolute', overflow: 'visible', filter: 'blur(14px)' }}>
          <defs><linearGradient id={`ray${seed}`} x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor={color} stopOpacity="1" /><stop offset="1" stopColor={color} stopOpacity="0" /></linearGradient></defs>
          {Array.from({ length: n }, (_, i) => {
            const s = seed * 23 + i;
            const a = angle - spread / 2 + (spread * (i + rnd(s) * 0.6)) / n + noise(f / 120, s) * 2.5;
            const wdt = 30 + rnd(s + 1) * 90;
            const fl = 0.55 + 0.45 * noise(f / 40, s + 3) ;
            return <polygon key={i} points={`0,${-wdt * 0.12} ${len},${-wdt} ${len},${wdt} 0,${wdt * 0.12}`} fill={`url(#ray${seed})`} opacity={o * (0.4 + rnd(s + 2) * 0.6) * (0.75 + 0.25 * fl)} transform={`translate(${x} ${y}) rotate(${a})`} />;
          })}
        </svg>
      </L>
    );
  };

/** a soft light source. flicker 0..1 makes it a flame. */
export const Glow: React.FC<{ x: number; y: number; r?: number; z?: number; color?: string; o?: number; flicker?: number; seed?: number; fixed?: boolean; blend?: any }> =
  ({ x, y, r = 500, z = 0, color = '#ff9a3c', o = 0.6, flicker = 0, seed = 4, fixed, blend = 'screen' }) => {
    const f = useCurrentFrame();
    const k = 1 - flicker * (0.5 + 0.5 * noise(f / 5, seed)) * 0.55 - flicker * (0.5 + 0.5 * noise(f / 23, seed + 3)) * 0.25;
    return <L z={z} blend={blend} fixed={fixed}><div style={{ position: 'absolute', left: x - r, top: y - r, width: r * 2, height: r * 2, borderRadius: '50%', background: `radial-gradient(circle, ${color} 0%, transparent 70%)`, opacity: clamp(o * k) }} /></L>;
  };

/** a colour that floods the whole frame (red when things go wrong, firelight on a room). */
export const Wash: React.FC<{ color: string; o?: number; flicker?: number; blend?: any; seed?: number }> = ({ color, o = 0.3, flicker = 0, blend = 'soft-light', seed = 8 }) => {
  const f = useCurrentFrame();
  const k = 1 - flicker * (0.5 + 0.5 * noise(f / 6, seed)) * 0.6;
  return <L fixed blend={blend}><div style={{ position: 'absolute', inset: 0, background: color, opacity: clamp(o * k) }} /></L>;
};

/** the anamorphic lens streak: a thin horizontal line of light through a bright point */
export const Streak: React.FC<{ x: number; y: number; z?: number; w?: number; color?: string; o?: number }> = ({ x, y, z = -50, w = 1500, color = '#7fb6ff', o = 0.7 }) => {
  const f = useCurrentFrame();
  const k = 0.8 + 0.2 * noise(f / 30, 6);
  return <L z={z} blend="screen">
    <div style={{ position: 'absolute', left: x - (w * k) / 2, top: y - 3, width: w * k, height: 6, background: `linear-gradient(90deg, transparent, ${color} 45%, #fff 50%, ${color} 55%, transparent)`, filter: 'blur(3px)', opacity: o }} />
    <div style={{ position: 'absolute', left: x - (w * k) / 4, top: y - 14, width: (w * k) / 2, height: 28, background: `radial-gradient(ellipse, ${color}, transparent 70%)`, filter: 'blur(10px)', opacity: o * 0.5 }} />
  </L>;
};

/** rain: slanted streaks at two depths */
export const Rain: React.FC<{ n?: number; z?: number; seed?: number; o?: number; angle?: number; color?: string; speed?: number }> = ({ n = 140, z = -150, seed = 9, o = 0.35, angle = 12, color = '#cfe0ff', speed = 1 }) => {
  const f = useCurrentFrame();
  return (
    <L z={z}>
      <svg width={W} height={H} style={{ position: 'absolute', overflow: 'visible' }}>
        {Array.from({ length: n }, (_, i) => {
          const s = seed * 41 + i;
          const v = (34 + rnd(s) * 30) * speed;
          const y = ((rnd(s + 1) * (H + 300) + f * v) % (H + 300)) - 150;
          const x = rnd(s + 2) * (W + 400) - 200 - (y * Math.tan((angle * Math.PI) / 180));
          const len = 40 + rnd(s + 3) * 70;
          return <line key={i} x1={x} y1={y} x2={x - len * Math.sin((angle * Math.PI) / 180)} y2={y + len} stroke={color} strokeWidth={1 + rnd(s + 4) * 1.4} opacity={o * (0.3 + rnd(s + 5) * 0.7)} strokeLinecap="round" />;
        })}
      </svg>
    </L>
  );
};

/** dark corners: pulls the eye to the middle and hides plate edges */
export const Vignette: React.FC<{ o?: number; color?: string; inner?: number }> = ({ o = 0.75, color = '#000', inner = 42 }) => (
  <L fixed><div style={{ position: 'absolute', inset: 0, background: `radial-gradient(ellipse at 50% 48%, transparent ${inner}%, ${color} 118%)`, opacity: o }} /></L>
);

/** film grain: one noise tile, shifted to a new spot on every frame */
export const Grain: React.FC<{ o?: number; size?: number }> = ({ o = 0.16, size = 512 }) => {
  const f = Math.round(useCurrentFrame());
  const x = Math.floor(rnd(f * 3.1) * size), y = Math.floor(rnd(f * 7.7 + 2) * size);
  return <L fixed blend="overlay"><div style={{ position: 'absolute', left: -size, top: -size, width: W + size * 2, height: H + size * 2, backgroundImage: `url(${staticFile('px/grain.png')})`, backgroundSize: `${size}px ${size}px`, transform: `translate(${x}px, ${y}px)`, opacity: o }} /></L>;
};

/** the usual finish for a shot: vignette + grain */
export const Finish: React.FC<{ vig?: number; grain?: number; color?: string }> = ({ vig = 0.75, grain = 0.16, color }) => <><Vignette o={vig} color={color} /><Grain o={grain} /></>;
