"""contact.py out.jpg n1 n2 ...: contact sheet of finished pictures by number (3 columns), for checking hands, faces, text"""
import sys, glob, os
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__)); W, H = 720, 480; f = []
for n in sys.argv[2:]: f += glob.glob(f'{D}/px-{int(n):03d}-scene-*.png')
s = Image.new('RGB', (W * 3, H * ((len(f) + 2) // 3)))
for i, p in enumerate(f): s.paste(Image.open(p).convert('RGB').resize((W, H)), ((i % 3) * W, (i // 3) * H))
s.save(sys.argv[1], quality=85); print([os.path.basename(p)[3:-4] for p in f])
