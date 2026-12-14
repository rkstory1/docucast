"""peek.py name t0 t1 [step] : stills between two times on one sheet, out/sheets/name.jpg (4 columns, 480 px)"""
import sys, subprocess, glob
from PIL import Image
n, a, b = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); st = float(sys.argv[4]) if len(sys.argv) > 4 else 2
ts = []; t = a
while t < b: ts.append(f'{t:.2f}'); t += st
subprocess.run(['./at.sh', n, '5'] + ts, capture_output=True)
f = sorted(glob.glob(f'out/sheets/_{n}/*.jpg')); s = Image.new('RGB', (480 * 4, 270 * ((len(f) + 3) // 4)))
for i, p in enumerate(f): s.paste(Image.open(p).resize((480, 270)), ((i % 4) * 480, (i // 4) * 270))
s.save(f'out/sheets/{n}.jpg', quality=86); print(len(f), 'frames', ts[0], ts[-1])
