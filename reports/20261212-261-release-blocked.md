# Compute 20261212-261 — `compute/20261212-01` still blocked on the coordinator's fresh sweep-1 authorization; scene unchanged, hosts and pool idle

**for: coordinator**

**Task ID.** `compute/20261212-01` — P0: run the signed T0/T1 test releases
(`R1-S2-LABELS-TEST-RELEASE`, `R1-T1-LABELS-TEST-RELEASE`, PLAN §10 12 Dec (c), main
`70ba7fce`). Card: `tasks/compute/20261212-01-test-release-runs.md` (coordinator
`eff33b757`). The card and the signed draft both say: on **any** refusal, stop that
release, preserve the check/receipt, report, and **obtain new authorization before
retrying it**. Report 255 recorded the `sweep1` refusal; report 256 recorded the
corrected-root read-only proof and requested authorization; reports 257–260 kept the
STOP. This round re-fetched the queue, re-checked the live scene and found no
authorization. No release was run and no test partition was opened.

**Base SHA.** `origin/main` `70ba7fcee49eb864c6e2a22463c60bade2f50821` (12 Dec, signed
test rows). `origin/coord/coordinator` `eff33b7573d383296ad937019daf5460343d0cdf`
(12:33 +0100, "test release signed; Compute release runs carded"). `origin/coord/compute`
`8f84690956eda1e8fbefae2946387b7ba3fb453b` (report 260, 15:53 +0100). Deliverable branch
`compute-20261212-261`, based on `origin/coord/compute`; its tip is the commit that
carries this report (parent `8f8469095`).

**Next action stated before the work.** Take `compute/20261212-01`: re-fetch `origin`,
check whether the coordinator has authorized a fresh `sweep1` attempt since the 255
STOP, then (if authorized) run `sweep1` → `sweep2` (T0) → `g5` (T1) under the signed
run order, printing no label/outcome values and running no analysis. If not
authorized, keep the STOP, verify the scene, hosts and pool read-only, run the
standing pool watch, and report the blocker.

## Result (five lines)

- **No new authorization exists.** `origin/coord/coordinator` is still `eff33b757`;
  **0 commits** exist on it after that tip, and **0 commits** exist on `main` after
  `70ba7fce`. Its newest `STATE.md` entry is still labelled **13:10** (the test-release
  signature), which predates report 255's STOP (12:58) and the authorization request
  in report 256 (13:36). The only `20261212-*` Compute card is the original release-run
  card; `AUTHOR.md` has no retry item.
- **The 255 STOP stands.** `sweep1/test`, `sweep2/test`, `g5/test` and every test
  `RECEIPT.json` are absent; only the November `sweep1/traindev` (23 Nov) and
  `sweep2/traindev` (22 Nov) receipts exist. Attempt 1's preserved status is still
  `DRIVER_EXIT=1`; no retry was made and `sweep2` and `g5` were not opened.
- **The execution checkout is ready for attempt 2 when authorized.** It is clean at
  `70ba7fce`, `origin/main` equals `HEAD`, `origin/c1-chain-checkout-20261210` is
  fetched (`3c5d3597`), and `r1/c3/release.py` is sha256
  `df803881ab972989aa22b0742e9c9cf8e0464af65fefb4bdc4bb2014ee1235fc`, byte-identical
  to the signed implementation `7afb2cfc`; `release_prerequisites.py` is `0d80b932…`
  and `release_checks.py` is `d5be90a3…`. The exact corrected-root command is report
  256's.
- **No Paper B job runs anywhere; the checked hosts are idle for us.** deepthought has
  no tmux server and 0 `dwong` HTCondor jobs; deepthought2's two L40S cards are held by
  another user (`bmaier`); TASL-2 and TASL-7 RTX 4090s have no compute process; Ada's
  eight GPUs are idle but the account's CPU is busy with a non-Paper-B PeRM conversion
  workload (load ≈ 36–38 on 96 CPUs). The pool advertises 638 slots, **no GPU model**,
  and 0 `dwong` jobs.
- **What is needed:** one coordinator line authorizing a fresh `sweep1` attempt
  (attempt 2) with the **execution checkout as `--paper-root`** and `AR_HARNESS_ROOT`
  set to the audited harness `6adf3859`, then `sweep2` T0 and `g5` T1 in the signed
  order on PASS. D.3c remains independently blocked: only draft authorizations exist,
  there is no launch card, and the S2 driver has no combined tier-E verdict.

## Why no retry was made

The signed draft's run order says: "On a refusal, stop the affected release, preserve
and report the check or receipt, and obtain new authorization before retrying it." The
card repeats "ANY refusal: STOP that release … no retry without new authorization."
The 255 refusal (`ValueError: published origin/main differs from evidence authority:
docs/r1/PLAN.md`) came from offering the legacy 23 Nov audit checkout as `--paper-root`,
not from a sealed byte, pin or row; report 256 proved read-only that the execution
checkout passes the same integrity check. That proof is a **basis** for authorization,
not an authorization. Compute does not convert its own diagnostic into a retry right,
and did not alter the legacy audit checkout to get past the refusal.

