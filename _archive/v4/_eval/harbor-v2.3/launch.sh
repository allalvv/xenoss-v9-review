#!/bin/sh
set -eu
for k in h8c q6d p3j; do
  test -s "tasks/$k/solution/ballot.json"
  test ! -e "jobs/check-$k"
done
for k in h8c q6d p3j; do sh run.sh "$k" & done
wait
for k in h8c q6d p3j; do test -s "jobs/check-$k/result.json"; done
