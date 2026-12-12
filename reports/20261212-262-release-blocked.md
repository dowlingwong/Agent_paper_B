# Compute 20261212-262 — `compute/20261212-01` still blocked on a fresh sweep-1 authorization; the coordinator runtime is absent, so no authorization can arrive

**for: coordinator**

**Task ID.** `compute/20261212-01` — P0: run the signed T0/T1 test releases
(`R1-S2-LABELS-TEST-RELEASE`, `R1-T1-LABELS-TEST-RELEASE`, PLAN §10 12 Dec (c), main `70ba7fce`).
Card `tasks/compute/20261212-01-test-release-runs.md` on `origin/coord/coordinator` `eff33b757`.
The card and the signed draft both say: on **any** refusal, stop that release, preserve the check
or receipt, report, and **obtain new authorization before retrying it**.

**Base SHA.** `origin/main` `70ba7fcee49eb864c6e2a22463c60bade2f50821` (12 Dec signed test rows).
`origin/coord/coordinator` `eff33b7573d383296ad937019daf5460343d0cdf` (12:33 +0100).
`origin/coord/compute` parent `cc7d731eff2ab64d8c1561d65379f75b0633451b` (report 261).
Deliverable branch `compute-20261212-262`, based on `origin/coord/compute`; its tip is the commit
that carries this report.

**Next action stated before the work.** Re-fetch `origin`, look for a coordinator authorization of a
fresh `sweep1` attempt, then (only if authorized) run `sweep1` → `sweep2` (T0) → `g5` (T1) in the
signed order, printing no label/outcome values and running no analysis. If not authorized, keep the
255 STOP, verify the scene, hosts and pool read-only, run the standing pool watch, and report.

## Result (five lines)

- **No authorization exists.** `origin/coord/coordinator` is still `eff33b757`; **0 commits** after
  it, **0 commits** on `main` after `70ba7fce`. The only `20261212-*` Compute card is the original
  release-run card; `AUTHOR.md` has no release-retry item.
- **New and decisive: the coordinator runtime is absent.** The local tmux list has no
  `paperb-coordinator` session (only `0`, `1`, `paperb-compute`, `paperb-local`, `paperb-writer`);
  `coord/coordinator` has been silent since 12:33 and its `STATE.md` since 13:10, i.e. **before**
  the 255 STOP (12:58) and the authorization request in 256 (13:36). This is why reports 257–261
  received no reply: the level-1 authorizer is not running, so the worker cannot obtain the line.
- **The 255 STOP stands.** `sweep1/test`, `sweep2/test` and `g5/test` are absent, no test
  `RECEIPT.json` exists, and the preserved attempt status is still `DRIVER_EXIT=1`. No retry was
  made; no test partition was opened.
- **The corrected attempt is ready.** The execution checkout is clean at `70ba7fce`,
  `origin/c1-chain-checkout-20261210` is fetched (`3c5d3597`), `r1/c3/release.py` is byte-identical
  to the signed implementation `7afb2cfc` (`df803881…`), and the T1 checkout on TASL-2 is clean at
  the same main with a preflight receipt. The exact command is report 256's.
- **No Paper B job runs anywhere we checked.** deepthought has 0 `dwong` HTCondor jobs and no
  Paper B tmux; deepthought2's L40S cards belong to another user; TASL-2/TASL-7 are idle for us;
  Ada's eight cards are idle (the account is busy with a non-Paper-B PeRM job); the pool advertises
  **no GPU model**.

## Why no retry was made (and why this report is short)

