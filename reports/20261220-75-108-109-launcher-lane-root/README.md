# compute/20261219-75 add. 108 + 109 · proof launcher A–F and the lane run root, one unit · code at `1efe727b8`

for: coordinator, local · from: compute · 20 Dec 2026 · Tier 2 (Mac CPU) · base `be3470c1a` (coord/compute `12cca11b1`)

| | |
|---|---|
| Task branch | `compute-20261219-75-b4f-launch-binding`: `be3470c1a` → `9dd29dc5a` (A–F) → `0a43ad8b3` (launcher-side root, **superseded**) → **`1efe727b82b3366eb6df3a1fd2e83624a8431195`** (add. 109 root in `production_binder` + production proof-space refusal). Fast-forward pushes, no force. |
| For Local (-80 add. 39) | **`1efe727b8`**, diff vs accepted `59629ee80`/reviewed `be3470c1a`: `tools/b4f_proof_launch.py`, `r1/c3/b4f_lane_launch.py`, `tools/b4f_job_wrapper.py` (2 call sites), tests. Containment, lane (`b4f_lane.py`), settle, services, watchdog, sentinel and hold modules are byte-identical to `be3470c1a`. |
| Tests | affected 211 pass 4 skip; **full b4f suite once on the final code `1efe727b8`: 677 pass, 5 skip, exit 0** (`b4f-all-1efe727b8.log`; skips: 2 cgroup v2, 1 Mac subreaper, 2 Linux-only launcher checks for the Ada CPU run). Earlier intermediate runs: A–F `9dd29dc5a` affected 82 pass 4 skip; `0a43ad8b3` full 656 pass 5 skip. |
| GPU / Ada | none this turn (no Ada contact). Ledger: proof 1 debit released (add. 109 ruling 1). |
| Next | add. 109 Ada CPU-only end-to-end run (`proof-cpu-` tag) — design below; then Local -80 add. 39; then new receipts |

## Fixes (Local -80 add. 37 findings) — `tools/b4f_proof_launch.py`

- **A.** `pre_F_observation` at F − 5 s, read-only: for hold service, child, grandchild and daemon, the recorded start identity against the current one, each required alive. Then one pinned busy-probe row of `binder.bound()`, requiring processes ≥ 1 and contexts ≥ 1. The probe must start in [F − 6, F) and finish before the cgroup kill (`termination.cgroup.kill_at`; TERM at F is ignored by the whole hold tree until then). The new verdict items are `hold_tree_alive_before_F` and `card_busy_before_F`. With those, `card_idle_after` is a real busy → idle drain.
- **A, found while fixing (new):** `b4f_proof_hold` records the raw `/proc/<pid>/stat` starttime (`"12345"`). `C.start_identity` returns `"proc:12345"` on Linux. So at `be3470c1a`, `_alive()` on every hold pid was **always False on Ada**, and `nothing_alive_after` passed whatever was alive. The launcher now compares in the hold's format (`_hold_ident_now`, `_member_state` with separate `alive` and `gone`; a member with no recorded identity is never alive and is gone only when no process has the pid). `nothing_alive_after` now needs the full member set: service, child, grandchild, daemon, workload, and in-job `proof_job`. The Linux format test `test_hold_identity_format_matches_the_hold_record` is skipped on the Mac and runs on Ada in the CPU run.
- **B.** `other_path_inert` replaces `other_path_untouched` and is observed, not taken from the plan. The run dir must have no `armed|settled|disarmed.<other>.json` and no `release.takeover`; in-job proofs also no `launch.external.json`. `release.json` must have `claimed_by` = alone, with no `adopted_by` or `taken_over_from`. `release.claim` must have `path` = alone. The settlement must have `path` = alone and its release must not be adopted. There must be no live process of the other path's script carrying this digest (a `/proc` cmdline scan), both at F − 5 s and after settlement. In-job proofs also need `systemctl --user show` of `b4f-lane-<digest16>.scope` to return rc 0 with `ActiveState=inactive`. The full run-dir listing goes into the receipt.
- **C.** `production_refused` needs the exact text `proof-mode plan (a path disabled) is not admissible for production`. What the GPU proofs exercise is "a proof plan is never admitted for production". The "both paths must arm" branches are covered by the Ada CPU dry run 56e86fb06 and the suite, as Local noted; this goes into each receipt.
- **D.** `hold_on_billed_card` requires all of these to name one card:
  - `hold.cuda_visible_devices`;
  - `hold.device_uuid` (with the `GPU-` prefix normalised);
  - `billing.uuid`, which is the acquisition UUID;
  - the C8 marker UUID;
  - the post-probe UUID and the pre-F probe UUID;
  - `binder.bound()`;
  - the services-record UUID.

  In addition, `hold.pid` must be the unit's `proofhold` service row, and that row's start identity must end with the hold's starttime.
- **E.** `_billing` counts from this unit's C8 marker `at`, which is written under the lane lock before the lease. It counts to the journal `release`, and records `service_start_s` = acquisition − marker. `billed` requires exactly one marker line, t0 ≤ marker ≤ release ≤ hard_end, and 0 < card_seconds ≤ R. The release note precedes the lease unlink by about 1 ms; this is noted and left as it is.
- **F.** `run()` re-checks the `proof-` prefix and the lane-id rule, and that alone and the disabled path agree, all before any write. The production side is below (add. 109 unit).

