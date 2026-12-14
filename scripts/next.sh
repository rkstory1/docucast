#!/bin/bash
# next.sh [name ...]: after a batch of ChatGPT images: import them, run the machine checks (checkart.py), find the same picture
# twice, read every new image for stray writing (macOS Vision, if built) and make the contact sheet art-src/latest.jpg to LOOK AT.
# With no names it takes every name in queue.json that arrived since the last run (art-src/.checked).
cd "$(dirname "$0")"; date +%H:%M
bash import-art.sh | tail -2
touch art-src/.checked
L="$@"; [ -z "$L" ] && L=$(./py - <<'P'
import json, os
seen = set(open('art-src/.checked').read().split())
print(' '.join(n for p, n in json.load(open('art-src/queue.json')) if os.path.exists('art-src/' + n) and n not in seen))
P
)
[ -z "$L" ] && { echo "no new images"; exit 0; }
echo "new: $L"
./py art-src/checkart.py $L
[ -x ~/.docucast/bin/ocr ] && (cd art-src && ~/.docucast/bin/ocr $L | grep -v '\[\]' | sed 's/^/STRAY WRITING? /')
./py - $L <<'P'
import sys, site; site.addsitedir(site.getusersitepackages())
import numpy as np
from PIL import Image
v = {}
for n in sys.argv[1:]:
    try: a = np.asarray(Image.open('art-src/' + n).convert('RGBA').resize((24, 16)).convert('L'), float)
    except FileNotFoundError: print('MISSING', n); continue
    a = (a - a.mean()) / (a.std() + 1e-6)
    for m, b in v.items():
        if (a * b).mean() > .72: print('SAME PICTURE TWICE', m, n, round((a * b).mean(), 2))
    v[n] = a
P
OUT=art-src/latest.jpg; ./py art-src/sheet.py $OUT $(for n in $L; do echo ${n%.png}; done) > /dev/null && echo "contact sheet: $OUT  (look at it: hands, faces, text, light from the wrong side, cropped subjects)"
echo $L | tr ' ' '\n' >> art-src/.checked
