# §4F stage record · revision 6 (compute/20261219-75 addendum 33; revisions 3/4/4a/5 retained)

**Task:** `compute/20261219-75` addendum 33 (tier 2 CPU-only record/checks; **no launch, GPU lease, model call, data read, protected read, retry or release**). **Base:** `origin/coord/compute` `8f1772f83`, `origin/coord/coordinator` `3a99a2796` (card -75 add. 33), `origin/main` `179fbbbdc`. Pause/holder checked first: PAUSED absent; ENABLED=`76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched COORDINATOR names the same holder; tmux session 40 attached; queue RUNNING. Companion JSON: `reports/20261219-4f-stage-record-r6.json`.

## Active binding (revision 6)

- `compute-20261219-75-b4f-launch-binding` @ **`2e2e192594552940fe8c163a8c39ad9066d5da04`** (parent `ae0e559ae`, accepted base `d008d6b11`), stage inputs `5e424532…`.
- Changed file hashes: `r1/c3/b4f_guards.py` `a88e1bf1958e51eac29afc42f3250c572c24ec8712c377306a40503ddda3eeca`, `r1/c3/b4f_runner.py` `d0d132a5f2650ccce5c3032e2f8af8bcae717e24f6b215d882a98ecc9ec77aa0`, `tools/b4f_job_wrapper.py` `407933c23a2ded14f84011928720fb18a6442b5ca1071fd637f676dd1a5f8b06`, `tools/b4f_submit_deadman.py` `944ba5151ebb4ca07a89d232eaf63328be96d1a97d4f2921ab7af50c9d31e419`, `r1/tests/test_b4f_launch_binding.py` `0ee06dd2a04eb9e069231477f09ba9047ad850ff775c460f11f670506439c985`. Canonical `r1/c3/bc_lease_guard.py` `a1a95e24…` and `r1/c3/d3c_audit_isolation.py` `f7468b4f…` unchanged, byte-identical on both branches.

## Item 1 · Campaign executor pin · **GAP**

`reports/20261219-4f-addendum-33-item1-executor-gap.json` sha256 `ad3e7496016aaad2790e12894fbee34e0c17f7049c6698c6d3420837d6ebec41`; extract `reports/20261219-4f-executor-pin-extract.md` sha256 `27d5bd3908dc78efcb72123173fdb915004d0a8698a8ab285edd47df08cf5be8`. **No campaign executor exists yet that runs K/P/L/X search campaigns or produces `paperb_b4f_audits/v1`.** `b4f_runner.py:404-443` requires injected `arm_executor`/`audit_executor`; `tools/b4f_job_wrapper.py:199-202` loads them from unset launch-config values; `b4f_analysis.py:277-295` consumes `status`, `audit_raw_gains`, `cap_stop` with no producer. The r4 replay `760398.0` (`replay75.py` sha256 `d0aa7e6c…`) is synthetic service/timing and fixture-ledger only; existing §4A runner `r1/c3/a4_campaign_runner.py` (`df455b99…`) is F/X/L only and not pinned. Quoted rules are in the extract; **change nothing**; §4F launch stays blocked.

## Item 2 · Scheduler bound · **PASS (bound updated)**

`reports/20261219-4f-addendum-33-item2-scheduler-bound.json` sha256 `9f5d154009bfb31fd6f8cbea350b83c8c782b5b5b5693017f66d626faae146e6`. `allowed_job_duration = 3,599 s` and `periodic_hold` at 3,599 s; worst case `3,599 + 60 + 0.804 = 3,659.804 s ≤ 3,660 s` charge bound (charge bound stays 3,660 s). In-job U_max watchdog at 3,600 s fires first when live. `periodic_remove` is restricted to post-retrieval held-job cleanup (900 s after hold) so removal cannot race evidence transfer (semantic reconciliation of items 2 and 3, for Local). Wrapper rejects `allowed_job_duration_s > 3,599` or non-finite/non-positive; verify_packet and tests updated; **87 affected tests passed** (`reports/20261219-4f-addendum-33/affected-tests.log`, sha256 `16cd33d3d433ba5860989148a7708d0574333b900b069e2056eb25df9fcbaea8`). No new scheduler test (760610.0 latency already measured).

## Item 3 · Evidence preservation · **PASS (hash-match retrieval demonstrated)**

`reports/20261219-4f-addendum-33-item3-evidence-preservation.json` sha256 `71316998c142775048471ef33edeb8ea67f6a2488e70c90bca418636645f9993`. **Debug of 760612.0/760613.0:** submitted without `-spool`; `condor_transfer_data` requires a spooled job, so it tried to read submit-dir paths (`/tmp/.../out`, `partial_evidence.json`) that did not exist. With `condor_submit -spool` and hold/evict before retrieval, declared output files are spooled under `/var/lib/condor/spool/...` and materialize with matching SHA-256.
- **Held job `760614.0`:** held at 14:14:49Z (`The job exceeded allowed job duration of 00:30`); SpooledOutputFiles 4 files, TransferOutputStats 1,408 B/6 files; `condor_transfer_data` materialized `partial_evidence.json` sha256 `451b4554…` matching its expected hash; then `condor_rm` at 14:16:17Z.
- **Evicted job `760615.0`:** `condor_vacate_job` 14:15:51Z, evicted 14:15:52Z (`Claim deactivated`), TransferOutputStats 3,237 B/6 files; retrieved `partial_evidence.json` sha256 `8eb2b7fe…` matching its expected hash; then `condor_rm` at 14:16:17Z.
- **`760616.0`:** cancelled before start (0 starts, 0 GPU-h) because target `c03-001-159.gridka.de` had `START=false`; total new CPU-only jobs = 3.
- **Caveat:** `condor_transfer_data` returned rc=1 solely because scheduler stdout/err names (`hold_preserve.out/evict_preserve.out`) were absent in spool for held/evicted container jobs; all declared evidence files transferred and matched. Future JDL should put stdout/err inside the single transferred output dir (or include them in the declared list). `condor_chirp put` remains permitted by item 3(b).

## Preserved history and restored r5 evidence

The three r5 top-level evidence JSONs referenced by the revision-5 record were present in the prior worktree but omitted from the `coord/compute` commit; they are restored byte-exact (item2 `512106cb…`, item4 `db8a52c4…`, item5 `ba6c4a21…`), and the r5 record and STOP history remain intact. All STOPs, pins, attempts, budgets, remote logs and the `-63` work are untouched.

## Next

Local re-checks item-3 code (`ae0e559ae`) and these addendum-33 changes (`2e2e19259`) once; Coordinator reviews revision 6. §4F launch remains blocked by the item 1 executor GAP (and Science ACCEPT + PLAN still required). No launch, lease, GPU, model or data read occurred.
