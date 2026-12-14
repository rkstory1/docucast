#!/bin/bash
# ./sheet.sh <from s> <to s> <step s> <name> [cols] : stills of the Video at half size, tiled into out/sheets/<name>.jpg
a=$1; b=$2; st=$3; name=$4; cols=${5:-4}
dir=out/sheets/_$name; rm -rf $dir; mkdir -p $dir out/sheets
ts=$(python3 -c "
a,b,st=$a,$b,$st
t=a; o=[]
while t<b: o.append('%07.2f'%t); t+=st
print(' '.join(o))")
node stills.mjs Video 0.5 $dir $ts 2>&1 | grep -v "^$" | tail -5
n=$(ls $dir/*.jpg | wc -l); rows=$(( (n + cols - 1) / cols ))
ffmpeg -v error -y -pattern_type glob -i "$dir/*.jpg" -vf "scale=640:360,tile=${cols}x${rows}:padding=4" -frames:v 1 -q:v 3 out/sheets/$name.jpg && echo "sheet out/sheets/$name.jpg $n frames"
