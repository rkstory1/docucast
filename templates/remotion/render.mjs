// node render.mjs <scale> [fromSec] [toSec] [outName] -> out/<outName>.mp4 (muted; the mix is muxed in afterwards)
import { bundle } from '@remotion/bundler';
import { renderMedia, selectComposition } from '@remotion/renderer';
import path from 'path';
const scale = +(process.argv[2] || 1), a = process.argv[3], b = process.argv[4], name = process.argv[5] || `video-${scale}x`;
const serveUrl = await bundle({ entryPoint: path.resolve('src/index.ts'), symlinkPublicDir: true });
const composition = await selectComposition({ serveUrl, id: 'Video' });
const frameRange = a !== undefined && b !== undefined ? [Math.round(+a * 30), Math.min(composition.durationInFrames - 1, Math.round(+b * 30) - 1)] : null;
const t0 = Date.now(); let last = 0;
await renderMedia({ composition, serveUrl, codec: 'h264', outputLocation: `out/${name}.mp4`, scale, crf: +(process.env.CRF || (scale === 1 ? 17 : 19)), muted: true, frameRange, concurrency: +(process.env.CONC || 4), logLevel: 'error', chromiumOptions: { gl: process.env.GL || 'angle' }, overwrite: true,
  onProgress: ({ progress }) => { if (progress - last > 0.1) { last = progress; console.log(Math.round(progress * 100) + '%', Math.round((Date.now() - t0) / 1000) + 's'); } } });
console.log('rendered', name, 'in', Math.round((Date.now() - t0) / 1000), 's');
