# local/20261205-02 — C15 re-coverage spec for the corrected assembly (desk; Paper B T1 path)

The T1 node-spec fix (`compute/20261205-01`, branch `compute-20261205-01-t1-node-spec-fix`) changes `sweep2/t1_tasl/g5_assemble.py`. The independent
review (`docs/r1/reviews/T1_NODE_SPEC_FIX_REVIEW_20261205.md` on `review-20261205-01-t1-node-spec-fix` @ `8732b643`, "C15 re-coverage") found the
accepted C15 SPEC (`docs/r1/proposals/g5_p11_c15_20261203/`, sha256 `b18c552b…`, companion files at `fa155bef`) cannot be re-run unchanged: its diff
check against `247a59b7` fails, its guard STOPs when `R1-T1-LABELS-UNSEAL` is present (signed 4 Dec), and `synthetic.py` uses raw-blob fixture digests.

Prepare a revised rehearsal SPEC (new directory; do not edit the accepted one) for the **synthetic lane only** (the metadata lane does not import
`g5_assemble`): canonical fixture digests; fixture git injected instead of wrapping `node_metric`; raw-digest negative controls for a main node and
the addendum node that must STOP before any seal open; base pin = the published fix (leave a placeholder until it merges); row guard accepts the signed
train/dev row and still refuses a T1 test row; outputs, manifest and reviewer checklist; and a one-paragraph author confirmation text that names the
revised SPEC and also confirms the two changed pins (executable-diff base, C15 candidate-code manifest). Independent tier-E review of the spec. No
sealed read. The coordinator sends the author one confirmation covering both.