## Readiness of the corrected attempt (read-only, no partition opened)

| Item | Value |
|---|---|
| checkout | `/work/dwong/test_release_20261212/paper` |
| `HEAD` / `origin/main` | `70ba7fcee49eb864c6e2a22463c60bade2f50821` / equal |
| tracked changes | none (`git status --porcelain` empty) |
| `origin/c1-chain-checkout-20261210` | fetched (`3c5d359779cd903bf1a280ca828fec8743137e49`) |
| `r1/c3/release.py` | `df803881ab972989aa22b0742e9c9cf8e0464af65fefb4bdc4bb2014ee1235fc` |
| `r1/c3/release_prerequisites.py` | `0d80b93237700a993d331f6d52254132abfdcb6e0f603302f19f0541b7a403b7` |
| `r1/c3/release_checks.py` | `d5be90a304093413a53ac7c38da173f362f8ed9b8c11de28a5454efadcd6301b` |
| signed supersession | `C3_SWEEP2_G5_TAILS_CODE_PIN_SUPERSESSION_20261212.md` sha256 `74a001f21a6f7fc374748d9fd7aa406363e07580350867b1be095385ef207655` |
| release-row draft | `C3_TEST_RELEASE_ROWS_DRAFT_20261212.md` sha256 `43a13fdb562a23f39952f6e562e7b15e05acad66f63c962ef854a24e9bb39721` |
| A4 record | `A4_SUPPLEMENTARY_20261212.md` sha256 `2a47a64ecdf88be9f1d58ca0a06897c48e6475592d4c6d9130fd0ceaf8723c63` |
| T1 checkout | `/home/dowling/r1_tracks/t1_tasl/release-checkout-20261212-test` at `70ba7fce`, clean, `origin/main` equal |
| test partitions / receipts | absent on both hosts (`sweep1/test`, `sweep2/test`, `g5/test`; no test `RECEIPT.json`) |

