#!/bin/sh
# Replay saved ballots into a separate directory, preserving the original jobs.
set -eu
cd "$(dirname "$0")"
out=$(mktemp -d "${TMPDIR:-/tmp}/v5-harbor.XXXXXXXX")
echo "Replay directory $out"
for key in p3z j6d q8m; do
  test -s "tasks/$key/solution/ballot.json"
  harbor lint --json "tasks/$key" > "$out/lint-$key.json"
  harbor run --dry-run --no-stream -a oracle -p "tasks/$key" -o "$out/jobs" --job-name "check-$key" > "$out/dry-$key.txt"
  harbor run --no-stream -a oracle -p "tasks/$key" -o "$out/jobs" --job-name "check-$key" > "$out/run-$key.txt" 2>&1
  tail -15 "$out/run-$key.txt"
done
