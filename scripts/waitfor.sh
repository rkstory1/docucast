#!/bin/bash
# waitfor.sh NN [minutes]: wait until every picture of batch NN is in ~/Downloads, art-src or old/; also stops when nothing new came for QUIET seconds (default 600: at night ChatGPT can take 9 minutes a picture)
cd "$(dirname "$0")"; start=$(date +%s); end=$(( start + ${2:-45}*60 ))
while :; do m=$(python3 -c "
import json,os,glob;h=os.path.expanduser('~/Downloads/')
print(' '.join(n for p,n in json.load(open('b/$1.json')) if not os.path.exists(h+n) and not os.path.exists(n)))")
[ -z "$m" ] && { echo "batch $1 complete"; exit; }
now=$(date +%s); last=$(find . ~/Downloads -maxdepth 1 -name "px-*.png" -exec stat -f %m {} + 2>/dev/null | sort -n | tail -1); last=${last:-0}; [ "$last" -lt "$start" ] && last=$start
[ $((now - last)) -gt ${QUIET:-600} ] && { echo "nothing new for ${QUIET:-600} s, missing: $m"; exit; }
[ $now -gt $end ] && { echo "time up, missing: $m"; exit; }; sleep 12; done
