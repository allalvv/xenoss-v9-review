set -eu
mkdir -p jobs
launch() {
 k=$1
 case "$k" in z3e|r2m|p8u|b7d|k2s|h4a|d9x) ;; *) exit 2;; esac
 test ! -e "jobs/$k"
 cmp "ballots/$k.json" "tasks/$k/solution/ballot.json"
 harbor lint --json "tasks/$k" > "preflight/$k-final.json"
 grep -qx '\[\]' "preflight/$k-final.json"
 harbor run --no-stream -a oracle -p "tasks/$k" --dry-run -r 0 > "preflight/$k-final.txt" 2>&1
 grep -q 'Dry run OK' "preflight/$k-final.txt"
 harbor run --no-stream -a oracle -p "tasks/$k" -r 0 -o jobs --job-name "$k" > "jobs/$k.log" 2>&1 || { tail -14 "jobs/$k.log"; exit 1; }
 cmp "ballots/$k.json" jobs/"$k"/"$k"__*/artifacts/app/output/ballot.json
 grep -qx 1 jobs/"$k"/"$k"__*/verifier/reward.txt
 echo "$k verified"
}
pids=""
for k in "$@"; do launch "$k" & pids="$pids $!"; done
rc=0
for pid in $pids; do wait "$pid" || rc=1; done
exit $rc
