# `compute/20261213-10` — CIFAR-10/Breakout node preflights PASS; 144-campaign projection 77.68 GPU-h; reporting line 150 GPU-h

**Task.** `compute/20261213-10` (D.3c engineering smoke follow-up, coordinator card
`tasks/compute/20261213-10-d3c-launch.md` on `origin/coord/coordinator` `9c50ec6a4`, section
"15 Dec ~06:20 — launch-08 validation: VALID WITH GAPS (reviewer 4e493635); close the smoke", item 2).
**Status.** Delivered; independent review ACCEPT WITH MINORS (review branch commit 42a326b8e; four
non-blocking minor documentation fixes applied in the follow-up commit on this branch); no production
launch, no protected read, no signed file or pin changed. `ENGINEERING_ONLY`, `evidence_authority = false`.
**Base SHAs at start.** `origin/main` `4b34b38c5e3403462ad969cc10eeb641ac64d4d1`; `origin/coord/coordinator`
`9c50ec6a4451abd456649ea7d9e9f9be24a132f5`; `origin/coord/compute` `756d8c7af5e06b922e610ebec988af659db61e49`;
planning revision `codex/paper-bc-restart-dec13` `d24a0159efe51d4ca382e2299a9fb592050d93fa`.
**Deliverable branch.** `compute-20261215-10-projection-preflight`, clean worktree
`$PAPERB_COMPUTE_STATE/wt-report-projection-20261215a` (base `756d8c7af`).

## Result (five lines)

- **Node preflights on TASL-2 PASS under our own `gpu0.lock` / `cpus-0-3.lock` (engineering only, no
  protected read).** CIFAR-10 (`torch312`, 1,950 steps, 3 seeds): mean train **2.621 s**, peak **1,110 MiB**
  (402 idle + 708 incremental), torch allocated 214,266,880 B / reserved 236,978,176 B. Breakout
  (`jax312`, 2,000,000 env steps → 2,000,064, 3 seeds): mean train **22.826 s**, peak **952 MiB**
  (incremental 550). No validation/test logits or metric requested; protected reads 0.
- **Production-blocking preflight finding:** CIFAR peak **1,110 MiB exceeds the smoke worker reserve
  1,024 MiB by 86 MiB** → production admission needs worker reserve **≥1,110 MiB**; **Breakout requires
  `jax312`**, not `torch312`. Both co-reside with the pinned A5 sidecar: available 14,802 MiB; CIFAR
  requires 12,518 (spare 2,284 MiB PASS); Breakout requires 12,360 (spare 2,442 MiB PASS). Sidecar measured
  once (node-independent): peak 9,748 MiB total = 402 idle + 9,346 incremental; incremental within 9,360 MiB reserve by 14 MiB (total ≤ 402+9,360=9,762); health digest
  `a27ed3f1…`; 3 fixture forecasts 6.432 s warm-up then 0.078/0.078 s; 12 finite normalized bins.
- **144-campaign projection:** **77.68 GPU-h central** (conservative attempt-8 rate scaled by node wall:
  CIFAR 16.21 + FMNIST 20.54 + Breakout 40.93), **61.89 GPU-h** lower (one launch staging amortized),
  **133.74 GPU-h** full-call-cap all-Breakout sensitivity. **Reporting line = max(150, 77.68) = 150 GPU-h**
  (report under R1-NO-TIMEOUT (3), not a STOP).
- **Failed CIFAR attempt 1 preserved/disclosed:** first detached job
  (`d3c-node-preflight-20261215a`) failed 3/3 at `import ar_data` after `ar_isolated.Worker.__init__`
  removed the node dir from `sys.path` (rc=1, ~1 s each, 0 GPU work); corrected script ran in
  `d3c-node-preflight-cifar-20261215b` and passed 3/3. Logs/samples/rc of both attempts are in evidence.
- **Job IDs:** `d3c-node-preflight-20261215a` (tmux session, pane %32, pane_pid 3489832, 05:17:27–05:19:05Z);
  `d3c-node-preflight-cifar-20261215b` (tmux session, pane %33, pane_pid 3492924, 05:19:41–05:19:50Z);
  remote root `/home/dowling/r1_tracks/d3c_node_preflight_20261215a` preserved; preflight lease total 107 s
  = 0.0297 GPU-h, separate from smoke attempt leases.

## Evidence and hashes

Sealed directory `reports/20261215-10-projection-preflight/evidence/` (49 files in `SHA256SUMS`, including
all raw scripts/logs/samples/rc/manifests under `node-preflight/`).

