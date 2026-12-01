# Compute report 20261201-01 — a02 admission receipt reviewed; G.5 breakout wave 1 sealed, wave 2 running

**Task.** `compute/20261201-01` (recovery after the 30 Nov worker outage), items 1 and 2.
**Base.** `origin/main` `2365285749674ecb152a1e339e1a6a287b17cea5`.
**Queue.** `origin/coord/coordinator` `597af69ec` (`tasks/compute/20261201-01-recovery.md`; the next card is `compute/20261201-02`).
**Report branch.** `coord-compute-report-20261201-01`, based on `origin/coord/compute` `cf23680fc`.

**Result: no STOP.** The a02 admission receipt is reviewed and accepted (minors fixed), and the
D.3a terminal audit was started under `compute/20261201-02` at `2026-12-01T02:52:38Z`. G.5
`mlgym_breakout_minatar` audits-wave1 was already sealed when this round resumed; campaigns-wave2
is running.

## Found already done at resume (not re-submitted)

- **G.5 breakout audits-wave1** (`compute/20261128-24`): the attempt finished at `2026-11-30T22:18:42Z`
  (`engine_rc 0`, no STOP). `wave_checks_wave1.json` has `stops: []`, `warnings: []`; diagnostics
  report `270/270` label seed runs `ok`, 0 divergent, 0 infrastructure, `gpu_seconds 17993.0`,
  `stop: null`. The attempt is sealed (`out.tar` + `SHA256SUMS`).
- **G.5 breakout campaigns-wave2**: launched at `2026-12-01T02:19:37Z` (journal
  `g5-a2-mlgym-breakout-minatar-campaigns2-20261201`) before this round's first command; it is
  still running and was not duplicated.
- **D.3a a02**: all 49 chunks finalized, `driver_rc=0`, leases released at `2026-11-30T22:11:33Z`.
- **a02 admission receipt**: branch `compute-20261201-01-d3a-a02-admission` @ `96f14b4d8` existed
  unreported and unreviewed; this round verified, reviewed and completed it.

## Item 2 — a02 admission receipt

**Result: PASS.** The receipt affirms the frozen §10 campaign gates:

| Field | Value |
|---|---|
| `ADMISSION.json` sha256 | `6172f10529d2fe6b9132888d9ad8f4d2a19b2e9c2e485c8d2bd376276826547a` (7,542 bytes) |
| Chunks | **49 / 49**, all `chunk_rc=0` in order; all 49 original `SHA256SUMS` seals verify |
| Campaigns | **882** |
| Charged worker runs / failures | **17,368 / 1,615** (1,593 `invalid_config` + 22 `runtime_error`) |
| Pooled rate vs §10 | **9.29871 %** vs **18.53 %** STOP; margin 9.23 pp |
| Run identity | `d3a-prod-20261128-a`, attempt `a02`, one Ada card 7 GPU (`GPU-3719bd35…`) |
| `SHA256SUMS.txt` coverage | 25/25 files `OK`; receipt unchanged |
| `gates.json` sha256 | `b6a1c9fd3d5e619328ff615106abc6413d00761ffb1290b5e2a173be9d579e3e` |
| failure analysis sha256 | `007084414d3de7d302f13649c0c30a211c37cf1944274fcf6e5959e49078accc` |

### Review

- **First review** `compute-20261201-01-d3a-a02-admission-review` @ `5749b3c999a578fe63746ce7e3472a340b29b1a7`:
  **FINAL VERDICT: ACCEPTED WITH MINORS** on `96f14b4d8`.
- **F1 (minor, packaging):** `SHA256SUMS.txt` named `captures/a02/driver.log`, `guard.log` and
  `status.log`, but the repository's `*.log` ignore rule kept them out of the commit, so
  `sha256sum -c` could not pass from a fresh checkout. Fixed on the unit branch by force-adding
  exactly those three files (no content or hash change) in `3a1fc7f5d`; `sha256sum -c` now exits 0.
- **F2 (minor, non-blocking):** the second builder run's byte-identity is attested, not captured.
  Left as documented; the builder is deterministic (`sort_keys`, no timestamp) and the receipt
  digest is unchanged.
