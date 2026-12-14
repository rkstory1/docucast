"""transcribe.py take*.mp3 -> raw/words-<take>.json (faster-whisper small.en, word timings, runs on this Mac)"""
import sys, json, subprocess
import numpy as np
from faster_whisper import WhisperModel
m = WhisperModel('small.en', device='cpu', compute_type='int8')
for f in sys.argv[1:]:
    a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
    segs, _ = m.transcribe(a, word_timestamps=True, beam_size=5)
    words = [{'text': w.word.strip(), 'start': round(w.start, 3), 'end': round(w.end, 3), 'type': 'word'} for s in segs for w in s.words]
    json.dump(words, open(f.rsplit('.', 1)[0] + '.json', 'w'))
    print('##', f, len(words), 'words'); print(' '.join(w['text'] for w in words))
