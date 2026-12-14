// node stills.mjs <id> <scale> <outdir> t1 t2 ... : one bundle, many stills (seconds)
import { bundle } from '@remotion/bundler';
import { renderStill, selectComposition } from '@remotion/renderer';
import { mkdirSync } from 'fs';
import path from 'path';
const [id, scale, out, ...ts] = process.argv.slice(2); mkdirSync(out, { recursive: true });
const serveUrl = await bundle({ entryPoint: path.resolve('src/index.ts'), symlinkPublicDir: true });
// BROWSER=/path/to/chrome when the headless shell can't animate (it stalls while the Mac's display sleeps)
const bx = { chromiumOptions: { gl: process.env.GL || 'angle' }, ...(process.env.BROWSER ? { browserExecutable: process.env.BROWSER } : {}) };
const composition = await selectComposition({ serveUrl, id, ...bx });
for (const t of ts) {
  const frame = Math.min(Math.round(+t * 30), composition.durationInFrames - 1);
  try { await renderStill({ composition, serveUrl, frame, output: `${out}/t${String(t).padStart(6, '0')}.jpg`, imageFormat: 'jpeg', jpegQuality: 85, scale: +scale, ...bx }); } catch (e) { console.log('ERR', t, String(e.message).split('\n')[0].slice(0, 200)); }
}
console.log('stills', ts.length);
