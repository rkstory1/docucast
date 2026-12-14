"""timeline.py -> remotion/src/timeline.json from the real voice. Parts back to back with a short gap (fast pace,
like the reference); a longer breath where a new act starts. Only parts whose voice exists are included."""
import json, os, subprocess
INTRO, GAP, TAIL = 0.25, 0.25, 20.0   # TAIL: 3 s for a look test, about 20 s when there is an end screen
# BREATH: key = the part the longer pause follows. Set it for every video: 0.4 to 0.5 s where a beat ends, about
# 0.9 s where a chapter starts, 2.6 s where a chapter card plays (music only, kit.ts chapter()), and about 6 s after
# the hook's last part: that is the title sting, music only. 023 (13 min, 7 chapters):
# BREATH = {1: .45, 2: .45, 4: .5, 5: .45, 7: .45, 8: 6.2, 11: .4, 14: 2.6, 20: 2.6, 27: 2.6, ...} and TAIL = 20.
# seconds of rest after a part: .35 to .5 where a beat ends, 2.1 where a chapter card plays (no title sting since Dec 12).
# These are an example: rewrite them for this script (see references/example-film/timeline.py; for a one-line edit use python replace, not sed)
BREATH = {2: .45, 4: .4, 7: .5}
def dur(f): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout)
parts, t, n = [], INTRO, 1
while os.path.exists(f'voice/{n:02d}.json'):
    d = dur(f'voice/{n:02d}.mp3'); ws = json.load(open(f'voice/{n:02d}.json'))
    parts.append({'n': n, 'start': round(t, 3), 'dur': round(d, 3),
                  'words': [{'w': w['text'].strip(' ,.!:;"').lower(), 's': round(t + w['start'], 3), 'e': round(t + w['end'], 3)} for w in ws]})
    t += d + BREATH.get(n, GAP); n += 1
end = t - BREATH.get(n - 1, GAP) + TAIL
json.dump({'fps': 30, 'end': round(end, 3), 'parts': parts}, open('remotion/src/timeline.json', 'w'))
print('end', round(end, 1), 's =', f'{int(end // 60)}:{int(end % 60):02d}')
for p in parts: print(p['n'], f"{p['start']:.2f}", round(p['dur'], 1), ' '.join(f"{w['w']}@{w['s']:.2f}" for w in p['words']))
