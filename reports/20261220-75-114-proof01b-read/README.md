# compute/20261219-75 add. 114 · proof 1b read: PASS

Read-only read on Ada at 2026-12-20T12:48:38Z (one contact; spacing 3,160 s since the 1b submit, stamped).
Round 224691b9: phase `work`, round.json verified_link and live health.json link both equal the round link; health issues none.

## Job

- tmux `pbc-20261220-75-proof01b-754cabd2` (pane 451954), submitted 11:55:56Z; session gone at read; scope gone.
- `status` = pass, `rc` = 0. Template sha256 `754cabd2a947b7740aa8374f88073415c6109ffe5b9bc42fa2eccb20f324e714`
  (receipt proof-1b.txt), code `1efe727b8`, bundle `4f163556…` (node-local, manifest-checked by the runner).
- Host ucrtasl, kernel 5.15.0-151-generic. Path `in_job` alone; `external` disabled.

## Verdict (receipt.json, `pass: true`, 20/20 items true)

billed, card_busy_before_F, card_idle_after, cgroup_killed_empty, context_cleared, cuda_context_held, drain_by_F+15,
hold_on_billed_card, hold_tree_alive_before_F, lease_released, nothing_alive_after, other_path_inert,
production_refused, re_sessioned_orphan, release_by_F+18, settled_ok, settled_within_R, term_at_F, tree_gone_by_F+5,
workload_failure_survived.

- Add. 108 A: pre-F (F − 5 s) every hold member (hold_service, child, grandchild, daemon) alive with matching start
  identity; one pinned busy-probe row on the billed UUID: processes 1, contexts 1, leases 1, mapping verified
  (producer sha256 `3085c279…`).
- Add. 108 B: no `armed/settled/disarmed.external.json`, no `release.takeover`; external scope
  `b4f-lane-987c7775729b0712.scope` not-found, no external processes before F and after; `release.json`
  claimed_by `in_job`, no adopter; run dir holds only admitted, armed.in_job, cgroup.job, plan, release.claim,
  release.json, settled.in_job.
- Add. 108 C: production refusal reason "proof-mode plan (a path disabled) is not admissible for production".
- Add. 108 D: bound UUID = hold CUDA_VISIBLE_DEVICES = billing UUID = post-probe UUID =
  `GPU-3b36edea-1a09-a37e-aa42-8277c7319e77`.
- Post-probe: processes 0, contexts 0, leases 0; leases_left empty; all six tracked processes gone after settlement.
- Lane root created by the binder (lane_before: root absent, no durable starts).

## Billing and ledger (add. 108 E: from the C8 marker)

- marker_at 1797767758.031 → release_at 1797767859.296 (release_by containment_settlement):
  **101.265 card-s** (service start 7.848 s, billed). Launch → release 103.1 s, within R 120.
- Ledger: admission debit 120 s settled to actual 101.265 s (18.735 s released). Total charged 3,125.265 GPU-s
  (3,024 + 101.265); increment left 63,126.735 GPU-s of 63,228.

## Files

`proof__*` = `b4f/proofs/proof-01b-t95-injob/` (run/ and job/ flattened), `job__*` = the job directory,
`read_1b.sh` the read script, `read_1b.txt` its output before the archive, `evidence.tgz`
(sha256 `dba504808e32a5182f444a1e01e7bfecaac97ef7299eb35bd8e9d1a437ad0a61`) the full retained archive (job tmp excluded).
Only our own processes appear; nothing to redact.

## Next

Proof 2b (receipt proof-2b.txt, external alone, template `4ad82f05…`) is submitted in this same turn under the
add. 114 short-job rule, after re-reading round/health, a read-only idle-card probe and ≥ 5 min spacing.
3b–6b wait for Coordinator receipts after 1b and 2b evidence.
