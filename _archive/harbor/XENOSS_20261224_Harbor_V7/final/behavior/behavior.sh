set -eu
mkdir -p jobs preflight
launch() {
 k=$1
 test ! -e "jobs/$k"
 harbor lint --json "tasks/$k" > "preflight/$k.json"
 grep -qx '\[\]' "preflight/$k.json"
 harbor run --no-stream -a oracle -p "tasks/$k" --dry-run -r 0 > "preflight/$k.txt" 2>&1
 grep -q 'Dry run OK' "preflight/$k.txt"
 harbor run --no-stream -a oracle -p "tasks/$k" -r 0 -o jobs --job-name "$k" > "jobs/$k.log" 2>&1
 cat jobs/"$k"/"$k"__*/verifier/review.json
}
pids=""
for k in "$@"; do launch "$k" & pids="$pids $!"; done
rc=0
for pid in $pids;do wait "$pid" || rc=1;done
exit $rc