| Item | SHA-256 |
|---|---|
| `D3C_144_CAMPAIGN_PROJECTION_20261215.md` | `f5051ff18471f2a8147751f343c6967455c3d9e42dceb8d31704c838f0a73955` |
| `projection.json` | `282cce4c61d21e023c1788aa5dd219b3b12a90efb805e8e2f78d9583adae69db` |
| `node-preflight-summary.json` | `8987d6e45806b467400cb95978b1a0a74daef99d754430a4f945ba0979bcbe07` |
| `node-preflight/scripts/measure_worker_cifar_v2.py` | `812192cdb9a7bfd4f33c3978148ba816a3357876b737c64a75a0ea620b61131b` |
| `node-preflight/scripts/measure_sidecar.py` | `f356a192abd02a2d2c354aa7f62a88bd5fb727ab716ec7c25f4dbe3332c9995b` |
| `SHA256SUMS` | `98edfce752066855432a23d752390d2391c6f784636838f710ec88edfb109da7` |

Cross-reference: the sealed smoke engineering summary is on branch
`compute-20261215-10-engineering-summary` (`D3C_SMOKE_ENGINEERING_SUMMARY_20261215.md` sha256
`5cd0148c62f4608b429c6c7895708f9de8b9858cd77aceb6be31d4ee67b61e16`, root seal digest
`1cd1566de0a5935ce6cfa9e03de5a0ed0dd5c178238e65c00233a67ce1d5a71e`).

## Independent review

**Verdict: ACCEPT WITH MINORS** — no blocking or major findings. Reviewer branch
`review-20261215-10-projection-preflight` @ `42a326b8e2004e7d6c7a0b4ad0515ca1cf10916e` (independent
reviewer, did not write the deliverable); reviewed deliverable tip `d47ac549bf5f3f0cfc31b94050ec7e7d11bac0d4`;
`REVIEW.md` copied to `reports/20261215-10-projection-preflight/REVIEW.md`, sha256
`a96bbf3a4cf8b9f048c251dde6abf7854e919c2696d2966886a3e81b414c9c7d`. The reviewer independently verified
the 49/49 seal, all raw logs/samples/manifests, fit arithmetic, projection arithmetic and policy limits.

Four non-blocking minors, applied after the reviewed tip in the follow-up commit carrying this report
(no substantive value, fit, projection or policy conclusion changed; the sealed evidence was re-sealed
and its new hashes are the table above):
- **M1** corrected the report hash typo for `measure_worker_cifar_v2.py` (64 hex chars ending `b61131b`).
- **M2** corrected the stale `node_preflight_summary_sha256` embedded in `projection.json` to the sealed
  `node-preflight-summary.json` hash `8987d6e4…`.
- **M3** clarified sidecar wording: incremental `9,346 MiB ≤ 9,360 MiB` reserve (14 MiB margin),
  equivalently total `9,748 ≤ 402 + 9,360 = 9,762`.
- **M4** renamed `fit_at_old_reserve_1024` to `fit_with_recommended_reserve_1110` and added explicit
  `fit_with_old_reserve_1024_verdict = FAIL (shortfall 86 MiB)`.
Cosmetic reviewer notes were checked; totals remain computed from unrounded values (central 77.68,
lower 61.89, sensitivity 133.74 GPU-h). The failed CIFAR attempt-1 logs/rc remain preserved as
disclosed; `mlgym_fmnist.worker_peak_mib = 990` is an advisory cross-reference to the earlier sealed
FP16/FMNIST workerpeak report, not used in any arithmetic.

## Running, idle and blocked

- **Running (ours):** none; both preflight jobs ended, no lease/process remains on TASL-2; TASL-7 untouched
  (idle, no proposer). No new HTCondor job.
- **Idle/next ready:** after review, the projection is ready for the coordinator's smoke result row and
  production pre-declaration rebind. Non-blocking release-watchdog fd/heartbeat follow-up remains.
- **Blocked:** production D.3c launch waits on coordinator smoke row → production pre-declaration rebind →
  tier-E review → author signature → separate launch note. No action from Compute until then.

## What happens next

1. Fresh independent review of this branch; copy review into report evidence and record verdict/branch/tip.
2. Coordinator records the smoke result row binding this projection and the engineering summary; informs
   the author of the cumulative GPU-hour correction; then rebinds the production pre-declaration with the
   final commits and the preflight findings (CIFAR reserve ≥1,110 MiB, Breakout `jax312`, reporting line
   150 GPU-h) for tier-E review and signature.
3. Next round checks the queue after these reports; no production work starts without its signed note.

## Decided alone

Chose TASL-2 and our own leases for the engineering preflights; copied node trees to a new root (left
launch-08 checkouts/signed dirs untouched); ran train-only worker measurements and stopped before any
metric/logits/act_logits request; measured the node-independent pinned A5 service once; preserved and
disclosed failed CIFAR attempt 1, then reran corrected under a new stable key; recorded intents before both
submissions and used stable session/root names; did not launch production or change any signed file/pin.