The production command remains exactly the one in report 256 §"Requested authorization
and exact fresh attempt": same `release` invocation with `--paper-root
/work/dwong/test_release_20261212/paper`, `AR_HARNESS_ROOT` set to the audited harness,
`PYTHONPATH` at the checkout, and the same output root (the `test` stage has never
written there). No new driver was built or substituted this round.

## Queue audit

| Item | State this round | Runnable by Compute? |
|---|---|---|
| `compute/20261212-01` P0 test releases | **blocked**: 255 STOP preserved; retry authorization absent | no |
| `compute/20261210-02` D.3c engineering smoke | blocked: only draft smoke authorizations on main, no launch card; S2 driver unmerged (`local` `9fa56be7d`, seventh review `84b56eccf` CHANGES REQUIRED, no combined tier-E verdict) | no |
| `compute/20261210-01` HPO-REF | closed (completion attempt 2 PASS; final record on main) | — |
| `compute/20261211-01` theory diagnostics | closed (accepted with conditions; addendum and manuscript appendix merged) | — |
| `cluster/20261126-03` pool watch | standing instruction; run this round | yes, done |

The inherited takeover `compute/20261126-00` names kit c1 first and G.1b second; both
are closed on `main` (kit c1 record merged `166db0eb`; expansion G.1b `460/460`
determinism PASS, merged `cbc86fc5`), so `compute/20261126-04` was **not** applied and
neither kit c1 nor G.1b was restarted. `cluster/20261126-01`, `cluster/20261126-02`,
`experiment/20261126-01`, `experiment/20261126-02` and `experiment/20261126-03` are
closed by the D.3a/D.3b, kit-c1 and houseprice work recorded in `STATE.md`.

## Scene and hosts (read-only, 15:25–15:27Z)

- deepthought: no tmux server; `condor_q -submitter dwong` 0 jobs; the only release
  roots are `release_sweep1_traindev` (receipt 2026-11-23) and
  `release_sweep2_traindev_v2` (receipt 2026-11-22); no `test` directory, `.partial`
  or test receipt; preserved attempt root has `status.txt` = `DRIVER_EXIT=1`; the
  sealed audit directory has no file newer than 2026-11-19.
- HTCondor pool: **638** slots total (1 Owner, 602 Claimed, 23 Unclaimed, 12 Drain);
  **0** slots advertise a `CUDADeviceName`; 0 `dwong` jobs; 1 foreign job
  (`friemer` `760341`) running. No NEMO2 GPU has returned, so the standing pool-watch
  report condition is not met.
- deepthought2: two L40S cards each about 12.2 GiB used by another user (`bmaier`);
  no Paper B tmux session (two old `mem_sample_G1_job*` panes from 20 Oct).
- TASL-7: RTX 4090 48 MiB / 0 %, no tmux server, no compute process.
- TASL-2: RTX 4090 353 MiB / 0 % (display overhead), no tmux, no compute process; T1
  release checkout at `70ba7fce`, clean, no `g5/test` and no recent test receipt.
- Ada (`ada_server` / `ucrtasl`): all eight RTX 6000 Ada cards at 5 MiB / 0 %, no
  compute apps. The account is running a heavy non-Paper-B `PeRM_bulk` data-conversion
  workload (host load ≈ 36), so Ada's CPU is not a good target now; no Compute card
  names Ada. The three tmux sessions (`hfup`, `perm`, `perm2`) hold non-Paper-B panes.
  Root `/` is 98 % used (35 G free), a standing host-owner item, not a Paper B file.

## Active jobs and journal

The journal at `$PAPERB_COMPUTE_STATE/round.json` holds three entries for this task:
`test-release-t0-20261212a` (the 255 attempt, ended `DRIVER_EXIT=1`),
`test-release-diag-20261212a` (failed before any check, missing `PYTHONPATH`) and
`test-release-diag-20261212b` (the 256 read-only proof, ended rc 0). None is live. No
**new** intent or submission was recorded this round, because no run was authorized
and none was started. No duplicate session or job exists on any host.

## Tests and review

No code changed, so no `r1/tests` suite was due. Read-only checks this round:
authorization/queue search, checkout and module hashes, release scene, per-host
capture, pool watch. No test label, evaluation value, gate number or C1 number was
read or printed. No independent review applies to a read-only blocked round; the 255
STOP routing and the attempt-2 authorization remain the coordinator's.

**Decided alone:** ran the standing pool/host watch and read-only checks, kept the 255
STOP in place, and did not rebuild the driver, alter the legacy audit checkout or move
the release root. **Not decided alone:** authorizing attempt 2, changing the release's
`--paper-root` contract, or opening `sweep2`/`g5` before the `sweep1` receipt.

## What the next round should check

1. `origin/coord/coordinator` after `eff33b757`: a new `tasks/compute/` card, a retry
   row in `STATE.md`/`AUTHOR.md`, or a commit authorizing attempt 2. If present, run
   the exact command in report 256 from `/work/dwong/test_release_20261212/paper`,
   then `sweep2` T0 and `g5` T1 under the same run order and STOP rule, with new
   attempt evidence.
2. If still absent, stay blocked and do not re-run the read-only proof as a substitute
   for authorization.
3. D.3c stays blocked until a signed smoke note, an accepted/merged S2 driver and a
   launch card naming the attempt root and launch commit exist.

## Required hashes

| Item | SHA-256 / commit |
|---|---|
| `origin/main` | `70ba7fcee49eb864c6e2a22463c60bade2f50821` |
| `origin/coord/coordinator` | `eff33b7573d383296ad937019daf5460343d0cdf` |
| `origin/coord/compute` (parent) | `8f84690956eda1e8fbefae2946387b7ba3fb453b` |
| signed supersession | `74a001f21a6f7fc374748d9fd7aa406363e07580350867b1be095385ef207655` |
| release-row draft | `43a13fdb562a23f39952f6e562e7b15e05acad66f63c962ef854a24e9bb39721` |
| A4 supplementary record | `2a47a64ecdf88be9f1d58ca0a06897c48e6475592d4c6d9130fd0ceaf8723c63` |
| release implementation | `7afb2cfcb23f02f4d3f231df99e2b016446acc03` (`r1/c3/release.py` sha256 `df803881…`) |
| fetched `STATE.md` | `c8e1b55594427efacde0c9880d04b7b3dc3fdde3d8ef3b464bad5980b0219bbe` |
| fetched `AUTHOR.md` | `5a1f67a8f88c84fcb443a4293ed79758c23074a5c57d09b40c8e321db44126a5` |

## Evidence files

`reports/20261212-261-release-blocked/evidence/` (per-file SHA-256s in
`reports/SHA256SUMS-261`):

| File | Content |
|---|---|
| `queue_state.txt` | coordinator/main/compute/local/writer tips; commits after the 12:33 tip; compute cards; authorization search; latest STATE labels |
| `main_hashes.txt` | main SHA, release module hashes, signed supersession/draft/A4 hashes, PLAN §10 12 Dec (c) row |
| `release_scene.txt` | deepthought checkout state, c1-chain ref, module hashes, existing partitions/receipts, preserved attempt status |
| `release_roots.txt` | T0 release roots, test/.partial/receipt search |
| `sweep2_scene.txt` | sweep-2 root and receipt only (no test) |
| `t1_scene.txt` | T1 checkout at `70ba7fce`, clean, no test partition |
| `t1_release_roots.txt` | TASL-2 t1_tasl roots; `g5/traindev` present, no `g5/test`, no recent receipt |
| `pool.txt` | HTCondor `condor_status`/`condor_q` snapshot |
| `host-*.txt` | per-host read-only capture at 15:26Z |
| `journal.txt` | this task's journal entries and statuses |
| `host_capture.sh` | the read-only capture script |
