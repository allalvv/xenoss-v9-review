#!/bin/sh
set -eu
k="$1"
test ! -e "jobs/check-$k"
python3 collect.py "$k"
harbor lint --json "tasks/$k" >"lint-final-$k.json"
cmp "lint-final-$k.json" "lint-$k.json"
harbor run --no-stream --max-retries 0 --dry-run -a oracle -p "tasks/$k" -o jobs --job-name "check-$k" > "dry-final-$k.txt"
harbor run --no-stream --max-retries 0 -a oracle -p "tasks/$k" -o jobs --job-name "check-$k" >"run-$k.txt" 2>&1 || { tail -20 "run-$k.txt"; exit 1; }
tail -14 "run-$k.txt"
