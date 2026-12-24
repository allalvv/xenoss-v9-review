#!/bin/sh
set -eu
cd "$(dirname "$0")"
case "$1" in bridge|tasks) phase=$1 ;; *) exit 2 ;; esac
shift
for key in "$@"; do
  case "$key" in p3z|j6d|q8m) ;; *) exit 2 ;; esac
  name="$phase-$key"
  task="$phase/$key"
  test ! -e "jobs/$name"
  test -s "$task/solution/ballot.json"
  harbor lint --json "$task" > "lint-$name.json"
  harbor run --dry-run --no-stream -a oracle -p "$task" -o jobs --job-name "$name" > "dry-$name.txt"
  harbor run --no-stream -a oracle -p "$task" -o jobs --job-name "$name" > "run-$name.txt" 2>&1 || { tail -20 "run-$name.txt"; exit 1; }
  cat jobs/"$name"/result.json
  cmp "$task/solution/ballot.json" jobs/"$name"/"$key"__*/artifacts/app/output/ballot.json
  grep -qx 1 jobs/"$name"/"$key"__*/verifier/reward.txt
done