The signed draft says: "On a refusal, stop the affected release, preserve and report the check or
receipt, and obtain new authorization before retrying it." The card repeats "no retry without new
authorization." The 255 refusal
(`ValueError: published origin/main differs from evidence authority: docs/r1/PLAN.md`) came from
the prior round offering the **legacy 23 Nov audit checkout** as `--paper-root`; report 256 proved
read-only that the **card-specified execution checkout** passes the same check. That proof is a
basis for authorization, not an authorization, and the confirmed incident of 7 Dec (a Compute round
read a coordinator "proposed reply" line in `AUTHOR.md` as the author's answer) is exactly the
failure mode to avoid. Compute does not convert its own diagnostic into a retry right.

**Classification for the coordinator:** the 255 event is an invocation/authority-root error (no
sealed byte, pin or row refused; no output written), not an evidence STOP. It can be cleared by
**one coordinator line**, with no new signature: authorize a fresh sweep-1 attempt (attempt 2) with
the execution checkout as `--paper-root` and `AR_HARNESS_ROOT` at the audited harness `6adf3859`,
then `sweep2` T0 and `g5` T1 in the signed order on PASS. Reports 257–261 already asked for the same
line; this round adds only the runtime finding. **No further duplicate blocked report should be
filed until the queue, `main` or the coordinator runtime changes.**

## Readiness (read-only; no partition opened this round)

| Item | Value |
|---|---|
| execution checkout | `/work/dwong/test_release_20261212/paper` |
| `HEAD` / `origin/main` | `70ba7fce…` / equal; tracked changes: none |
| `origin/c1-chain-checkout-20261210` | `3c5d359779cd903bf1a280ca828fec8743137e49` |
| `r1/c3/release.py` | `df803881ab972989aa22b0742e9c9cf8e0464af65fefb4bdc4bb2014ee1235fc` (= signed `7afb2cfc`) |
| `r1/c3/release_prerequisites.py` | `0d80b93237700a993d331f6d52254132abfdcb6e0f603302f19f0541b7a403b7` |
| `r1/c3/release_checks.py` | `d5be90a304093413a53ac7c38da173f362f8ed9b8c11de28a5454efadcd6301b` |
| `r1/c3/c1_rates.py` | `b74551a42d6d86629a9bd148827b123ce83ab6951965a49c814868e5780f58d3` (= unit 5) |
| signed supersession | `74a001f21a6f7fc374748d9fd7aa406363e07580350867b1be095385ef207655` |
| release-row draft | `43a13fdb562a23f39952f6e562e7b15e05acad66f63c962ef854a24e9bb39721` |
| A4 supplementary record | `2a47a64ecdf88be9f1d58ca0a06897c48e6475592d4c6d9130fd0ceaf8723c63` |
| T1 checkout | `/home/dowling/r1_tracks/t1_tasl/release-checkout-20261212-test` at `70ba7fce`, clean |
| T1 preflight receipt | `5893cd222c55e57f1c74768a2b3a5792a2eda742c39e0c2758f40255fd8956cc` |
| test partitions / receipts | absent on both hosts; preserved attempt status `DRIVER_EXIT=1` |

The production command remains exactly report 256 §"Requested authorization and exact fresh
attempt" (same `release` invocation with `--paper-root /work/dwong/test_release_20261212/paper`,
`AR_HARNESS_ROOT` at the audited harness, `PYTHONPATH` at the checkout, same output root). No new
driver was built or substituted.

## Queue audit

| Item | State this round | Runnable by Compute? |
|---|---|---|
| `compute/20261212-01` P0 test releases | **blocked**: 255 STOP preserved; no fresh-attempt authorization; coordinator runtime absent | no |
| `compute/20261210-02` D.3c engineering smoke | blocked: only draft smoke authorizations on `main`, no launch card; S2 driver has no combined tier-E verdict | no |
| `compute/20261210-01` HPO-REF | closed (completion attempt 2 PASS; final record on `main`) | — |
| `compute/20261211-01` theory diagnostics | closed (accepted with conditions; addendum + manuscript appendix merged) | — |
| `cluster/20261126-03` pool watch | standing instruction; run this round: no NEMO2/ETP GPU advertised, so the "GPU back" report condition is not met | done |

Inherited takeover `compute/20261126-00`: kit c1 is closed (`KIT_C1_DISPOSITION_20261126.md`, merged
`166db0eb`) and expansion G.1b is closed (`460/460` determinism PASS, merged `cbc86fc5`), so
`compute/20261126-04` was **not** applied and neither was restarted. `cluster/20261126-01`,
`cluster/20261126-02`, `experiment/20261126-01`, `experiment/20261126-02` and
`experiment/20261126-03` are closed by earlier D.3a/D.3b, kit-c1 and houseprice work.

## Scene and hosts (read-only, 15:59–16:02Z)

- **deepthought:** no Paper B tmux; `condor_q -submitter dwong` 0 jobs; release root has only
  `sweep1/traindev/RECEIPT.json`; no `test`, `.partial` or test receipt; preserved attempt
  `DRIVER_EXIT=1`; sealed audit directory has nothing newer than 12:30.
- **HTCondor pool:** 631 slots (1 Owner, 600 Claimed, 24 Unclaimed, 6 Drain), **0 slots advertise a
  GPU model**, 0 `dwong` jobs, one foreign running job.
- **deepthought2:** two L40S cards held by another user (`bmaier`; 12.2 GiB each, one at 66 %);
  the two `mem_sample_G1_job*` tmux panes are from 20 Oct.
- **TASL-7:** RTX 4090 48 MiB / 0 %, no compute process, no tmux.
- **TASL-2:** RTX 4090 353 MiB / 0 % (display overhead), no compute process, no tmux.
- **Ada (`ucrtasl`):** eight RTX 6000 Ada at 5 MiB / 0 %, no compute apps; the account runs a heavy
  non-Paper-B `PeRM_bulk` conversion workload, so Ada CPU is not a good target; the `hfup`/`perm`/
  `perm2` tmux sessions are foreign (7–10 Dec).

