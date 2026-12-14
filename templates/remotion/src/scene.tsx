// scene.tsx: a declarative shot (from 023, 116 shots). Every shot is a Spec: a plate, cut-outs, words and marks,
// each arriving on a spoken word, under a camT camera whose glides also sit on words. The px kit does the drawing;
// this file only turns word references into frames, so 100 shots stay short and every cue is checked.
//
// A word reference (Ref) is a string:
//   "ducks"        the first "ducks" of the shot's part at or after the shot start
//   "ducks#1"      the second one from there
//   "16:ducks"     in part 16 (searched from that part's start)
//   "ducks+6" / "ducks-4"   plus or minus frames
//   a number       a frame of the shot as it is
import React from 'react';
import { useShot } from './px/film';
import { Stage, L, camT, drift } from './px/stage';
import { Plate, Cut } from './px/cut';
import { Dust, Embers, Fog, Rays, Glow, Wash, Finish, Rain, Streak } from './px/atmos';
import { Kinetic, Year, Caption, ChapterTitle, Quote, FAM, WHITE, INK } from './px/type';
import { Photo, TapeX, Ring, Arrow, Counter, Tag } from './px/marks';
import { clamp } from './px/core';
import TL from './timeline.json';

type Wd = { w: string; s: number; e: number };
const PARTS = (TL as any).parts as { n: number; start: number; dur: number; words: Wd[] }[];
const part = (n: number) => { const p = PARTS.find((x) => x.n === n); if (!p) throw new Error(`no part ${n}`); return p; };

