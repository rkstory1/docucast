"""placeholders.py: a stand-in image for every name in art-src/queue.json not made yet, so the edit can be built and
checked while the ChatGPT queue runs. Plates become a dark grey frame, cut-outs a grey shape on transparency, both with
their name written on them, and every stand-in is listed in remotion/public/art/.placeholders. import-art.sh drops a
name from the list when the real image arrives. Never render a final while the list is not empty.
Usage: ./py art-src/placeholders.py"""
import json, os
from PIL import Image, ImageDraw
D = os.path.dirname(os.path.abspath(__file__)); ART = os.path.join(D, '..', 'remotion', 'public', 'art')
Q = json.load(open(os.path.join(D, 'queue.json')))
os.makedirs(ART, exist_ok=True)
lst = os.path.join(ART, '.placeholders')
have = set(open(lst).read().split()) if os.path.exists(lst) else set()
for prompt, name in Q:
    if os.path.exists(os.path.join(D, name)): continue
    if '-scene-' in name:   # a full scene is drawn from two files (layers.py), both stood in for; old dates so layers.py replaces them
        b = os.path.join(ART, name[3:-4])
        if not os.path.exists(b + '.jpg') or name in have:
            im = Image.new('RGB', (1440, 960), (120, 124, 130)); d = ImageDraw.Draw(im); d.text((80, 80), name, fill=(255, 255, 255), font_size=48); im.save(b + '.jpg')
            Image.new('RGBA', (1440, 960), (0, 0, 0, 0)).save(b + '-fg.png'); os.utime(b + '-fg.png', (1, 1)); have.add(name)
        continue
    p = os.path.join(ART, name)
    if not os.path.exists(p) or name in have:
        if '-plate-' in name:
            im = Image.new('RGB', (1536, 1024), (46, 48, 52)); d = ImageDraw.Draw(im)
            d.rectangle([40, 40, 1496, 984], outline=(90, 92, 98), width=6)
        else:
            w, h = (1024, 1536) if 'portrait' in prompt else (1536, 1024) if 'landscape' in prompt else (1024, 1024)
            im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            d.rounded_rectangle([w * .2, h * .1, w * .8, h * .98], 60, fill=(120, 124, 130, 255))
        d.text((80, 80), name, fill=(235, 235, 235))
        im.save(p); have.add(name)
open(lst, 'w').write(''.join(n + '\n' for n in sorted(have)))
print(len(have), 'placeholders listed in remotion/public/art/.placeholders')
