#!/bin/bash
# compute/20261213-17 Part A: values-free symlink/receipt preflight (no stage_inputs, no partition).
set -u
echo "PART_A_START $(date -u +%FT%TZ)"
echo "HOST $(hostname) USER $(id -un)"
echo "MAIN $(git -C /work/dwong/c3_gate_read_20261212/checkout-40f1ad9f rev-parse HEAD 2>/dev/null || echo MISSING)"
echo "ORIGIN_MAIN $(git -C /work/dwong/c3_gate_read_20261212/checkout-40f1ad9f rev-parse origin/main 2>/dev/null || echo MISSING)"
echo
echo "== realpath / sha256 =="
check() {
  p="$1"
  if [ -e "$p" ]; then
    rp=$(realpath -e "$p" 2>/dev/null)
    if [ "$rp" = "$p" ]; then flag=OK; else flag=SYMLINKED; fi
    sha=$(sha256sum "$p" 2>/dev/null | cut -d' ' -f1)
    sz=$(stat -c %s "$p" 2>/dev/null)
    printf '%s\t%s\t%s\t%s\t%s\n' "$flag" "$p" "$rp" "$sha" "$sz"
  else
    printf 'MISSING\t%s\t-\t-\t-\n' "$p"
  fi
}
# six host receipts
for p in \
  /work/dwong/s2_release_20261123/release_sweep1_traindev/sweep1/traindev/RECEIPT.json \
  /work/dwong/s2_release_20261123/release_sweep1_traindev/sweep1/test/RECEIPT.json \
  /work/dwong/s2_release_20261122/release_sweep2_traindev_v2/sweep2/traindev/RECEIPT.json \
  /work/dwong/s2_release_20261122/release_sweep2_traindev_v2/sweep2/test/RECEIPT.json \
  /ceph/dwong/paperb_t1_release_20261206/release/g5/traindev/RECEIPT.json \
  /ceph/dwong/paperb_t1_release_20261206/release/g5/test/RECEIPT.json ; do check "$p"; done
echo
echo "== tables =="
for p in \
  /ceph/srv/dwong/paperb/b2-ab79b4ce-20261119T002306Z/table/proposals.jsonl \
  /ceph/srv/dwong/paperb/b2-ab79b4ce-20261119T002306Z/table/build.json \
  /work/dwong/s2_audit_20261122/table/proposals.jsonl \
  /work/dwong/s2_audit_20261122/table/build.json \
  /ceph/dwong/paperb_t1_release_20261206/table/proposals.jsonl \
  /ceph/dwong/paperb_t1_release_20261206/table/build.json ; do check "$p"; done
echo
echo "== predictions =="
for p in \
  /ceph/dwong/paperb_arms_frozen_20261208/artefacts/arms_t1_20261206/a3/A3/predictions.json \
  /ceph/dwong/paperb_arms_frozen_20261208/artefacts/a5-predict-only/A5/predictions.json ; do check "$p"; done
echo
echo "== planned attempt-02 checkout dir =="
P=/work/dwong/c3_gate_read_20261212/checkout-40f1ad9f-a2
PARENT=$(dirname "$P")
if [ -e "$P" ]; then
  rp=$(realpath -e "$P" 2>/dev/null); [ "$rp" = "$P" ] && flag=OK || flag=SYMLINKED
  printf '%s\t%s\t%s\n' "$flag" "$P" "$rp"
else
  printf 'ABSENT\t%s\tparent=%s\tparent_real=%s\n' "$P" "$PARENT" "$(realpath -e "$PARENT" 2>/dev/null || echo MISSING)"
fi
echo
echo "== attempt-1 scene =="
ls -l /work/dwong/c3_gate_read_20261212/checkout-40f1ad9f/ATTEMPT.json 2>/dev/null || echo "ATTEMPT1_MISSING"
sha256sum /work/dwong/c3_gate_read_20261212/checkout-40f1ad9f/ATTEMPT.json 2>/dev/null || true
ls -d /work/dwong/c3_gate_read_20261212/checkout-40f1ad9f/results/r1/evidence/d8_gate_step5 2>/dev/null || echo "STEP5_ABSENT"
ls -d /work/dwong/c3_gate_read_20261212/checkout-40f1ad9f/results/r1/evidence/d8_gate_step6 2>/dev/null || echo "STEP6_ABSENT"
echo "PART_A_END $(date -u +%FT%TZ)"
