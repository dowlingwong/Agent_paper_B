#!/bin/bash
# Test the installed scoped attempt-02 rule on Ada against the 417 grid job tuples.
# PASS means exactly the seven R1-P4-PHASE2-RETRY-A cells are accepted.
set -u
R=${1:-/data1/zli538/paperb_p4_phase2_20261206}
BLOCK=$(sed -n '/case "\$FOLD|\$VAR|\$ARM|\$RATE|\$SEED" in/,/^        esac$/p' "$R/run-grid.sh")
[ -n "$BLOCK" ] || { echo "BLOCK NOT FOUND"; exit 1; }
accept=(); reject=()
while IFS=$'\t' read -r FOLD VAR ARM RATE SEED; do
  [ -n "$FOLD" ] || continue
  TAG="$FOLD:$VAR:$ARM:$RATE:$SEED"; ATTEMPT=01; STOPPED=0
  stop(){ STOPPED=1; }
  eval "$BLOCK"
  if [ "$ATTEMPT" = 02 ]; then accept+=("$FOLD|$VAR|$ARM|$RATE|$SEED"); else reject+=("$FOLD|$VAR|$ARM|$RATE|$SEED"); fi
  unset -f stop
done < <(cat "$R"/run/jobs.*)
printf "ACCEPT_%d\n" "${#accept[@]}"; printf "%s\n" "${accept[@]}" | sort
echo "REJECT_count ${#reject[@]}"
printf "%s\n" "full|pooled|kev-4b|1e-05|1" "full|pooled|kev-4b|1e-05|2" "full|pooled|kev-4b|3e-05|0" "full|pooled|kev-4b|3e-05|1" "full|pooled|kev-4b|3e-05|2" "full|pooled|kev-4b|0.0001|0" "full|pooled|kev-4b|0.0001|1" | sort > /tmp/expected.txt
printf "%s\n" "${accept[@]}" | sort > /tmp/accepted.txt
if diff -q /tmp/expected.txt /tmp/accepted.txt; then echo "SCOPE TEST PASS: exactly the seven ratified cells"; else echo "SCOPE TEST FAIL"; diff -u /tmp/expected.txt /tmp/accepted.txt; fi
