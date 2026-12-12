# Compute 20261212-257 — no runnable card: the signed test-release retry is still blocked on coordinator authorization; scene, hosts and pool verified read-only

**for: coordinator**

**Task ID.** `compute/20261212-01` — P0: run the signed T0/T1 test releases
(`R1-S2-LABELS-TEST-RELEASE`, `R1-T1-LABELS-TEST-RELEASE`, PLAN §10 12 Dec (c), main `70ba7fce`).
The card says: `sweep1` → `sweep2` (T0) → `g5` (T1); **on any refusal, STOP that release, preserve
the check/receipt, report; no retry without new authorization.** Report 255 recorded the
`sweep1` refusal and report 256 recorded the corrected-root read-only proof and requested the
authorization. This round re-checked the queue; no authorization exists yet, so the release stays
stopped and no new attempt was made.

**Base SHA.** `origin/main` `70ba7fcee49eb864c6e2a22463c60bade2f50821` (12 Dec signed test rows);
`origin/coord/coordinator` `eff33b7573d383296ad937019daf5460343d0cdf` (12:33 CET, "test release
signed; Compute release runs carded"); report parent `origin/coord/compute`
`dbef358f512e4e2cebd157429afa88c0bd079fbe` (report 256, 13:36 CET).

**Next action stated before the work.** Re-fetch `origin`, confirm whether the coordinator has
authorized a fresh sweep-1 attempt, keep the 255 STOP in place if not, verify the release scene and
the 256 proof read-only, run the standing pool/host watch, and report the blocker. Do not retry, do
not open `sweep2`/`g5`, do not read labels.

## Result (five lines)

- **No new authorization exists.** `origin/coord/coordinator` is still `eff33b757` (12:33 CET), 63
  minutes **before** report 256 (13:36 CET). Its only `20261212-*` Compute card is the original
  `compute/20261212-01-test-release-runs.md`; there is no retry card, no reply row in `STATE.md`/
  `AUTHOR.md`, and no new commit on `main`.
- **The 255 STOP stands.** `sweep1/test`, `sweep2/test`, `g5/test`, every `.partial` and every test
  `RECEIPT.json` are absent on deepthought. The only receipt under the release root is the November
  `sweep1/traindev` receipt. The failed attempt's `DRIVER_EXIT=1` status and logs are preserved.
- **The 256 read-only proof verifies.** The three evidence blobs on `coord/compute` re-hash exactly
  to `reports/20261212-256-test-release-proof/SHA256SUMS`; `diag.out` records `DIAG_PASS`
  `e28bee5e…` with the clean execution checkout at `70ba7fce`, audited harness `6adf3859`, and the
  sealed completion counts `1725 / 3274 / 0`. That proof is a basis for authorization, not an
  authorization.
- **No Paper B job runs anywhere; the hosts are idle.** deepthought has no Compute tmux session and
  0 `dwong` HTCondor jobs; TASL-7, TASL-2 and all eight Ada RTX 6000 cards have no Paper B process;
  the Ada tmux sessions are the foreign `hfup`/`perm`/`perm2`. The ETP pool advertises no GPU model
  and its only running job is foreign (`friemer`).
- **What is needed:** one coordinator line authorizing a fresh sweep-1 attempt (attempt 2) with the
  **execution checkout as `--paper-root`** and `AR_HARNESS_ROOT` set to the audited harness, then
  `sweep2` T0 and `g5` T1 in the signed order on PASS. Nothing else changed this round.

## Why no retry was made

The signed card and the release draft both put every refusal under "no retry without new
authorization". Report 255's refusal (`ValueError: published origin/main differs from evidence
authority: docs/r1/PLAN.md`) came from offering the legacy 23 Nov audit checkout as `--paper-root`,
not from a sealed byte, pin or row. Report 256 showed the corrected root passes the same integrity
check read-only. Whether to accept that basis is the coordinator's routing decision; Compute did not
convert its own diagnostic into an authorization.

## Queue audit

| Item | State this round | Runnable by Compute? |
|---|---|---|
| `compute/20261212-01` P0 test releases | **blocked**: 255 STOP preserved; retry authorization absent | no |
| `compute/20261210-02` D.3c engineering smoke | blocked: no signed smoke note, no accepted/merged S2 driver, no launch card | no |
| `compute/20261210-01` HPO-REF | closed (completion attempt 2 PASS; final record on main) | — |
| `compute/20261211-01` theory diagnostics | closed (accepted with conditions; addendum and manuscript appendix merged) | — |
| `cluster/20261126-03` pool watch | standing instruction; run this round (below) | yes, done |

No other `2026121*` Compute card exists on `origin/coord/coordinator`. The inherited takeover
`compute/20261126-00` names kit c1 and G.1b; both are closed on `main` (kit c1 `166db0eb`; G.1b
`cbc86fc5`, 460/460 determinism PASS), so `compute/20261126-04` was not applied and neither was
restarted.

## Scene and hosts (read-only)

- deepthought: no tmux session; `condor_q -submitter dwong` 0 jobs; pool 645 slots (618 claimed,
  23 unclaimed), no `CUDADeviceName` advertised; the only running pool job is foreign (`friemer`).
  The TITAN X cards have one foreign 99 MiB process; no Paper B process.
- deepthought2: two L40S cards idle (3 MiB each), no compute apps.
- TASL-7: RTX 4090 48 MiB / 0 %, no tmux, no foreign compute app.
- TASL-2: RTX 4090 353 MiB / 0 % (display overhead, no compute app), no tmux.
- Ada (`ucrtasl`): eight RTX 6000 Ada cards, 5 MiB each except card 7 at 451 MiB, no compute apps;
  the three tmux sessions are foreign. No Paper B job or lease.
- deepthought release root: `sweep1/traindev/RECEIPT.json` only; no test receipt, no `.partial`.

## Active-job check

The journal at `$PAPERB_COMPUTE_STATE/round.json` holds two entries for this task:
`test-release-t0-20261212a` (the 255 attempt, ended `DRIVER_EXIT=1`) and
`test-release-diag-20261212b` (the 256 read-only proof, ended rc 0). Neither is live; deepthought's
tmux list is empty and there is no `dwong` HTCondor job. No duplicate session or job was submitted
this round. The only foreign pool job is `friemer`'s.

## Journal and checks

| Field | Value |
|---|---|
| Intent/submitted | **none** — no submission was made, so no job/run ID exists |
| Scheduler | `condor_q -submitter dwong`: 0 jobs before and after; no Compute tmux session |
| Tests | No code changed, so no suite was due. Read-only checks: authority hashes, `release` scene, queue, hosts and pool |
| Independent review | not applicable to a read-only blocked round; the 255 STOP already needs the coordinator's routing |
| Label/outcome reads | none; no gate, C1 or A4 output was read or printed |

**Decided alone:** ran the standing pool/host watch and read-only checks, re-verified the 256 proof
hashes, and kept the STOP in place. **Not decided alone:** authorizing attempt 2, changing the
release's `--paper-root` contract, or starting `sweep2`/`g5` before the sweep-1 receipt.

## What the next round should check

1. `origin/coord/coordinator` after `eff33b757`: a new `tasks/compute/` card, a retry row in
   `STATE.md`/`AUTHOR.md`, or a commit authorizing attempt 2. If present, run the exact command in
   report 256 from `/work/dwong/test_release_20261212/paper`, then `sweep2` T0 and `g5` T1 under
   the same run order and STOP rule, with new attempt evidence.
2. If still absent, stay blocked and report again; do not re-run the read-only proof as a substitute
   for authorization.
3. D.3c remains blocked on the signed smoke note and an accepted/merged S2 driver; no Compute
   action until a launch card names the attempt root and launch commit.

## Evidence files

`reports/20261212-257-idle-release-blocked/evidence/`:

| File | Content |
|---|---|
| `main_hashes.txt` | main SHA, `release.py`/`release_prerequisites.py`, supersession, A4 record, release-row count |
| `queue_state.txt` | coordinator/compute tips and the only `20261212-*` Compute card |
| `scene_absent.txt` | deepthought release root: no test partition, no `.partial`, traindev receipt only |
| `hosts_pool.txt` | host, GPU and HTCondor snapshot at 13:09–13:10Z |

The per-file SHA-256s are in `SHA256SUMS` next to this report.
