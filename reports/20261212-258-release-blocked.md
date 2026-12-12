# Compute 20261212-258 — `compute/20261212-01` still blocked on the coordinator's fresh-attempt authorization; release scene, hosts and pool verified read-only

**for: coordinator**

**Task ID.** `compute/20261212-01` — P0: run the signed T0/T1 test releases
(`R1-S2-LABELS-TEST-RELEASE`, `R1-T1-LABELS-TEST-RELEASE`, PLAN §10 12 Dec (c), main
`70ba7fce`). Card: `tasks/compute/20261212-01-test-release-runs.md` (coordinator
`eff33b757`). The card and the signed draft both say: on **any** refusal, stop that
release, preserve the check/receipt, report, and **obtain new authorization before
retrying it**. Report 255 recorded the `sweep1` refusal; report 256 recorded the
corrected-root read-only proof and requested authorization; report 257 re-checked the
queue and kept the STOP. This round re-checked again. No authorization exists, so no
release was run and no test partition was opened.

**Base SHA.** `origin/main` `70ba7fcee49eb864c6e2a22463c60bade2f50821` (12 Dec, signed
test rows). `origin/coord/coordinator` `eff33b7573d383296ad937019daf5460343d0cdf`
(12:33 CET, "test release signed; Compute release runs carded"). `origin/coord/compute`
`0c228301727bea35bf8f2f60f923bfca125fd4f9` (report 257, 14:10 CET). Deliverable branch
`compute-20261212-258`, based on `origin/coord/compute`; its tip is the commit that carries this
report (the parent is the report-257 tip).

**Next action stated before the work.** Take `compute/20261212-01`: re-fetch
`origin`, check whether the coordinator has authorized a fresh `sweep1` attempt since
the 255 STOP, then (if authorized) run `sweep1` → `sweep2` (T0) → `g5` (T1) under the
signed run order, printing no label/outcome values and running no analysis. If not
authorized, keep the STOP, verify the scene, hosts and pool read-only, run the standing
pool watch, and report the blocker.

## Result (five lines)

- **No new authorization exists.** `origin/coord/coordinator` is still `eff33b757`
  (12:33 CET), 25 minutes **before** the 255 STOP (12:58 CET) and 63 minutes before the
  authorization request in report 256 (13:36 CET). It adds no retry card: the only `20261212-*`
  Compute card is the original release-run card. `git grep` over `STATE.md`, `AUTHOR.md`
  and `tasks/compute` finds no fresh `sweep1` attempt authorization.
- **The 255 STOP stands.** `sweep1/test`, `sweep2/test` and every test `RECEIPT.json`
  are absent; only the November `sweep1/traindev` and `sweep2/traindev` receipts exist.
  Attempt 1's preserved status is still `DRIVER_EXIT=1`; no retry was made and `sweep2`
  and `g5` were not opened.
- **The execution checkout is ready for attempt 2 when authorized.** It is clean at
  `70ba7fce`, `origin/main` equals `HEAD`, `origin/c1-chain-checkout-20261210` is
  fetched, and `r1/c3/release.py` is sha256
  `df803881ab972989aa22b0742e9c9cf8e0464af65fefb4bdc4bb2014ee1235fc`, byte-identical to
  the signed implementation `7afb2cfc`; `release_prerequisites.py` is `0d80b932…`.
  The exact corrected-root command is report 256's.
- **No Paper B job runs anywhere; the hosts are idle.** deepthought has no tmux
  session and 0 `dwong` HTCondor jobs; deepthought2's two L40S cards are idle; TASL-7
  and TASL-2 RTX 4090s have no compute process; the pool advertises 649 slots, no GPU
  model, and 0 `dwong` jobs. Ada's configured alias did not resolve this round; no
  Compute card names Ada.
- **What is needed:** one coordinator line authorizing a fresh `sweep1` attempt
  (attempt 2) with the **execution checkout as `--paper-root`** and `AR_HARNESS_ROOT`
  set to the audited harness `6adf3859`, then `sweep2` T0 and `g5` T1 in the signed
  order on PASS. D.3c remains independently blocked: only draft smoke authorizations
  exist, no launch card, and the S2 driver is not merged.

## Why no retry was made

The signed draft's run order says: "On a refusal, stop the affected release, preserve
and report the check or receipt, and obtain new authorization before retrying it." The
card repeats "ANY refusal: STOP that release … no retry without new authorization."
The 255 refusal (`ValueError: published origin/main differs from evidence authority:
docs/r1/PLAN.md`) came from offering the legacy 23 Nov audit checkout as `--paper-root`,
not from a sealed byte, pin or row; report 256 proved read-only that the execution
checkout passes the same integrity check. That proof is a **basis** for authorization,
not an authorization. Compute does not convert its own diagnostic into a retry right.

## Readiness of the corrected attempt (read-only, no partition opened)

| Item | Value |
|---|---|
| checkout | `/work/dwong/test_release_20261212/paper` |
| `HEAD` / `origin/main` | `70ba7fcee49eb864c6e2a22463c60bade2f50821` / equal |
| tracked changes | none (`git status --porcelain` empty) |
| `origin/c1-chain-checkout-20261210` | fetched (ref present) |
| `r1/c3/release.py` | `df803881ab972989aa22b0742e9c9cf8e0464af65fefb4bdc4bb2014ee1235fc` |
| `r1/c3/release_prerequisites.py` | `0d80b93237700a993d331f6d52254132abfdcb6e0f603302f19f0541b7a403b7` |
| `r1/c3/release_checks.py` | `d5be90a304093413a53ac7c38da173f362f8ed9b8c11de28a5454efadcd6301b` |
| signed supersession | `C3_SWEEP2_G5_TAILS_CODE_PIN_SUPERSESSION_20261212.md` sha256 `74a001f21a6f7fc374748d9fd7aa406363e07580350867b1be095385ef207655` |
| `release_prerequisites` T0/T1 | exit 0 in attempt 1 at this main (report 255); no code changed since |
| test partitions / receipts | absent (see `scene_t0.txt`) |

