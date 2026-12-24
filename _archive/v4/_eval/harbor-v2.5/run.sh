#!/bin/sh
set -e
for key in "$@"; do
  test -s "tasks/$key/solution/ballot.json"
  harbor lint --json "tasks/$key" > "lint-$key.json"
  harbor run --no-stream --max-retries 0 --dry-run -a oracle -p "tasks/$key" -o jobs --job-name "check-$key" > "dry-$key.txt"
  harbor run --no-stream --max-retries 0 -a oracle -p "tasks/$key" -o jobs --job-name "check-$key" > "run-$key.txt" 2>&1 || { tail -30 "run-$key.txt"; exit 1; }
  tail -15 "run-$key.txt"
done
