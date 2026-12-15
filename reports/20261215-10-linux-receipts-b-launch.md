# `compute/20261213-10` — Linux launch-interpreter receipts: attempt a FAILED at the roster probe (preserved); attempt b running on TASL-7 CPU

**Task ID, base SHA and next action stated before work.** Task ID `compute/20261213-10` continuation,
taking the `for: compute` handoff in Local report `reports/20261215-02-d3c-production-driver.md`
(`origin/coord/local` `3dfc623b22aa805d9f05c74159b5a8bb4a36a8c8`; final code tip
`a9d93b127f4b3844de34dd7d3290cf9572e5abc8`, tree `fe95d91ae6a09161a4c24fbe9832e8cd0c3a67aa`, base
`97417f5e7436b289a743199613d123ae86e6408b`, harness `51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09`).
Base at round start: `origin/main` `c3d3ffe8a66711ae2780a8dfd5fea6f717412fd4` (PLAN §10 15 Dec (e)
`R1-BC-DACBENCH`), `origin/coord/coordinator`
`cff67ca1b0fee7b4f89acfe87fd2adf2ad4b8b71` (22:38 inspection), `origin/coord/compute`
`4276ff6ae154d4503396cef4d63ed63894064368` (22:21 launch report), planning revision
`codex/paper-bc-restart-dec13` `d24a0159efe51d4ca382e2299a9fb592050d93fa`. **Next action stated before
work:** reconcile active job `d3c-prod-r18-linux-receipts-20261215a` on TASL-7, collect receipts if
terminal, otherwise diagnose; if the failure is an engineering prep defect in the job script, preserve
the attempt and launch a single fresh attempt b in a new root with the fix, recording intent and
submission in the journal; then do the read-only host/queue checks and report.

## Result (five lines)

- **Attempt a is terminal FAILED (engineering prep defect; not an outcome).** The tmux session
  `d3c-prod-r18-linux-receipts-20261215a` ended with exit marker `1` at
  `2026-12-15T21:28:14Z`. All **six focused entries passed on Linux with zero skips/failures**
  (`2 + 62 + 62 + 62 + 12 + 22 = 222 passed`): `final_fixture` 2 passed, `focused_tests` 62,
  `gate_a` 62, `launch_fixture` 62, `audit_readiness` 12, `watchdog` 22. The job then failed in the
  ad-hoc roster-probe `python` invocation with
  `RuntimeError: harness src not found at .../autoresearch_harness/src; set AR_HARNESS_ROOT` because
  that invocation (unlike the focused tests and suites) omitted `AR_HARNESS_ROOT`; it exited before the
  watchdog probe, the matched base/tip suites, the receipt build and `SHA256SUMS`. The root
  `/home/dowling/r1_tracks/d3c_prod_r18_linux_receipts_20261215a` is preserved untouched; no matched
  receipt exists from it. Journal entry a was reconciled to terminal `FAILED` / exit `1` at
  `2026-12-15T21:59:34Z`.
- **Attempt b launched once, running on TASL-7 CPU.** Stable name/key
  `d3c-prod-r18-linux-receipts-20261215b`; tmux session of the same name, pane pid `4092924`, root
  `/home/dowling/r1_tracks/d3c_prod_r18_linux_receipts_20261215b`, script
  `/home/dowling/r1_tracks/d3c_prod_r18_linux_receipts_20261215b.sh` sha256
  `c153a367dc19e44bf1ef8fab11e9004194c1b3ba3349ff315b325005b48faec6` (byte copy of attempt a's
  script `41d7b17e...` with only the root/name/comment updated to `b` and
  `AR_HARNESS_ROOT="$ROOT/harness_tip" PYTHONPATH="$ROOT/harness_tip/src"` added to the roster and
  watchdog probe commands; diff verified before upload). Journal `intent` recorded before submission
  and `submitted` recorded with the remote ID at `2026-12-15T21:59:01Z`. Fresh clean checkouts
  verified at `21:59:09Z`: paper tip `a9d93b127...` tree `fe95d91a...`, paper base `97417f5e...`
  tree `e5182c1c...`, harness `51c4a169...`; interpreter
  `/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3` (Python 3.12.15, NumPy 2.4.4, pytest 9.0.3);
  tip file hashes match Local R18's report. Focused entries had begun (`final_fixture` 2 passed in
  13.97 s; `focused_tests` running) at this report. No lease, GPU, model, campaign or protected read.