- **Re-check** `compute-20261201-01-d3a-a02-admission-review-r2` @
  `32d68e24fd66e5333d6e5ed1b57a3da7cda0b8ed`: **FINAL VERDICT: ACCEPTED WITH MINORS @ 3a1fc7f5d**,
  F1 fixed, 25/25 files OK, `ADMISSION.json` byte-identical.

**Unit branch / tip.** `compute-20261201-01-d3a-a02-admission` @
`3a1fc7f5df7983e74b7388c96eef760b5dfcab4c`. No `r1/` code, signed file or `PLAN.md` changed; no
`r1/tests` run applies. Verification was the 25/25 `sha256sum -c`, the 49 seal checks in the
builder, the 49-chunk monitor run and the independent review.

## Item 1 — G.5 breakout, wave 1 seal and wave 2

| Artifact | sha256 |
|---|---|
| `audits-wave1/chunk-0/attempt-1/out.tar` | `0e96f9e80ec5808e5d3ad750d116a44860a6be35657dc2f30e068922231144f8` |
| `attempt-1/SHA256SUMS` | `0b4cab7147e9446d98045ab07414dd551ea927b3150fef4717db3a46a9fcb2ef` |
| `attempt-1/attempt.json` | `9b3cddf603f8c140d6418381f4de3fe3eac24fcab328fab9732b5e15fcf4d4fd` |
| `attempt-1/diagnostics.json` | `4db629aa59e1b044f4b74199dc92f1688cd8e471bc3eca44183463c4a5ba23a3` |
| `wave_checks_wave1.json` | `17f3f2f8dcc98aead16507c5916f624ad933354064ef175c5d912353e257f2aa` |

`mlgym_breakout_minatar` audits-wave1 is finished and sealed; no re-run. Its wave 1 check has no
STOP, so the node stays on the reviewed wrapper's path. **Running:** campaigns-wave2,
tmux `g5-a2-mlgym-breakout-minatar-campaigns2-20261201`, pane `3670590`, `g5_tasl.py` `3670604`,
`audit_g5` `3670964`, attempt
`/home/dowling/r1_tracks/t1_tasl/runs/c3_t1_labels_20261128/mlgym_breakout_minatar/campaigns-wave2/attempt-1`.
Next: on `NODE_EXIT=0`, run the wave-2 check, seal, then `audits-wave2`; after that node 7
`mlgym_houseprice`, then `autoresearch_fixedtokens`, then addenda 1–4 in spec order.

## Running elsewhere / blocked

- **Running:** G.5 breakout campaigns-wave2 (IDs above).
- **Running under `compute/20261201-02`:** D.3a terminal audit, deepthought detached watcher
  `2462496`, GO `2026-12-01T02:52:38Z`, `run_pid 2842844`, checkout
  `/work/dwong/d3a_audit_20261130/paper-d3a-terminal-audit-20261201-a` @ `c577cd8f`, staged
  `staged-20261201-a` (seal `458c38408f300981b63461188f20d0f0cb4e5fa3bcbde9484ac050e718869867`).
- **Blocked / waiting:** D.3a terminal audit was blocked only on the admission review, now removed.
  Paper C (b) reissue waits for the audit to clear deepthought (Paper B priority; its workers run
  there); Ada card 2 is free and leased, but no worker host is available while the audit runs.
- **Idle:** TASL-2 CPU outside G.5; TASL-7; Ada cards other than 2 are held by other users;
  deepthought is now the audit host.

## Decided alone

- Fixed F1 on a follow-up commit rather than amending the reviewed unit commit; used a new
  `-review-r2` branch rather than force-pushing the published review branch.
- Did not re-run the finished breakout audits-wave1 or re-submit campaigns-wave2.
- Left F2 as the documented non-blocking minor rather than regenerating the receipt and its
  manifests.

## What happens next

`compute/20261201-02` is already in progress: the audit was submitted after its independent
review and the pre-GO checks (authority PASS at `236528574`, runtime PASS, load 1.35/40, no live
audit, no lease). Its own report will carry the staging/transfer evidence, GO records and the
Paper C (b) disposition.