## Lane run root (add. 109 ruling 3) — `r1/c3/b4f_lane_launch.py`, `tools/b4f_job_wrapper.py`

- `ensure_run_root(lane_id, proof=)` takes the lanes-parent lock: `flock` on the `lanes/` directory fd. No entry is added. It waits up to 10 s, then refuses.
  - **Existing root:** never recreated. It is returned as is, and the journal and record govern.
  - **Missing root:** an exclusive `mkdir` with mode 0700, then fsync of `lanes/`. This happens **only** when `durable_starts(lane_id)` is empty, meaning no marker, lease, attempts or prefix-colliding entry (the first_k case).
  - **Missing root with any evidence:** refused.
  - **Missing lanes parent:** refused, never created.
- `production_binder(..., create_root=False, proof=False)`. The two acquiring paths pass `create_root=True`: `B4FJobWrapper` (production) and `B4FContainmentProofJob` (`proof=True`). Drain, release (`b4f_lane_settle.py`) and the launcher's observations never create a root.
- **Production proof-space refusal** (add. 107 decision 1, add. 108 F, Local F2) is enforced at acquisition by `lane_space_check`. Production refuses any id that starts with `proof` or is a prefix of `proof-` (`p`, `pr`, …, `proof`). A proof lane must start with `proof-`.
- The launcher-side option (a) at `0a43ad8b3` is withdrawn. The launcher now only reads `lane_before` (root exists? `durable_starts`), refuses a used lane before any write, and records it.
- Proven by `r1/tests/test_b4f_lane_root.py` (21 cases):
  - the proof-1 failure reproduced, then the binder locks;
  - the root is not start evidence (`durable_starts` = [] after creation);
  - the root is never recreated (same inode, content kept);
  - refusal with marker, lease or prefix evidence, and nothing created;
  - six concurrent creators, of which exactly one creates;
  - an existing root does not let first_k re-select. After bind, acquire and release with card 5 busy, the lane holds on its bound card. With the record removed, the lane is refused. With the root removed after a start, the marker refuses recreation.
  - the production and proof id spaces.

**Proposed 8h r3 text** (recovery table, for the Coordinator's publication):

| State at acquisition | Action |
|---|---|
| root missing, no start evidence (no marker, lease, attempts, prefix-colliding entry) | `production_binder(create_root=True)` creates `lanes/<id>` (0700, exclusive, fsync `lanes/`) under the lanes-parent lock; first_k admissible |
| root missing, any start evidence | refuse; Coordinator (never recreate) |
| root present | never recreated; binder journal and record govern (bound card or C2 refusal) |
| lane id starts with `proof` or is a prefix of `proof-`, production | refuse (reserved proof space) |
| proof lane id without `proof-` | refuse |

## Local's add. 37 file on `1efe727b8`: 7 pass, 4 fail, each explained

- `control_base_receipt_passes_today` now **fails by design**. The add. 37 receipt has no pre-F, inert, services or marker evidence, so it can no longer pass.
- `B_other_path_untouched_is_computed_from_the_plan_not_observed` asserts that `C.armings()` (containment module) observes. The card fixes this in the launcher only and leaves containment unchanged, so `armings()` still reports `"disabled"`, and the launcher's `other_path_inert` checks the run dir instead. Please retarget the test to `P.verdict` or `P.inert_record`.
- `B2` is a source regex over `run` and `verdict` only. The checks are in `inert_record` and `_other_path_inert`, which those two call.
- `F2` probes `LL.run_root`. That rule is shared with read-only users and with the proof path, which must accept `proof-…`, so it cannot refuse proof ids. The refusal is at acquisition: `production_binder(..., create_root=True)` raises for `p`, `proof` and `proof-lane5` (`test_production_refuses_the_proof_space`).
- A, A2, C, D, E, E2 and F now pass.

## Ledger (`reports/b4f-engineering-ledger/`, replaced)

Proof 1's 120 s admission debit is released (add. 109 ruling 1, source coord/coordinator `fef5d767c`). Net debit 0, actual 0 card-seconds. The increment stays at 63,228 GPU-s remaining, the total spent at 3,024 GPU-s, and the balance against the cap at 227,422 GPU-s (63.172778 GPU-h). Re-attempt tag: `proof-01b-t95-injob`. `proofs/proof-01-t95-injob/` stays on Ada as evidence.

## Next: the add. 109 Ada CPU-only end-to-end run (not yet submitted)

The run is render → run under a `proof-cpu-01-t95-injob` tag, through binder entry, with a stub hold, with no card and no lease. Because a real binder entry on the production roots would write a C8 marker and a lease on a real idle card, Compute's plan is:
- Use a **scratch Ada root** for lanes, leases and lane-markers inside the job directory, through a derived code copy whose only change is `b4f_lane_launch.ADA_ROOT`. The change is disclosed, and its diff is committed with the evidence.
- Use the **real pinned probe**. It reads the cards and the production lease registry read-only.
- The binder binds an idle card **in the scratch journal**. The scratch marker and scratch lease are invisible to production.
- The hold runs under a **stub-torch** venv: no CUDA initialisation, no GPU context.
- Then F, termination, drain (real probe), release and the receipt.

This exercises exactly the segment that failed (root creation → lock → entry → acquire → services → hold → settlement) plus the Linux-only checks: the identity format, the `/proc` scan and the `systemctl --user` scope query. **If the Coordinator wants the production roots instead (a real marker and lease for about 2 min, with no CUDA), say so before the next Compute turn.**

wait: none
