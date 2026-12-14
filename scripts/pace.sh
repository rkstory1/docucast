#!/bin/bash
# pace.sh [tempo]: the reference pace (182 to 190 words a minute). Run in the video folder. Parallax uses 1.04.
# voice/orig/NN.mp3 (the untouched ElevenLabs takes) -> voice/NN.mp3: lead-in silence cut, every pause over 0.30 s
# shortened to 0.30 s, then the whole part 3% faster (pitch kept). Prints the words a minute of every part.
set -e
TEMPO=${1:-1.03}
for f in voice/orig/[0-9][0-9].mp3; do
  n=$(basename $f)
  ffmpeg -v error -y -i $f -af "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03,silenceremove=stop_periods=-1:stop_duration=${PAUSE:-0.30}:stop_threshold=-42dB,atempo=$TEMPO,apad=pad_dur=0.05" -c:a libmp3lame -b:a 192k voice/$n
done
python3 - <<'PY'
import json, re, subprocess, glob, os
tts = json.load(open('voice/voice-tts.json')); tw = td = 0
for f in sorted(glob.glob('voice/[0-9][0-9].mp3')):
    k = os.path.basename(f)[:2]; d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout)
    w = len(re.sub(r'\[[a-z ]+\]\s*', '', tts.get(k, '')).split()); tw += w; td += d
    print(k, f'{d:5.1f} s', w, 'words', round(w / d * 60), 'wpm')
print('total', round(td), 's', tw, 'words', round(tw / td * 60), 'wpm (target 182 to 190)')
PY
