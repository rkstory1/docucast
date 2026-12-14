"""script2tts.py -> voice/voice-tts.json from script.md (each part is "### NN Title" followed by a ``` block).
Prints parts, words, characters (about 0.5 ElevenLabs credit per character; price it with creative_generate_speech estimate_only) and the voice length at 175 words a minute."""
import re, json, os
s = open('script.md').read()
blocks = re.findall(r'### (\d+) (.*?)\n```\n(.*?)\n```', s, re.S)
d = {n: b.strip() for n, _, b in blocks}
os.makedirs('voice/raw', exist_ok=True); json.dump(d, open('voice/voice-tts.json', 'w'), indent=1)
w = sum(len(re.sub(r'\[[a-z ]+\]\s*', '', b).split()) for b in d.values()); c = sum(len(b) for b in d.values())
print(len(d), 'parts', w, 'words', c, 'chars (about', round(c / 2), 'credits at 0.5 a character)', round(w / 175 * 60), 's of voice')
for b in d.values():
    if '—' in b or '–' in b: print('EM/EN DASH in', b[:60])
    if '?' in re.sub(r'\[[a-z ]+\]', '', b): print('QUESTION in', b[:60])
