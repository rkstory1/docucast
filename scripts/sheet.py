"""sheet.py out.jpg name1 name2 ... : contact sheet of images in art-src (cut-outs on green so the edges show)"""
import sys, site, os; sys.path.append(site.getusersitepackages())   # run with ../py (the skill venv has Pillow)
from PIL import Image
out, names = sys.argv[1], sys.argv[2:]
d = os.path.dirname(os.path.abspath(__file__)); tiles = []
for n in names:
    im = Image.open(f'{d}/{n}.png'); info = (im.size, im.mode, im.getchannel('A').getextrema() if im.mode == 'RGBA' else '')
    print(n, *info)
    bg = Image.new('RGB', im.size, (60, 90, 60))
    if im.mode == 'RGBA': bg.paste(im, (0, 0), im)
    else: bg = im.convert('RGB')
    bg.thumbnail((860, 620)); tiles.append(bg)
cols = 2 if len(tiles) <= 4 else 3; rows = (len(tiles) + cols - 1) // cols
sheet = Image.new('RGB', (cols * 870, rows * 630), (20, 20, 20))
for i, t in enumerate(tiles): sheet.paste(t, ((i % cols) * 870, (i // cols) * 630))
sheet.save(out, quality=85)
