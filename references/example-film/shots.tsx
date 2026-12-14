// 101 showcase: the Wright brothers in 30 s, lego (023) look: plates + cut-outs + blurred foreground, camera never still.
import type { Spec } from './scene';
import { glow, rays, dust, wash, fog, kin, yr, cnt, cap, tag, pl, cut, fg, SALMON, BUTTER, PEACH, SKY, LAMP, COLD, FIRE } from './kit';

export const SPECS: Spec[] = [
  // 01 shop
  { id: 'bike shop', p: 1, at: 0, bg: '#0b0805',
    cam: { z: [-320, 60, ['brothers-5', 130, 9], ['bicycle-5', -150, 9]], x: [-190, 26, ['brothers-5', 150, 10], ['dayton-4', -110, 9]], y: [28, -6], ap: 2, focus: 0, amp: 5 },
    items: [pl('03-plate-bikeshop', { z: 850, filter: 'saturate(1.1) contrast(1.05)' }), glow(1500, 260, LAMP, { o: 0.3, z: 700, flicker: 0.4 }), rays({ x: 1900, y: 40, angle: 160, o: 0.2 }),
      yr(1890, 'nineties', { from: 1880, dur: 26, x: 1450, y: 230, size: 300, color: 'rgba(255,255,255,.4)', z: 520 }),
      cut('01-cut-wilbur', 560, 1230, 960, 'brothers', { enter: 'rise', move: [8, 0, 1], shadow: '0 28px 36px rgba(0,0,0,.55)', rim: 'rgba(255,190,120,.5)' }),
      cut('02-cut-orville', 1010, 1240, 930, 'ran', { enter: 'rise', move: [-6, 0, 1], shadow: '0 28px 36px rgba(0,0,0,.55)', rim: 'rgba(255,190,120,.5)' }),
      cut('05-cut-bicycle', 1560, 1130, 520, 'bicycle', { enter: 'right', z: 80, move: [-12, 0, 1.2], shadow: '0 24px 30px rgba(0,0,0,.5)' }),
      cap('Dayton, Ohio', 'dayton', { x: 130, y: 110 }),
      fg('05-cut-bicycle', -200, 1500, 1200, { flip: true, blur: 9 }), dust({ n: 45, o: 0.5 }), wash(FIRE, 0.08, { blend: 'overlay' })], vig: 0.8 },
  // 02 doubt
  { id: 'doubt', p: 2, at: 'they', tin: { type: 'push', dir: 'left', dur: 18 },
    cam: { z: [-300, 56, ['money-5', 120, 8], ['never-6', 150, 8]], x: [180, -26, ['college-5', -150, 10]], y: [20, -5], ap: 2, focus: 0, amp: 5 },
    items: [pl('04-plate-field', { z: 850, filter: 'saturate(1.08)' }), glow(300, 220, '#ffb05a', { o: 0.25, z: 700 }), dust({ n: 40 }),
      cut('01-cut-wilbur', 700, 1240, 980, 'they', { enter: 'rise', move: [6, 0, 1], shadow: '0 28px 36px rgba(0,0,0,.5)', rim: 'rgba(255,190,120,.5)' }),
      cut('02-cut-orville', 1130, 1250, 940, 'had', { enter: 'rise', move: [-5, 0, 1], shadow: '0 28px 36px rgba(0,0,0,.5)', rim: 'rgba(255,190,120,.5)' }),
      kin('No *money.', 1180, 250, 120, { hi: SALMON, align: 'left', z: -60, out: 'and' }),
      kin('No *degree.', 980, 420, 112, { hi: SALMON, align: 'left', z: -60, out: 'and' }),
      kin('Men will *never@never fly@fly', 960, 880, 130, { hi: BUTTER, fixed: true }),
      fg('02-cut-orville', 1900, 1500, 1300, { blur: 10 }), wash('#ffb060', 0.08, { blend: 'overlay' })], vig: 0.8 },
  // 03 tunnel
  { id: 'wind tunnel', p: 3, at: 'so', tin: { type: 'zoom', dur: 18 },
    cam: { z: [-330, 62, ['tunnel-5', 130, 8], ['tested-6', -140, 8], ['hundred-5', 140, 7]], x: [-180, 24, ['wooden-4', 170, 10]], y: [26, -6], ap: 2, focus: 0, amp: 5 },
    items: [pl('06-plate-workshop', { z: 850, filter: 'saturate(1.1) contrast(1.05)' }), glow(960, 360, LAMP, { o: 0.32, z: 700, flicker: 0.5 }), dust({ n: 50 }),
      cut('07-cut-tunnel', 900, 1060, 620, 'wind', { enter: 'grow', move: [6, 0, 1.2], shadow: '0 30px 40px rgba(0,0,0,.6)', rim: 'rgba(255,190,120,.5)' }),
      cut('08-cut-wings', 1450, 990, 480, 'tested', { enter: 'rise', z: -20, move: [-8, 0, 1.4], shadow: '0 26px 34px rgba(0,0,0,.55)' }),
      cut('01-cut-wilbur', 260, 1260, 900, 'built', { enter: 'rise', move: [8, 0, 1], shadow: '0 28px 36px rgba(0,0,0,.55)', rim: 'rgba(255,190,120,.5)' }),
      kin('A wooden *box.', 560, 230, 100, { hi: BUTTER, align: 'left', z: -60, out: 'tested-3' }),
      cnt(200, 'two', 1180, 250, 280, { pre: '', post: '+', dur: 26, z: -60, align: 'left' }),
      kin('*wing shapes@shapes', 1180, 420, 96, { hi: PEACH, align: 'left', z: -60 }),
      wash(FIRE, 0.07, { blend: 'overlay' })], vig: 0.82 },
  // 04 beach
  { id: 'kitty hawk', p: 4, at: 'on', tin: { type: 'push', dir: 'up', dur: 18 },
    cam: { z: [-300, 60, ['december-5', 120, 8], ['cold-5', 130, 8], ['orville-5', -160, 9]], x: [160, -22, ['kitty-4', -130, 10]], y: [24, -6], ap: 2, focus: 0, amp: 5 },
    items: [pl('09-plate-beach', { z: 850, filter: 'saturate(1.12) contrast(1.05)' }), fog({ o: 0.2, color: '#9ab0c8' }), dust({ n: 55, o: 0.5, color: '#f0dcc0' }),
      yr(1903, 'nineteen', { from: 1890, dur: 28, x: 1400, y: 250, size: 340, color: 'rgba(255,255,255,.45)', z: 520 }),
      cap('Kitty Hawk, North Carolina', 'kitty', { x: 130, y: 110 }),
      cut('10-cut-flyer', 1180, 1100, 620, 'orville', { enter: 'right', z: 60, move: [-10, 0, 1.2], shadow: '0 30px 40px rgba(0,0,0,.5)', rim: 'rgba(255,170,110,.5)' }),
      tag('Orville Wright', 1180, 250, 'orville', { size: 56 }),
      cut('02-cut-orville', 520, 1250, 940, 'cold', { enter: 'rise', move: [8, 0, 1], shadow: '0 28px 36px rgba(0,0,0,.5)', rim: 'rgba(255,170,110,.5)' }),
      wash('#ff9a60', 0.07, { blend: 'overlay' })], vig: 0.82 },
  // 05 lift
  { id: 'lift', p: 5, at: 'the', tin: { type: 'bloom', dur: 14, color: '#ffe2b8' }, bg: '#0c0a08',
    cam: { z: [-260, 96, ['roared-4', 140, 6], ['lifted-6', 220, 6]], x: [-120, 30, ['lifted-6', 200, 7]], y: [60, -20, ['lifted-6', -90, 7]], ap: 2, focus: 0, amp: 7 },
    items: [pl('11-plate-sky', { z: 900, filter: 'saturate(1.15) contrast(1.06)' }), glow(960, 420, '#ffcf8a', { r: 1100, o: 0.4, z: 700 }), rays({ x: 960, y: 420, angle: 90, spread: 80, o: 0.18 }),
      cut('10-cut-flyer', 800, 1180, 760, 'engine', { enter: 'right', move: [14, -16, 2.4], shadow: '0 30px 40px rgba(0,0,0,.45)', rim: 'rgba(255,190,120,.5)' }),
      kin('The engine *roared.@roared', 980, 260, 92, { hi: SALMON, align: 'left', z: -60, out: 'lifted-2' }),
      kin('The plane *lifted.@lifted', 980, 420, 104, { hi: BUTTER, align: 'left', z: -60 }),
      dust({ n: 40 }), wash('#ffd9a0', 0.08, { blend: 'overlay' })], vig: 0.7 },
  // 06 the world
  { id: 'twelve seconds', p: 6, at: 'twelve', tin: { type: 'melt', dur: 14 }, bg: '#0a0806',
    cam: { z: [-280, 70, ['hundred-5', 120, 8], ['world-6', -180, 9]], x: [140, -30, ['world-5', 120, 10]], y: [10, -6], ap: 2, focus: 0, amp: 5 },
    items: [pl('11-plate-sky', { z: 900, filter: 'saturate(1.2) brightness(1.05)' }), glow(960, 380, '#ffcf8a', { r: 1200, o: 0.45, z: 700 }), rays({ x: 960, y: 380, angle: 90, spread: 90, o: 0.2 }),
      cut('10-cut-flyer', 1400, 760, 430, 'twelve', { enter: 'fade', z: 160, move: [-16, -6, 0.5], shadow: '0 24px 30px rgba(0,0,0,.4)', rim: 'rgba(255,190,120,.5)' }),
      cnt(12, 'twelve', 330, 330, 360, { post: ' sec', dur: 24, z: -60, align: 'left' }),
      cnt(120, 'hundred-3', 330, 640, 360, { post: ' ft', dur: 28, z: -60, align: 'left' }),
      kin('The world was *never@never the same.@same', 960, 930, 100, { hi: BUTTER, fixed: true }),
      dust({ n: 40 })], vig: 0.7 },
];
