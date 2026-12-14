#!/bin/bash
# import-art.sh: move finished ChatGPT images (px-*.png) from ~/Downloads into art-src/ and remotion/public/art/, then drop
# every name that now exists from remotion/public/art/.placeholders (prints how many stand-ins are left). Only names in this
# film's art-src/queue.json are taken, so two films made at the same time never take each other's pictures.
cd "$(dirname "$0")"
for f in ~/Downloads/px-[0-9]*.png; do
  [ -f "$f" ] || continue
  if [ ! -f art-src/queue.json ] || grep -qF "\"$(basename "$f")\"" art-src/queue.json; then mv "$f" art-src/; else echo "left in Downloads (not in this film's queue): $(basename "$f")"; fi
done
mkdir -p remotion/public/art
cp art-src/px-*.png remotion/public/art/ 2>/dev/null
P=remotion/public/art/.placeholders; touch $P
while read -r n; do [ -n "$n" ] && [ ! -f "art-src/$n" ] && echo "$n"; done < $P > $P.tmp; mv $P.tmp $P
echo "$(ls art-src/px-*.png 2>/dev/null | wc -l | tr -d ' ') images, $(wc -l < $P | tr -d ' ') placeholders left"
