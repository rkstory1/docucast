"""crop.py: cut a reference face out of a finished picture. Run in the video folder:
  ./py crop.py px-001-scene-ff-face.png x0 y0 x1 y1 ref-ff        -> art-src/ref-ff.jpg
Coordinates are pixels of the 1536x1024 picture. Make it square or portrait (taller than wide), the face and hat or hair inside,
then look at the result before attaching it to ChatGPT."""
import sys, os
from PIL import Image
src, x0, y0, x1, y1, name = sys.argv[1], *map(int, sys.argv[2:6]), sys.argv[6]
p = src if os.path.exists(src) else os.path.join('art-src', src)
im = Image.open(p).crop((x0, y0, x1, y1))
if im.width > im.height: print('warning: wider than tall; attached faces must be square or portrait')
out = os.path.join('art-src', name if name.endswith('.jpg') else name + '.jpg'); im.convert('RGB').save(out, quality=92); print(out, im.size)
