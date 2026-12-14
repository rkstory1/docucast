// node dump-shots.mjs -> src/shots.json (every shot's id, start, transition) and src/events.json (every arrival, word and mark
// with its time). Run it after ANY change to a shot or to timeline.json, then ./py qc-events.py and ./py mix.py.
import { build } from 'esbuild';
import fs from 'fs';
import os from 'os';
import path from 'path';
const out = path.join(os.tmpdir(), `px-events-${process.pid}.mjs`);
await build({ entryPoints: ['src/_events.ts'], bundle: true, platform: 'node', format: 'esm', outfile: out,
  loader: { '.png': 'text', '.jpg': 'text' }, jsx: 'automatic', logLevel: 'error' });
const m = await import(out + '?' + Date.now());
const ev = m.events();
fs.writeFileSync('src/shots.json', JSON.stringify(ev.map((s) => ({ id: s.id, at: +s.start.toFixed(3), tin: s.tin })), null, 0));
fs.writeFileSync('src/events.json', JSON.stringify(ev, null, 0));
fs.unlinkSync(out);
console.log(ev.length, 'shots,', ev.reduce((a, s) => a + s.events.length, 0), 'events');
process.exit(0);
