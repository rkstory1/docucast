#!/bin/bash
# waitfor.sh [minutes] [quiet-seconds]: wait until every image in art-src/queue.json exists (in ~/Downloads or art-src).
# Exit 0 when complete; exit 1 when nothing new came for QUIET seconds (default 900: ChatGPT can take 2.5 to 9 minutes an image),
# or when the time is up (default 120 minutes). Run it in the background and read its last line. Needs art-src/queue.json.
cd "$(dirname "$0")"; [ -f queue.json ] || { echo "no art-src/queue.json: run ./py art-src/prompts.py"; exit 1; }
start=$(date +%s); end=$(( start + ${1:-120}*60 )); quiet=${2:-${QUIET:-900}}
while :; do m=$(python3 -c "
import json,os;h=os.path.expanduser('~/Downloads/')
print(' '.join(n for p,n in json.load(open('queue.json')) if not os.path.exists(h+n) and not os.path.exists(n)))")
[ -z "$m" ] && { echo "complete"; exit 0; }
now=$(date +%s); last=$(find . ~/Downloads -maxdepth 1 -name "px-*.png" -exec stat -f %m {} + 2>/dev/null | sort -n | tail -1); last=${last:-0}; [ "$last" -lt "$start" ] && last=$start
[ $((now - last)) -gt $quiet ] && { echo "nothing new for $quiet s, missing: $m"; exit 1; }
[ $now -gt $end ] && { echo "time up, missing: $m"; exit 1; }; sleep 12; done
