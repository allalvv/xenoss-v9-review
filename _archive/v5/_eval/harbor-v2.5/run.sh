#!/bin/sh
set -eu
cd "$(dirname "$0")"
case "$1" in
  bridge) set -- bridge c8x z4t ;;
  tasks) test -f bridge-pass.json && python3 -B verify.py --bridge || exit 2
         set -- tasks p7b s2y j5k ;;
  *) exit 2 ;;
esac
phase=$1
shift
for key in "$@"; do
  test ! -e "jobs/$phase-$key"
  test -s "$phase/$key/solution/ballot.json"
  grep -q 'Dry run OK' "dry-$phase-$key.txt"
  grep -qx '\[\]' "lint-$phase-$key.json"
done
launch() {
  key=$1
  name="$phase-$key"
  task="$phase/$key"
  harbor run --no-stream -a oracle -p "$task" -o jobs --job-name "$name" > "run-$name.txt" 2>&1 || { tail -20 "run-$name.txt"; exit 1; }
  cmp "$task/solution/ballot.json" jobs/"$name"/"$key"__*/artifacts/app/output/ballot.json
  grep -qx 1 jobs/"$name"/"$key"__*/verifier/reward.txt
  echo "$name verified"
}
pids=""
for key in "$@"; do
  launch "$key" &
  pids="$pids $!"
done
status=0
for pid in $pids; do wait "$pid" || status=1; done
exit "$status"
