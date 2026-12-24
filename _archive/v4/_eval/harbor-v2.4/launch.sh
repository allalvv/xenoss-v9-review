#!/bin/sh
set -eu
for k in u7m r9b c4x; do
  test -s "tasks/$k/solution/ballot.json"
  test ! -e "jobs/check-$k"
done
for k in u7m r9b c4x; do sh run.sh "$k" & done
wait
for k in u7m r9b c4x; do test -s "jobs/check-$k/result.json"; done
