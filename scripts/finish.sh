#!/bin/bash
# finish.sh [scale]: joins the rendered picture (remotion/out/video-2x.mp4 = 4K, or video-1x.mp4 with "1") with
# out/mix.wav and makes the 1080p and phone copies. Run in the video folder after render.mjs and mix.py.
# Files are named docucast-NNN-*.mp4 from the folder's number; VARIANT=marcus names them docucast-NNN-marcus-*.mp4 (a second
# voice or cut of the same film, so the first one's files stay). Also makes -phone-small.mp4 under 30 MB, the size
# SendUserFile takes, to watch on a phone.
set -e
S=${1:-2}; N=$(basename "$PWD" | cut -d- -f1); [ "$N" = hindi ] && N=$(basename "$(dirname "$PWD")" | cut -d- -f1); P=out/docucast-$N${VARIANT:+-$VARIANT}
V=remotion/out/video-${S}x.mp4; A=out/mix.wav
# Peaks: the AAC encoder adds up to 1.3 dB to the mix's true peak (027's first file measured -0.2 dB). So the sound is encoded first with
# Apple's encoder, measured, and limited a little more until the encoded file peaks at -1 dB or lower. out/mix.wav itself is not changed.
AAC="aac -b:a 320k"; ffmpeg -v error -encoders 2>/dev/null | grep -q aac_at && AAC="aac_at -b:a 320k"
tp() { ffmpeg -nostats -i "$1" -vn -af loudnorm=print_format=summary -f null - 2>&1 | awk '/Input True Peak/{print $4}'; }
M=out/mix.m4a; ffmpeg -v error -y -i $A -c:a $AAC $M; TP=$(tp $M)
for L in 0.80 0.74 0.68 0.62; do python3 -c "import sys; sys.exit(0 if float('$TP') > -1.0 else 1)" || break
  ffmpeg -v error -y -i $A -af "aresample=192000,alimiter=limit=$L:attack=3:release=80:level=false,aresample=48000" -c:a $AAC $M; TP=$(tp $M); done
echo "sound: true peak $TP dB in the file"
[ -f "$V" ] || { echo "no $V: run node render.mjs $S in remotion/ first"; exit 1; }
if [ "$S" = 2 ]; then
  ffmpeg -v error -y -i $V -i $M -map 0:v -map 1:a -c copy -movflags +faststart -shortest $P-4k.mp4
  # Only the 4K is the deliverable: stop here unless COPIES=1 asks for the 1080p and phone copies too
  if [ "${COPIES:-0}" != 1 ]; then echo "$P-4k.mp4 $(ffprobe -v error -show_entries format=duration -of csv=p=0 $P-4k.mp4)s $(du -h $P-4k.mp4 | cut -f1)"; exit 0; fi
  ffmpeg -v error -y -i $V -i $A -map 0:v -map 1:a -vf scale=1920:1080:flags=lanczos -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -shortest $P-1080p.mp4
else
  ffmpeg -v error -y -i $V -i $A -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart -shortest $P-1080p.mp4
fi
ffmpeg -v error -y -i $V -i $A -map 0:v -map 1:a -vf scale=1280:720:flags=lanczos -c:v libx264 -preset slow -crf 28 -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart -shortest $P-phone.mp4
if [ $(stat -f%z $P-phone.mp4) -lt 29000000 ]; then cp $P-phone.mp4 $P-phone-small.mp4; else
  L=$(mktemp -d)/pass; D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $V); BR=$(python3 -c "print(max(120, int(28e6 * 8 / $D / 1000) - 110))")
  ffmpeg -v error -y -i $P-phone.mp4 -c:v libx264 -b:v ${BR}k -pass 1 -passlogfile $L -an -f null /dev/null
  ffmpeg -v error -y -i $P-phone.mp4 -c:v libx264 -b:v ${BR}k -pass 2 -passlogfile $L -c:a aac -b:a 96k -movflags +faststart $P-phone-small.mp4
fi
for f in $P-*.mp4; do echo "$f $(ffprobe -v error -select_streams v -show_entries stream=width,height -of csv=p=0 $f) $(ffprobe -v error -show_entries format=duration -of csv=p=0 $f)s $(du -h $f | cut -f1)"; done
