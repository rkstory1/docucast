#!/bin/bash
# waitfor.sh NN [minutes]: NN is the BATCH FILE number in art-src/b/ (01 for b/01.json), e.g.  bash art-src/waitfor.sh 01 20  . Exit 0 when complete, 1 on any error or timeout.
# Original text: waitfor.sh NN [minutes]: wait until every picture of batch NN is in ~/Downloads, art-src or old/; also stops when nothing new came for QUIET seconds (default 600: at night ChatGPT can take 9 minutes a picture)
cd "$(dirname "$0")"; [ -f "b/$1.json" ] || { echo "no art-src/b/$1.json: give the batch file number, for example 01"; exit 1; }
start=$(date +%s); end=$(( start + ${2:-45}*60 ))
while :; do m=$(python3 -c "
import json,os,glob;h=os.path.expanduser('~/Downloads/')
print(' '.join(n for p,n in json.load(open('b/$1.json')) if not os.path.exists(h+n) and not os.path.exists(n)))")
[ -z "$m" ] && { echo "batch $1 complete"; exit 0; }
now=$(date +%s); last=$(find . ~/Downloads -maxdepth 1 -name "px-*.png" -exec stat -f %m {} + 2>/dev/null | sort -n | tail -1); last=${last:-0}; [ "$last" -lt "$start" ] && last=$start
[ $((now - last)) -gt ${QUIET:-600} ] && { echo "nothing new for ${QUIET:-600} s, missing: $m"; exit 1; }
[ $now -gt $end ] && { echo "time up, missing: $m"; exit 1; }; sleep 12; done