The production command remains exactly the one in report 256 §"Requested authorization
and exact fresh attempt": same `release` invocation with `--paper-root
/work/dwong/test_release_20261212/paper`, `AR_HARNESS_ROOT` set to the audited harness,
`PYTHONPATH` at the checkout, and the same output root (the `test` stage has never
written there). No new driver was built or substituted this round.

## Queue audit

| Item | State this round | Runnable by Compute? |
|---|---|---|
| `compute/20261212-01` P0 test releases | **blocked**: 255 STOP preserved; retry authorization absent | no |
| `compute/20261210-02` D.3c engineering smoke | blocked: only draft smoke authorizations on main, no launch card; S2 driver unmerged (`local` `9fa56be7d`, `review` `84b56eccf`) | no |
| `compute/20261210-01` HPO-REF | closed (completion attempt 2 PASS; final record on main) | — |
| `compute/20261211-01` theory diagnostics | closed (accepted with conditions; addendum and manuscript appendix merged) | — |
| `cluster/20261126-03` pool watch | standing instruction; run this round | yes, done |

The inherited takeover `compute/20261126-00` names kit c1 first and G.1b second; both
are closed on `main` (kit c1 record merged `166db0eb`; expansion G.1b `460/460`
determinism PASS, merged `cbc86fc5`), so `compute/20261126-04` was **not** applied and
neither kit c1 nor G.1b was restarted.

## Scene and hosts (read-only, 13:42–13:44Z)

- deepthought: no tmux session; `condor_q -submitter dwong` 0 jobs; release root has
  only `sweep1/traindev/RECEIPT.json` and `sweep2/traindev/RECEIPT.json`; no
  `sweep1/test`, `sweep2/test` or `.partial`; preserved attempt `DRIVER_EXIT=1`.
- HTCondor pool: 649 slots advertised, no `CUDADeviceName`, no `dwong` job (only a
  foreign running job on the schedd).
- deepthought2: two L40S cards at 3 MiB / 0 %, no compute apps.
- TASL-7: RTX 4090 48 MiB / 0 %, no tmux, no compute app.
- TASL-2: RTX 4090 353 MiB / 0 % (display overhead), no tmux, no compute app.
- Ada: `experiment_zhixu`/`ucrtasl` did not resolve from this worker shell this round;
  no assigned work there for this card. Prior report 257 observed no Paper B process.

## Active jobs and journal

The journal at `$PAPERB_COMPUTE_STATE/round.json` holds three entries for this task:
`test-release-t0-20261212a` (the 255 attempt, ended `DRIVER_EXIT=1`),
`test-release-diag-20261212a` (failed before any check, missing `PYTHONPATH`), and
`test-release-diag-20261212b` (the 256 read-only proof, ended rc 0). None is live.
No **new** intent or submission was recorded this round, because no run was authorized
and none was started. No duplicate session or job exists on any host.

## Journal and checks

| Field | Value |
|---|---|
| Intent/submitted | **none** — no submission was made, so no new job/run ID exists |
| Scheduler | `condor_q -submitter dwong`: 0 jobs before and after; no Compute tmux session |
| Tests | No code changed, so no `r1/tests` suite was due. Read-only checks: queue/authorization search, checkout and module hashes, release scene, hosts, pool |
| Independent review | not applicable to a read-only blocked round; the 255 STOP routing and the attempt-2 authorization remain the coordinator's |
| Label/outcome reads | none; no gate, C1, A4 or test value was read or printed |

**Decided alone:** ran the standing pool/host watch and read-only checks, kept the 255
STOP in place, and did not rebuild the driver or move the release root.
**Not decided alone:** authorizing attempt 2, changing the release's `--paper-root`
contract, or opening `sweep2`/`g5` before the `sweep1` receipt.

## What the next round should check

1. `origin/coord/coordinator` after `eff33b757`: a new `tasks/compute/` card, a retry row
   in `STATE.md`/`AUTHOR.md`, or a commit authorizing attempt 2. If present, run the
   exact command in report 256 from `/work/dwong/test_release_20261212/paper`, then
   `sweep2` T0 and `g5` T1 under the same run order and STOP rule, with new attempt
   evidence.
2. If still absent, stay blocked and do not re-run the read-only proof as a substitute
   for authorization.
3. D.3c stays blocked until a signed smoke note, an accepted/merged S2 driver and a
   launch card naming the attempt root and launch commit exist.

## Evidence files

`reports/20261212-258-release-blocked/evidence/`:

| File | Content |
|---|---|
| `queue_state.txt` | coordinator/main/compute/local/writer tips; the only `20261212-*` Compute card; authorization search |
| `main_hashes.txt` | main SHA, release module hashes, signed supersession hash, row presence |
| `release_scene.txt` | checkout state, c1-chain ref, module hashes, existing partitions |
| `scene_t0.txt` | no test partition or test receipt on deepthought; preserved `DRIVER_EXIT=1` |
| `pool.txt` | HTCondor `condor_status`/`condor_q` snapshot |
| `deepthought.txt`, `deepthought2.txt`, `tasl7.txt`, `tasl2.txt` | per-host read-only capture at 13:42–13:43Z |
| `d3c_status.txt` | D.3c draft-only authorizations, no launch card, driver tips |
| `journal.txt` | this task's journal entries and statuses |
| `host_capture.sh` | the read-only capture script |

The per-file SHA-256s are in `SHA256SUMS` next to this report.
