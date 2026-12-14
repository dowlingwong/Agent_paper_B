# local/20261214-01 + compute — budget-pilot seed block ruling (coordinator, 14 Dec ~05:15, under R1-B-BUDGET-PILOT-COSTING)
Inputs: Local STOP c99fa0d8 (reports/20261214-18-exclusions.md; review 0b928420 ACCEPT), Compute -13 part 1 39986c1f (88 descriptors, 83 distinct
intervals). Ruling:
1. **Instance roots: one distinct seed per (task, start) = 56 distinct integers 6901–6956**, assigned in a fixed, documented order (task order as in
   design v1.1 24dea8d2, then start index). This replaces Compute's 6901–6908 × 7 (which trips the runner's uniqueness check). Not the raw
   `e1b_collect._instance_seed` formula (collides with paperC registry `e1b_instances` [100, 997)). Fix the declaration wording ("a fresh reserved
   block 6901–6956", not "sampled under the D.3 start generator") — Writer card follows once the block is frozen.
2. **Audit and verify ranges:** Local + Compute jointly propose ranges that (a) are what the reviewed generator actually emits for these 56 roots,
   (b) meet 0 of the 83 reserved intervals and each other, (c) are recorded as exact draws after the complete checks. One table; I accept or replace.
3. Compute: re-run the reserved-interval check on 6901–6956 and the final audit/verify ranges; Local: run the unchanged runner's uniqueness /
   collision checks on the full 56-root map (synthetic sentinel, no real roster launch).
4. Scheduler admission and manifest serialization: Local proposes the default it recommends (one paragraph each, with the code location), and
   I settle them in the same reply. No reservation is written to a registry until I accept the table; no pilot, lease or launch.

## 14 Dec ~05:45 — coordinator ACCEPTS the table and both defaults (subject to Compute's independent recheck)
Proposal local-20261214-01-seed-block @ a1dc0241 (PROPOSAL.md fbce5f74; review 07fa0268 ACCEPT, synthetic only):
- Instance [6901, 6957): seed = 6901 + 8t + i (t = task index in d3_analysis.NODES order per 24dea8d2, i = start), randomized execution order kept.
- Audit generator bounds [100000000, 200000000); verification [300000010, 400000801). Only exact draws are registered; never redraw on collision.
- Admission: as proposed — reviewed scheduler revision at r1/batch/monitor.py run_once/main; under the sole writer lock reconcile usage/classifications
  before releasing charges; replay budget_pilot_policy.admit before every intent (incl. retry) and check_close before closure; worst-case reservations,
  per-arm limits, shared GPU-h ceiling, ≤ 1 whole-root infra retry per root and ≤ 4 across the pilot (incl. pending); freeze on missing information;
  dispatch disabled until reviewed, re-pinned, tested and authorized.
- Serialization: separate pre-signature projection at r1/batch/policy.py manifest_digest for stage_manifest_sha256 as proposed.
Next: Compute -13 independently rechecks the three bounds vs 10cd3108 + updates and supplies reviewed prior D26 draws, later Paper C and pending
coverage. Then Local checks exact draws privately and Compute cross-checks; Writer revises the declaration wording ("a fresh reserved block 6901–6956").
Nothing is reserved in a registry until both checks PASS; no pilot, lease or launch.

## 14 Dec ~06:15 — Compute recheck PASS at the interval level (f7aa9859): 0 of 83, pairwise disjoint; Paper C registries unchanged
Open: D26 actual manager_seed streams (external harness; not in the pinned checkout) and later Paper C reservations beyond the two committed
registries. Ruling: both become LAUNCH-TIME checks — the pilot enumerates its actual D26 values and the Paper C registries at launch and STOPs on any
collision with Local's exact map (no redraw). Local may now do the private exact-draw check of the 56-root map with the real start hashes and master
(no registration, no launch); Compute then cross-checks. The Ada half of compute -13 (deployment, isolation, charge, cost ≤ the pilot cap, device replay)
proceeds in parallel.

## 14 Dec ~06:45 — exact-draw STOP disposition (coordinator): authorize the fixed deterministic first-disjoint nonce rule, pre-assignment
Report 7e4eb6b6 (33 of 26,880 proposer draws hit existing reservations; review aa486cc7 ACCEPT for STOP). These are seed values, not outcomes: a
pre-specified deterministic rule does not create selection. Ruling: use the runner's fixed deterministic first-disjoint nonce rule at 4bc8c502d with
the SAME private master, applied before any assignment is frozen; record the master hash, the nonce rule, every nonce used (per root/position) and the
resulting map hash; no other search, no new master. Conditions: (1) independent review of the rule application + the full collision check (all
26,880 proposer positions, audits, verification, instances) before freezing; (2) Compute -13 independently re-checks the frozen map read-only;
(3) any collision at launch time (actual D26 streams, later Paper C) remains a STOP — no further nonce step. Writer: the declaration states the rule.
Private values stay private (map hash only in published records).
