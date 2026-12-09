#!/usr/bin/env bash
# Unit test for the D.3b attempt-05 card decision helpers.  The function text
# is extracted verbatim from run_d3b_prod_20261208a.sh; the extracted bytes are
# hashed into the capture.  A stub nvidia-smi supplies the card states.
set -uo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
WRAP=$ROOT/run_d3b_prod_20261208a.sh
STUBBIN=$ROOT/captures/bin
OUT=$ROOT/captures/card-helpers-test
mkdir -p "$OUT"
MIN_FREE_MIB=34816
CARD_WAIT=1
status() { :; }
FUNCS=$(awk '
  /^card_memory\(\)/       {p=1}
  /^card_pids\(\)/         {p=1}
  /^card_free\(\)/         {p=1}
  /^card_mode\(\)/         {p=1}
  /^card_co_tenants\(\)/   {p=1}
  p {print}
  p && /^}/ {p=0; print ""}
' "$WRAP")
printf '%s\n' "$FUNCS" > "$OUT/extracted-functions.sh"
eval "$FUNCS"
printf 'extracted_functions_sha256=%s\n' "$(sha256sum "$OUT/extracted-functions.sh" | cut -d' ' -f1)" | tee "$OUT/hashes.txt"

fail=0
check() {
  local got=$1 want=$2 label=$3
  if [ "$got" = "$want" ]; then
    printf 'PASS %-28s %s\n' "$label" "$got"
  else
    printf 'FAIL %-28s got=%s want=%s\n' "$label" "$got" "$want"
    fail=1
  fi
}
for scenario in A B C D; do
  export STUB_SCENARIO="$scenario"
  export PATH="$STUBBIN:$PATH"
  case "$scenario" in
    A) check "$(card_mode 2)" empty "A/card2_mode"; check "$(card_mode 0)" wait "A/card0_mode";
       check "$(card_free 2 && echo yes || echo no)" yes "A/card2_free";;
    B) check "$(card_mode 0)" shared "B/card0_mode"; check "$(card_mode 3)" wait "B/card3_mode";
       check "$(card_mode 6)" shared "B/card6_mode"; check "$(card_co_tenants 0)" "1 3371" "B/card0_cotenants";;
    C) check "$(card_mode 0)" wait "C/card0_mode"; check "$(card_mode 7)" wait "C/card7_mode";;
    D) check "$(card_mode 0)" shared "D/card0_mode"; check "$(card_mode 1)" wait "D/card1_mode";
       check "$(card_free 0 && echo yes || echo no)" no "D/card0_free";;
  esac
done
printf 'RESULT %s\n' "$([ "$fail" = 0 ] && echo PASS || echo FAIL)" | tee "$OUT/result.txt"
exit "$fail"
