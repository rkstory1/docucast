"""batches.py: split the queue into ChatGPT chats. Writes art-src/b/NN.json (prompts of one chat) and prints which face crops
(art-src/ref-*.jpg) to attach. Batch 00 makes the anchor faces. Usage: ./py art-src/batches.py"""
import json, os, re
D = os.path.dirname(os.path.abspath(__file__)); os.makedirs(D + '/b', exist_ok=True)
q = json.load(open(D + '/queue.json')); P = {n: p for p, n in q}
R0 = D + '/b/00.json'
RUN = {n for p, n in json.load(open(R0))} if os.path.exists(R0) else set()   # the batch that is running now
# one line per reference face: (the crop art-src/ref-<name>.jpg, the words the prompts use for it). Rewrite for this film (example: references/example-film/batches.py)
R = [('boy', 'attached picture of the boy'), ('young', 'attached picture of the young man'), ('older', 'attached picture of the older man')]
todo = [(p, n) for p, n in q if n not in RUN and not os.path.exists(f'{D}/{n}') and not os.path.exists(os.path.expanduser('~/Downloads/') + n)]


def refs(p): return {k for k, t in R if t in p}
out, cur, cr = [], [], set()
free = [[p, n] for p, n in todo if not refs(p) and 'SAME' not in p]   # scenes without our people get a chat of their own with no faces attached
todo = [x for x in todo if [x[0], x[1]] not in free]
while free: out.append((free[:16], set())); free = free[16:]
for p, n in todo:
    r = cr | refs(p)
    if cur and (len(cur) >= 6 or len(r) > 4): out.append((cur, cr)); cur, r = [], refs(p)
    cur.append([p, n]); cr = r
if cur: out.append((cur, cr))
for f in os.listdir(D + '/b'):
    if f != '00.json': os.remove(f'{D}/b/{f}')
for i, (c, r) in enumerate(out, 1):
    json.dump(c, open(f'{D}/b/{i:02d}.json', 'w')); print(f'{i:02d}', len(c), 'refs:', *sorted(r), '|', c[0][1], '..', c[-1][1])
