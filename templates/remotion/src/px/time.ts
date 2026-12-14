// Word timing: every action in a shot is placed on a spoken word of the voice (timeline.json, built by timeline.py).
import type React from 'react';
import { useCurrentFrame } from 'remotion';
import TL from '../timeline.json';

type Part = { n: number; start: number; dur: number; words: { w: string; s: number; e: number }[] };
const parts = (TL as any).parts as Part[];
const part = (n: number) => { const p = parts.find((x) => x.n === n); if (!p) throw new Error(`no part ${n} in timeline.json`); return p; };

/** absolute time (s) of a spoken word: part number, word (lower case, as written in the script), which occurrence */
export const cue = (n: number, w: string, k = 0): number => {
  const hits = part(n).words.filter((x) => x.w === w.toLowerCase());
  if (!hits[k]) throw new Error(`cue not found: part ${n} "${w}" #${k}`);
  return hits[k].s;
};
export const ps = (n: number) => part(n).start;                       // part start (s)
export const pe = (n: number) => part(n).start + part(n).dur;         // part end (s)
export const END = (TL as any).end as number;                         // end of the video, end screen included (s)
/** inside a shot: f = frame since the shot started, at(sec) = that absolute time as a frame of this shot */
export const useShot = (start: number) => { const f = useCurrentFrame(); return { f, at: (sec: number) => Math.round((sec - start) * 30) }; };
export type Shot = React.FC<{ start: number; end: number }>;
