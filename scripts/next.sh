#!/bin/bash
# next.sh: bring in the finished batch (b/00.json), check it for writing, make its contact sheet, and set up the next one in b/00.json
cd "$(dirname "$0")/.."; date +%H:%M
L=$(python3 -c "import json;print(' '.join(n for p,n in json.load(open('art-src/b/00.json'))))")
bash import-art.sh | tail -1
(cd art-src && ~/.docucast/bin/ocr $L | grep -v '\[\]'; ../py contact.py out-$(date +%H%M).jpg $(echo $L | tr ' ' '\n' | cut -c4-6 | sed 's/^0*//'))
./py - $L <<'P'
import sys
import numpy as np
from PIL import Image
v = {}
for n in sys.argv[1:]:
    try: a = np.asarray(Image.open('art-src/' + n).convert('L').resize((24, 16)), float)
    except FileNotFoundError: print('MISSING', n); continue
    a = (a - a.mean()) / a.std()
    for m, b in v.items():
        if (a * b).mean() > .72: print('SAME PICTURE TWICE', m, n, round((a * b).mean(), 2))
    v[n] = a
P
cp "$(ls -t art-src/out-*.jpg | head -1)" art-src/latest.jpg; echo '[]' > art-src/b/00.json; ./py art-src/batches.py | head -2; if [ -f art-src/b/01.json ]; then cp art-src/b/01.json art-src/b/00.json; else echo "no batch left: every picture is made"; fi; ls -t art-src/out-*.jpg | head -1