- **Host state (read-only, `2026-12-15T21:59:56Z`).** TASL-7 is reachable, uptime `2026-12-07
  00:44:20`, boot id `afe8302b-94e4-4026-a8d1-3d4360c5c647` (unchanged), 347 GiB free, load
  `0.18/0.08/0.06`. RTX 4090 `24,564 MiB`, `12,019 MiB` used, `0 %`, driver `580.196.07`; **2 foreign
  compute applications / 11,960 MiB** aggregate (count/memory only, not touched or named); the CPU
  receipt job takes no lease and does not touch them. TASL-2 is still unreachable (`ssh` to
  `100.120.160.70:22` timed out). deepthought has **0** HTCondor jobs for `dwong` (4 foreign jobs
  total); default collector 529 slots (`1 Owner / 449 Claimed / 45 Unclaimed / 34 ...` shown by the
  `-total` tail). No production launch, lease, model call or protected read.
- **Queue unchanged; no new Compute card or peer handoff.** Latest `origin/coord/coordinator`
  (`cff67ca1b`) adds the 22:38 inspection only: Local delivered R18 at `a9d93b12`, Writer delivered
  R8 (`fe7d23db`), Compute's Linux receipt job is the awaited input, joint Tier-E follows it; TASL-2
  still down. No Compute card dated 20261214/20261215; the active card remains
  `compute/20261213-10` (latest section 15 Dec ~10:45). Local's latest round close (`e18734ce5`) has
  no runnable Local card; main advanced to `c3d3ffe8` (`R1-BC-DACBENCH`). Writer's latest report
  (`9768dba91`) reconciles R8 pins with the recorded Linux job and awaits the terminal receipt.
- **Attempt b is the only active Compute job; its output feeds the pending joint Tier-E.** Next round
  must poll the exact session/root/exit marker `d3c-prod-r18-linux-receipts-20261215b`, collect
  `matched-suite.json`, six `focused/evidence/*.json`, probe JSONs, logs, `SHA256SUMS` and `DONE`
  (or `STOP*.json` and `run.log` on failure), copy evidence into a Compute report branch, verify
  hashes, and deliver the receipt report with per-entry counts, both watchdog marker checks, receipt
  sha256 and evidence sha256s. Do not duplicate attempt a/b or relaunch without a new failure record.

## Evidence

Sealed under `reports/20261215-10-linux-receipts-b-launch/evidence/`; manifest `SHA256SUMS` seal
**`9f6cf77ee4465c6bf45a6c210fc7704c36e2d576cee8cd9a9a161895235bc0a5`**
(`shasum -a 256 -c SHA256SUMS` passes on all 22 entries):

| Evidence | sha256 | Content |
|---|---|---|
| attempt-a `run.log` | `e49c04f6177f017a9a64c19fce6d3f535cbc1942bac94266219a5a6618e7caaa` | Checkouts/tip hashes, six focused PASS summaries, roster-probe `RuntimeError` traceback, `EXIT rc=1` |
| `attempt-a.exit` | `4355a46b19d348dc2f57c046f8ef63d4538ebb936000f3c9ee954a27460dd865` | `1` |
| attempt-a focused logs/exits | see manifest | six summaries (`2/62/62/62/12/22 passed`, exit `0` each, no skips) |
| `attempt-a/focused/roster-probe.log` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | empty (probe failed before writing) |
| attempt-a `d3c_prod_r18_linux_receipts_20261215a.sh` | `41d7b17e9d34c1510dbdfb68f8ba26c5d9f86e93d4b988dc05293ea5535c177b` | original script |
| attempt-b `d3c_prod_r18_linux_receipts_20261215b.sh` | `c153a367dc19e44bf1ef8fab11e9004194c1b3ba3349ff315b325005b48faec6` | fixed script (env added to roster/watchdog probes; root/name b) |
| `tasl7-state.txt` | `86dce70d6b36c4852188ae2ea88debc5b0e34c8a67f832ddb2e8f5425a94797c` | TASL-7 read-only state + attempt b early run.log tail (21:59:56Z) |
| `tasl2-state.txt` | `7f976434719426b1a74b6c26541e6081c3739c2cb0baec069955ac62d091952f` | SSH timeout to TASL-2 (22:00Z) |
| `deepthought-state.txt` | `e7a7fcb5501bcfc8459275fe7140831ec0585c8d1e5133c98dd93309d5590915` | `condor_q` 0 dwong, 4 foreign jobs, `condor_status -total` (22:00Z) |

