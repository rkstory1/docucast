#!/bin/bash
# render4k.sh: renders the 4K in 100 s segments (skips ones already done), then joins them as out/video-2x.mp4.
# Delete out/seg/sNN.mp4 to re-render one segment after a fix.
cd "$(dirname "$0")"; mkdir -p out/seg
END=$(python3 -c "import json,math;print(math.ceil(json.load(open('src/timeline.json'))['end']*30)/30)")
i=0; a=0
while python3 -c "import sys;sys.exit(0 if $a < $END else 1)"; do
  b=$(python3 -c "print(min($a+100,$END))"); n=$(printf "s%02d" $i)
  if [ ! -f out/seg/$n.mp4 ]; then
    echo "$(date +%H:%M) segment $n $a-$b"
    GL=${GL:-angle} CONC=${CONC:-6} node render.mjs 2 $a $b seg/$n.tmp >out/seg/$n.log 2>&1 && mv out/seg/$n.tmp.mp4 out/seg/$n.mp4 || { echo "FAILED $n"; exit 1; }
  fi
  i=$((i+1)); a=$b
done
ls out/seg/s*.mp4 | sed "s/^out\/seg\//file '/;s/$/'/" > out/seg/list.txt
ffmpeg -v error -y -f concat -safe 0 -i out/seg/list.txt -c copy out/video-2x.mp4 && echo "$(date +%H:%M) joined out/video-2x.mp4"
