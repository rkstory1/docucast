// bundled by dump-shots.mjs: every shot's events (arrivals, words, marks) with absolute times, for the sound cue sheet
import { SPECS, SHOTS } from './Video';
import { tref } from './scene';
import TL from './timeline.json';
const PARTS = (TL as any).parts as { n: number; start: number; words: { w: string; s: number }[] }[];
export const events = () => SPECS.map((s, i) => {
  const start = SHOTS[i].at;
  const T = (r: any) => (r === undefined ? undefined : typeof r === 'number' ? start + r / 30 : tref(r, s.p, start));
  const ev: any[] = [];
  for (const it of s.items) {
    const k = it.k;
    if (k === 'plate') { ev.push({ k, src: it.src }); continue; }
    if (k === 'cut') { ev.push({ k, src: it.src, t: T(it.in), enter: it.enter, blur: it.blur, h: it.h }); continue; }
    if (k === 'kin') {
      let ptr = start; const P = PARTS.find((x) => x.n === s.p)!;
      for (const ln of (it.text as string).split('|')) for (let tok of ln.trim().split(/\s+/)) {
        let hi = false, r: string | undefined;
        if (tok.startsWith('*')) { tok = tok.slice(1); hi = true; }
        const ai = tok.indexOf('@'); if (ai >= 0) { r = tok.slice(ai + 1); tok = tok.slice(0, ai); }
        const w = tok.toLowerCase().replace(/[^a-z0-9'øåæ]/g, '');
        let sec: number;
        if (r !== undefined) sec = /^-?\d+$/.test(r) ? start + +r / 30 : tref(r, s.p, ptr);
        else { const h = P.words.find((x) => x.w === w && x.s >= ptr - 0.05); sec = h ? h.s : ptr; }
        ptr = Math.max(ptr, sec); ev.push({ k: 'word', t: sec, text: tok, hi, size: it.size, kin: s.items.indexOf(it) });
      }
      ev.push({ k: 'span', kind: 'kin', text: (it.text as string).replace(/[*]/g, '').replace(/@\S+/g, ''), x: it.x, y: it.y, size: it.size, align: it.align, out: T(it.out ?? it.fout), i: s.items.indexOf(it) });
      continue;
    }
    if (['tag', 'cap', 'year', 'count', 'photo', 'chap', 'quote', 'tape', 'ring', 'arrow'].includes(k)) {
      ev.push({ k, t: T(it.at ?? it.in), text: it.text ?? it.label, to: it.to, value: it.value, from: it.from, dur: it.dur, src: it.src });
      if (['tag', 'cap', 'count'].includes(k)) ev.push({ k: 'span', kind: k, t: T(it.at ?? it.in), text: k === 'count' ? (it.pre ?? '') + String(it.to) + (it.post ?? '') : it.text, x: it.x, y: it.y, size: it.size, out: T(it.out ?? it.fout), i: s.items.indexOf(it) });
      continue;
    }
    ev.push({ k, color: it.color });   // atmosphere
  }
  return { id: s.id, p: s.p, start, tin: SHOTS[i].tin?.type || 'dip', events: ev };
});