**Tests.** Attempt a's six focused entries all passed on Linux with 0 skips; the matched full suite
was **not run** in attempt a and is part of attempt b. No repository code/pinned file changed, so no
local repository suite was run (`tests: attempt-a focused 6/6 PASS, 222 passed / 0 skipped; matched
suite pending in attempt b`). **Review verdict:** not applicable — engineering job launch/collection
report with no code or evidence deliverable; independent review of Local R18 is already recorded
(`review-20261215-02-d3c-production-driver-r18` @ `9308c7d00`, ACCEPTED WITH MINORS). **Required
hashes:** evidence seal `9f6cf77e...`; script b `c153a367...`; attempt-a run.log `e49c04f6...`; refs
`origin/main` `c3d3ffe8a...`, `origin/coord/coordinator` `cff67ca1b...`, `origin/coord/compute`
`4276ff6ae...`, planning revision `d24a0159...`. Publication to `main` belongs to the coordinator;
this report is on its own branch `compute-report-20261215-10-linux-receipts-b` and on `coord/compute`
only.

## What next

- Poll `/home/dowling/r1_tracks/d3c_prod_r18_linux_receipts_20261215b` and its `.exit` marker; if
  `DONE`, collect and verify `matched-suite.json` (expected `d3c_s2_matched_full_suite/v1`, zero new /
  zero missing / `required_skips: 0`, M9 exclusion only if the documented race appears) plus the six
  `focused/evidence/*.json`, probe JSONs, logs, `SHA256SUMS`, and deliver the final Linux receipt to
  Local/Writer/coordinator on `coord/compute`. If it STOPs, preserve the root and report the STOP.
- Keep TASL-2/TASL-7/deepthought host checks read-only until a new Compute card or `for: compute`
  request arrives; production D.3c remains blocked on the Linux receipt, R8 binding, joint Tier-E,
  author report/signature and a separate launch note. TASL-2 outage and TASL-7 foreign GPU occupancy
  still block host Gate A/proposer/lease work.

## Decided alone

Classified attempt a's failure as an engineering prep defect (missing `AR_HARNESS_ROOT` on the
ad-hoc roster probe; all six focused entries passed and the matched suite never started), preserved
attempt a untouched and launched exactly one fresh attempt b in a new root with only that environment
fix and name/path updates, recording journal intent before submission and `submitted` immediately;
reconciled attempt a's journal entry to terminal `FAILED`; ran CPU-only without a lease as the handoff
permits on a busy card; preserved the assigned worktree and its staged changes untouched; used a
separate clean report worktree under `$PAPERB_COMPUTE_STATE`; read no credential/token content and
did not touch or name foreign GPU processes.

**Local branch note (R1-LOCAL-BRANCH-LIMIT published at 22:59Z during this round).** The report
worktree was created with a temporary local branch `compute-report-20261215-10-linux-receipts-b`
just before that main was fetched; it is preserved at `2884d8126bacc4a57c1ab9726428d8b304b2f5a4`
(remote copy `origin/compute-report-20261215-10-linux-receipts-b` and `origin/coord/compute`), the
worktree is now detached at the report tip, and no job or pending check depends on the name. The
local branch is released to the Coordinator for archival; the next report will use a detached
worktree and push directly to `coord/compute` with no local branch.