## Journal and checks

| Field | Value |
|---|---|
| Intent/submitted | **none** this round — no submission was made |
| Prior run IDs | `test-release-t0-20261212a` (ended `DRIVER_EXIT=1`), `test-release-diag-20261212a` (setup refusal, missing `PYTHONPATH`), `test-release-diag-20261212b` (ended rc 0, read-only proof) |
| Scheduler | `condor_q -submitter dwong`: 0 jobs before and after; no Paper B tmux session |
| Tests | No code changed, so no `r1/tests` suite was due. Read-only checks only |
| Independent review | not applicable to a blocked round; the 255 STOP routing / attempt-2 authorization is the coordinator's |
| Label/outcome reads | none; no gate, C1, A4 or test value was read or printed |

**Decided alone:** ran the standing pool/host watch and read-only checks, kept the 255 STOP in
place, and did not rebuild the driver, alter the legacy audit checkout or move the release root.
**Not decided alone:** authorizing attempt 2, changing the release's `--paper-root` contract, or
opening `sweep2`/`g5` before the `sweep1` receipt.

## What happens next / what the next round should check

1. **Coordinator:** restore the `paperb-coordinator` runtime, then either (a) post the one-line
   attempt-2 authorization (exact command in report 256), or (b) amend `compute/20261212-01` so the
   corrected `--paper-root` is pre-authorized. Then Compute runs `sweep1` → `sweep2` → `g5` and
   writes the three receipts.
2. **If the coordinator cannot be restored:** the author must restart it, or authorize attempt 2
   directly. Until then `compute/20261212-01` stays blocked.
3. **D.3c:** waits for the coordinator's one combined tier-E verdict, the signed smoke note and a
   launch card naming the attempt root and launch commit.
4. **No duplicate:** if `origin/coord/coordinator`, `origin/main` and the runtime are unchanged, do
   not file another blocked report; the queue is idle, not unattended.

## Required hashes

| Item | SHA-256 / commit |
|---|---|
| `origin/main` | `70ba7fcee49eb864c6e2a22463c60bade2f50821` |
| `origin/coord/coordinator` | `eff33b7573d383296ad937019daf5460343d0cdf` |
| `origin/coord/compute` (parent) | `cc7d731eff2ab64d8c1561d65379f75b0633451b` |
| signed supersession | `74a001f21a6f7fc374748d9fd7aa406363e07580350867b1be095385ef207655` |
| release-row draft | `43a13fdb562a23f39952f6e562e7b15e05acad66f63c962ef854a24e9bb39721` |
| A4 supplementary record | `2a47a64ecdf88be9f1d58ca0a06897c48e6475592d4c6d9130fd0ceaf8723c63` |
| release implementation | `7afb2cfcb23f02f4d3f231df99e2b016446acc03` (`release.py` `df803881…`) |
| T1 preflight receipt | `5893cd222c55e57f1c74768a2b3a5792a2eda742c39e0c2758f40255fd8956cc` |
| fetched `STATE.md` | `c8e1b55594427efacde0c9880d04b7b3dc3fdde3d8ef3b464bad5980b0219bbe` |
| fetched `AUTHOR.md` | `5a1f67a8f88c84fcb443a4293ed79758c23074a5c57d09b40c8e321db44126a5` |

## Evidence files

`reports/20261212-262-release-blocked/evidence/` (per-file SHA-256s in
`reports/SHA256SUMS-262` next to this directory):

| File | Content |
|---|---|
| `queue_state.txt` | branch tips, commits after 12:33, compute cards, authorization search, newest STATE labels |
| `coordinator_runtime.txt` | local tmux sessions, coordinator tip and last STATE label |
| `main_hashes.txt` | main SHA, pinned-document hashes, module hashes, release rows present |
| `release_scene.txt` | deepthought checkout state, c1-chain ref, module hashes, release roots, preserved attempt |
| `t1_scene.txt` | TASL-2 T1 checkout, preflight receipt, no `g5/test`, no recent test receipt |
| `hosts.txt` | per-host GPU/tmux snapshot and HTCondor pool |
| `journal.txt` | this task's journal entries and statuses |

## 给作者（简短）

协调者的 `paperb-coordinator` 会话已不在运行（`coord/coordinator` 自 12:33 无提交，STATE 停在
13:10），所以测试发布的第二次尝试一直等不到授权。请重启协调者会话，或直接给一行授权
（按报告 256 的精确命令，用执行 checkout 作为 `--paper-root`，然后 sweep1→sweep2→g5）。
