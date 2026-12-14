"""fetch-voice.py: download every finished ElevenLabs take into voice/orig/NN.mp3.
voice/sessions.txt: two header lines (flow id, voice), then one line per part: "NN <session id> <credits>"
(the session id is in creative_generate_speech's result). Save creative_get_flow_run_status results as JSON files
(a large result is written to a tool-results file by itself) and pass them here; each media url carries its session id:
.../content_generation/<session>/<generation>/content.mp3. Uses curl: Python's urllib fails SSL on some Macs.
Usage: python3 fetch-voice.py status1.json [status2.json ...]
   or: python3 fetch-voice.py URL [URL ...]   (the signed mp3 urls copied from the status result)"""
import json, sys, os, subprocess
S = {l.split()[1]: l.split()[0] for l in open('voice/sessions.txt').read().splitlines()[2:] if len(l.split()) >= 2}
os.makedirs('voice/orig', exist_ok=True)
got = set()
for f in sys.argv[1:]:
    d = {'media': [{'url': f}]} if f.startswith('http') else json.load(open(f))
    for m in d.get('media', []) + [{'url': g.get('content_url') or ''} for g in d.get('generations', [])]:   # generations: the format since Dec 12
        if '/content_generation/' not in m.get('url', ''): continue
        sid = m['url'].split('/content_generation/')[1].split('/')[0]
        if sid not in S or S[sid] in got: continue
        out = f"voice/orig/{S[sid]}.mp3"
        subprocess.run(['curl', '-sfL', '-o', out, m['url']], check=True); got.add(S[sid]); print(S[sid], os.path.getsize(out))
miss = sorted(set(S.values()) - got - {f[:2] for f in os.listdir('voice/orig')})
print(len(got), 'downloaded;', 'still missing: ' + ' '.join(miss) if miss else 'all parts in voice/orig')
