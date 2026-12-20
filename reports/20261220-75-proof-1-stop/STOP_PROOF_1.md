# STOP · compute/20261219-75 add. 107 · §4F GPU containment proof 1 of 8 FAILED before card acquisition

**Task** compute/20261219-75 add. 107 · **base** coord/compute `b4ecdff365fcc9c2458cfb7b96d8de98fdc98db8` · code `be3470c1a3782a9901d0d13bec15f10425e213b7` · bundle `acf19556…` · template `30a30255…` · receipt `coord/coordinator:reports/20261220-proof-receipts/proof-1.txt` (2cc2b1edb)

**Proof 2 was NOT submitted.** It goes through the same binder and would fail identically. Proofs 3–8 remain held. No retry. Under the receipt this is a STOP, and it goes to the owner through the Coordinator.

## Submission (receipt conditions checked at submit)

- round.json phase `work`; verified_link = recovery_link = the round link; health.json fresh (phase `work`, link equal, no issues, 13 s old); receipt 11 min old.
- Ada spacing: guard re-seeded to the supervisor's reconciliation contact (09:46Z), so the guard measured from the real last contact; submitted 314 s later.
- Journal: intent → submit → submitted. **Remote job `tmux pbc-20261220-75-proof01-30a30255`, pane pid 3702802, started 2026-12-20T09:51:32Z.** One attempt.
- Runner `proof.sh` = committed `proof01.sh` (sha256 `5f2292ef…`, checked on Ada before start). Code manifest re-verified by the runner.

## What happened (read 09:56:55Z, one contact, read-only)

| Step | Result |
|---|---|
| template re-verify, seal | sealed plan sha256 **`76971e8e812c67e09a68a8217bfee72d5391fcfb5844e62d2f7320cd084f2050`** (= `run/plan.json` bytes), t0 1797760292.672, F = t0 + 99, R 120 |
| production refusal | **refused**: "proof-mode plan (a path disabled) is not admissible for production" |
| admission | admitted, lane cgroup `…/pbc-20261220-75-proof01-30a30255.scope/b4f-job-76971e8e812c67e0`; external disabled |
| in-job dead-man | armed (host pid 3702845) |
| **proof job** | **`ValueError: §4F lane binder: lane run root missing`** right after arming (armed 1.37 s after launch; host exit seen 0.10 s later). `proof_job.json` stays `armed`; never `held`/`holding` |
| containment path 1 | settled `reason host_exit` 1.84 s after launch, within R: TERM, cgroup killed and empty, tree gone, nothing alive after |
| drain / release | both rc 1: "drain check before the lane is bound" / "no lane-service record …/lanes/proof-01-t95-injob/services/proof-01-t95-injob.json" (consequences: the lane was never bound) |
| CUDA hold service | never started (`hold.json` absent) |
| card / lease / marker | **no card acquired**: `leases/` empty, `lanes/` empty, `lane-markers/` absent, post-probe uuid null, billing journal absent |
| Ada after | tmux session gone, no `b4f-*`/job scope; status `fail` |

Verdict (17 checks): pass = production_refused, settled_within_R, tree_gone_by_F+5, cgroup_killed_empty, other_path_untouched, nothing_alive_after; fail = the other 11, all of which need a bound lane or card.

## Cause (code at be3470c1a)

`B4FContainmentProofJob.run` → `LL.LaneSession(LL.production_binder(lane_id), …)` → `LaneBinder(run_root = b4f/lanes/<lane_id>)`. `LaneBinder.locked()` (`r1/c3/b4f_lane.py:202`) refuses a missing run root. **No code on the proof path creates `b4f/lanes/<lane_id>`.** That covers `b4f_proof_launch.run` (it creates only `proofs/<tag>/` and `run/`), the proof job (only `proof_root`), and `b4f_lane_launch` (only `lane-markers/`). The production chain has the same gap. Unit tests build the run root in fixtures. The Ada CPU dry run (r169) and r170 did not exercise the production binder on Ada. This is the "binder → lease → hold service → drain → release" segment that request 1 named as unit-covered only.

**A fix needs a design decision (not made here).** Who creates the lane run root, with mode 0700 and fsync of `lanes/`, and when? Options: (a) the launcher (proof and production) creates it exclusively before the job; (b) `production_binder` creates it under the C2 rule. The C2 rule is relevant because `durable_starts` counts any `lanes/` entry as start evidence, so creating the root must not itself refuse `first_k`. Either option changes Local-accepted code and 8h r3, and needs Local's review before any proof.

Also: `proofs/proof-01-t95-injob/` now exists and `run` refuses an existing proof root. A new attempt needs a new proof root or lane tag (with the `proof-` prefix), plus a new receipt.

## Ledger (`reports/b4f-engineering-ledger/`, replaced)

R = 120 s was debited at admission. **Card-seconds actually used: 0** (no lease, no card). Total spent stays 3,024 GPU-s. The proof increment shows 120 debited and 63,108 remaining; retry room stays 0. Whether the 120 s returns to the increment is the Coordinator's or owner's decision.

## Tests / review

No code was changed, so no tests were run. The evidence files are in this directory with SHA256SUMS. Receipt sha256 `0c9bb497…`.

## Next

Hold all proofs. Coordinator → owner: STOP decision and the 120 s debit. Local: fix design for the lane run root (and the same gap on the production path). After a fix, Local review and a new receipt, proof 1 runs again under a new tag.

wait: none (nothing running on Ada for this card)