export type Ref = string | number;
/** absolute seconds of a word reference; p = default part, from = search start (s) */
export const tref = (r: string, p: number, from: number): number => {
  const m = r.match(/^(?:(\d+):)?([^#+\-]+)(?:#(\d+))?([+-]\d+)?$/);
  if (!m) throw new Error(`bad ref ${r}`);
  const pn = m[1] ? +m[1] : p, w = m[2].toLowerCase(), k = m[3] ? +m[3] : 0, d = m[4] ? +m[4] : 0;
  const P = part(pn);
  const t0 = m[1] ? -1 : from - 0.35;
  let hits = P.words.filter((x) => x.w === w && x.s >= t0);
  if (!hits.length) hits = P.words.filter((x) => x.w === w);
  if (!hits[k]) throw new Error(`cue not found: part ${pn} "${w}" #${k} (shot from ${from.toFixed(2)})`);
  return hits[k].s + d / 30;
};
/** a shot's start: its first word, 0.2 s early */
export const startOf = (r: string, p: number) => tref(r, p, part(p).start) - 0.2;

type Track = [number, number, ...[Ref, number, number?][]];
export type Item = { k: string; [prop: string]: any };
export type Spec = {
  id: string; p: number; at: string | number; tin?: any;
  bg?: string; flow?: number; mb?: boolean;
  cam: { z?: Track; x?: Track; y?: Track; roll?: Track; ap?: number; focus?: number; amp?: number; seed?: number };
  items: Item[]; vig?: number; grain?: number;
};

const REFPROPS = ['in', 'out', 'at', 'fin', 'fout'];
const ATMOS: Record<string, React.FC<any>> = { dust: Dust, embers: Embers, fog: Fog, rays: Rays, glow: Glow, wash: Wash, rain: Rain, streak: Streak };
const MARKS: Record<string, React.FC<any>> = { kin: Kinetic, year: Year, cap: Caption, chap: ChapterTitle, quote: Quote, photo: Photo, tape: TapeX, ring: Ring, arrow: Arrow, count: Counter, tag: Tag };

export const Scene: React.FC<{ s: Spec; start: number }> = ({ s, start }) => {
  const { f, at } = useShot();
  const R = (r: Ref): number => (typeof r === 'number' ? r : at(tref(r, s.p, start)));
  const tr = (t?: Track) => (t ? ([t[0], t[1], ...t.slice(2).map((g: any) => [R(g[0]), g[1], g[2] ?? 10])] as any) : undefined);
  const tracks: any = {};
  (['z', 'x', 'y', 'roll'] as const).forEach((k) => { if (s.cam[k]) tracks[k] = tr(s.cam[k]); });
  const cam = (ff: number) => drift(camT(ff, tracks, { ap: s.cam.ap ?? 4.5, focus: s.cam.focus ?? 0 }), ff, s.cam.amp ?? 6, s.cam.seed ?? 3);
  /** opacity ramp: fade in from fin, out from fout (frames 18) */
  const fo = (it: Item) => {
    let o = it.o ?? 1;
    if (it.fin !== undefined) o *= clamp((f - R(it.fin)) / (it.fdur ?? 18));
    if (it.fout !== undefined) o *= 1 - clamp((f - R(it.fout)) / (it.fdur ?? 18));
    return o;
  };
  const render = (it: Item, i: number): React.ReactNode => {
    const { k, z, fixed, lo, ...rest } = it;
    const p: any = { ...rest };
    REFPROPS.forEach((key) => { if (p[key] !== undefined && key !== 'fin' && key !== 'fout') p[key] = R(p[key]); });
    delete p.fin; delete p.fout; delete p.fdur;
    if (k === 'plate') return <Plate key={i} z={z ?? 800} s={1.52} {...p} o={fo(it)} />;
    if (k === 'cut') { if (p.o !== undefined || it.fin !== undefined || it.fout !== undefined) p.o = fo(it); return <Cut key={i} z={z ?? 0} shadow="0 30px 60px rgba(0,0,0,.55)" {...p} />; }
    if (ATMOS[k]) { const C = ATMOS[k]; const o = fo(it); return <C key={i} {...(z !== undefined ? { z } : {})} {...(fixed ? { fixed } : {})} {...p} o={o} />; }
    if (k === 'kin') {
      // text: lines split by |, words by spaces; *word = partner colour block; word@ref sets its own cue
      let ptr = start;
      const hi = p.hi ?? FAM.sky.partner;
      const lines = (p.text as string).split('|').map((ln) => ln.trim().split(/\s+/).map((tok) => {
        let t = tok, h: string | undefined, r: string | undefined;
        if (t.startsWith('*')) { t = t.slice(1); h = hi; }
        const ai = t.indexOf('@'); if (ai >= 0) { r = t.slice(ai + 1); t = t.slice(0, ai); }
        const w = t.toLowerCase().replace(/[^a-z0-9'øåæ]/g, '');
        let sec: number;
        if (r !== undefined) sec = /^-?\d+$/.test(r) ? start + +r / 30 : tref(r, s.p, ptr);
        else {
          // a word that is not spoken after the previous one arrives with the previous one
          const P = part(s.p); const hit = P.words.find((x) => x.w === w && x.s >= ptr - 0.05);
          sec = hit ? hit.s : ptr;
        }
        ptr = Math.max(ptr, sec);
        return { t, at: at(sec), hi: h };
      }));
      delete p.text; delete p.hi;
      const node = <Kinetic {...p} lines={lines} />;
      return <L key={i} {...(fixed || z === undefined ? { fixed: true } : { z })} o={fo(it)}>{node}</L>;
    }
    if (k === 'node') { const node = p.node(f, R); return z === undefined && !fixed ? <React.Fragment key={i}>{node}</React.Fragment> : <L key={i} {...(fixed ? { fixed: true } : { z })} o={fo(it)}>{node}</L>; }
    const C = MARKS[k];
    if (!C) throw new Error(`unknown item ${k}`);
    if (p.children && typeof p.children === 'function') p.children = p.children(R);
    if (k === 'quote') { p.words = p.words.map(([t, r]: [string, Ref]) => [t, R(r)]); if (p.byAt !== undefined) p.byAt = R(p.byAt); }
    const defFixed = k === 'tag' || k === 'cap' || k === 'quote';
    return <L key={i} {...(fixed || (z === undefined && defFixed) ? { fixed: true } : { z: z ?? 0 })} o={fo(it)} {...(lo || {})}><C {...p} /></L>;
  };
  return (
    <Stage cam={cam} bg={s.bg ?? '#0b0d10'} flow={s.flow} mb={s.mb}>
      {s.items.map(render)}
      <Finish vig={s.vig ?? 0.8} grain={s.grain} />
    </Stage>
  );
};

export { FAM, WHITE, INK };
