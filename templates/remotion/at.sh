#!/bin/bash
# ./at.sh <name> <cols> t1 t2 ... : stills of the Video at the given seconds, half size, tiled into out/sheets/<name>.jpg in the order given
name=$1; cols=$2; shift 2
dir=out/sheets/_$name; rm -rf $dir; mkdir -p $dir out/sheets
ts=$(for t in "$@"; do printf '%07.2f ' $t; done)
node stills.mjs Video 0.5 $dir $ts 2>&1 | grep -v "^$" | tail -4
n=$(ls $dir/*.jpg | wc -l); rows=$(( (n + cols - 1) / cols ))
ffmpeg -v error -y -pattern_type glob -i "$dir/*.jpg" -vf "scale=640:360,tile=${cols}x${rows}:padding=4" -frames:v 1 -q:v 3 out/sheets/$name.jpg && echo "sheet out/sheets/$name.jpg $n frames"
