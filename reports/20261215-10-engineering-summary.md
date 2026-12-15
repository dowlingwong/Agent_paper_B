# `compute/20261213-10` — D.3c smoke engineering summary sealed (acceptance gaps closed); independent review

**Task.** `compute/20261213-10` (D.3c engineering smoke follow-up, coordinator card
`tasks/compute/20261213-10-d3c-launch.md` on `origin/coord/coordinator` `9c50ec6a4`, section
"15 Dec ~06:20 — launch-08 validation: VALID WITH GAPS (reviewer 4e493635); close the smoke", item 1).
**Status.** Sealed engineering summary delivered; independent review **ACCEPT WITH MINORS** (review branch
commit `3f48044b5`; three non-blocking documentation clarifications applied in the follow-up report commit;
evidence seal unchanged); no smoke rerun, no protected read, no signed file/pin changed. `ENGINEERING_ONLY`, `evidence_authority = false`.
**Base SHAs at start.** `origin/main` `4b34b38c5e3403462ad969cc10eeb641ac64d4d1`; `origin/coord/coordinator`
`9c50ec6a4451abd456649ea7d9e9f9be24a132f5`; `origin/coord/compute` `756d8c7af5e06b922e610ebec988af659db61e49`;
planning revision `codex/paper-bc-restart-dec13` `d24a0159efe51d4ca382e2299a9fb592050d93fa`.
**Deliverable branch.** `compute-20261215-10-engineering-summary`, clean worktree
`$PAPERB_COMPUTE_STATE/wt-report-engineering-summary-20261215a` (base `756d8c7af`).

## Result (five lines)

- **The single sealed engineering summary is written and sealed:** `evidence/D3C_SMOKE_ENGINEERING_SUMMARY_20261215.md`
  sha256 `5cd0148c62f4608b429c6c7895708f9de8b9858cd77aceb6be31d4ee67b61e16`, binding the root seal digest
  **`1cd1566de0a5935ce6cfa9e03de5a0ed0dd5c178238e65c00233a67ce1d5a71e`** (21,614 entries; `sha256sum -c`
  exit 0 at `2026-12-15T05:20:51Z`) and `smoke-summary.json` `c792f2d1…`.
- **Reviewer 4e493635 gaps closed in that file:** §4.2 line verbatim "calls 21–80 are beyond the G.5 training
  index range"; §4.5 desk margin-reference assessment (same keep interface/accounted runs; the existing
  `LadderController` threshold carrier; prospective dev-only source; comparability; 36 extra campaigns /
  ≈19.4 GPU-h cost if added; recommendation not to add; no smoke-output fit; no performance claim);
  proposal overhead, sidecar inference, idle overlap, active sidecar time, CIFAR/Breakout preflight
  cross-reference and per-attempt held GPU-h with staging/failed attempts listed.
- **Figures (recomputed from the sealed smoke summary):** proposal overhead 263 intervals,
  **2,554.381 s total, mean 9.712 s, median 8.913 s** (6.599–20.520 s); sidecar inference 48 intervals
  **10.705 s total, median 0.0918 s** (47 campaign intervals 4.232 s; fixture warm-up 6.472 s); idle overlap
  **0**; active sidecar time **10.705 s** timed service / residence ≈4,855 s inside the TASL-2 lease
  (counted once per physical card); sidecar peak **9,338 MiB** in smoke.
- **GPU-hour accounting reconciled and corrected.** Attempt 8 = 4,865.366575 s TASL-2 + 7,458.441205 s
  TASL-7 = **3.4233 GPU-h**; exact recorded lease sum excluding the 0.6184 GPU-h staging session is
  **12.9463 GPU-h** (prior rounded chain 12.9418); **including the staging lease as note §3 requires =
  13.5647 GPU-h** (13.5716 with the 25 s workerpeak measurement). Staging/failed attempts 1–8 are listed in
  the summary; attempts 1–3 shared one continuous TASL-7 proposer lease (3.9025 GPU-h).
- **Independent review: ACCEPT WITH MINORS** (no blocking or major findings; reviewed tip `deee36e57`,
  review branch `review-20261215-10-engineering-summary` @ `3f48044b5de1de17e58f48a031058599ebebb9e9`,
  `REVIEW.md` sha256 `bf0a1ef339abeeab8c726b5ec219a198d29fde412bdd8431ee96e51de6be4854`); the production
  pre-declaration rebind still follows after the coordinator records the smoke result row.

## Evidence and hashes

Sealed directory `reports/20261215-10-engineering-summary/evidence/`; `SHA256SUMS` covers every file and
verifies with `shasum -a 256 -c SHA256SUMS`. `SHA256SUMS` itself sha256: see table (computed after sealing).

| Item | SHA-256 |
|---|---|
| `D3C_SMOKE_ENGINEERING_SUMMARY_20261215.md` (one sealed summary file) | `5cd0148c62f4608b429c6c7895708f9de8b9858cd77aceb6be31d4ee67b61e16` |
| `stats.json` | `2fcc848b9f3f79e83b094f5703ff7b9a500bd04511e12952a209e2de3087c007` |
| `lease-accounting.json` | `66b31558c43eeb3599a84c69dc07f3ac6d332d107f71db53291ba17defab5218` |
| `root-seal-verification.txt` | `11201afdebec6a528ffe892c34348b3f06e9ee2e15b1f668fc8b088a13b22868` |
| `desk-margin-check.json` | `9560ee9a7fd8237bab7b7d07d8538b920e6ae73435de6ee34e59d58678612381` |
| `SHA256SUMS` (outer seal of the evidence dir) | `e8d2172583ab694bdc19b83e6c8ecaabf6fcde573dccf5e488b67c5ef9b58f8a` |
| Root seal `SHA256SUMS` digest (bound) | `1cd1566de0a5935ce6cfa9e03de5a0ed0dd5c178238e65c00233a67ce1d5a71e` |
| `smoke-summary.json` | `c792f2d11d94999161709cd6805e7a89588fe414597cb2f27c2e0b800c76388f` |

Cross-reference: the CIFAR-10/Breakout node preflights and 144-campaign projection are delivered on branch
`compute-20261215-10-projection-preflight`; the sealed engineering summary binds their findings
(CIFAR peak 1,110 MiB > old 1,024 MiB reserve; Breakout `jax312`; co-residence PASS; projection 77.68 GPU-h
central; reporting line `max(150, projection) = 150 GPU-h`).

## Independent review

**Verdict: ACCEPT WITH MINORS** — no blocking or major findings. Independent reviewer branch
`review-20261215-10-engineering-summary` @ `3f48044b5de1de17e58f48a031058599ebebb9e9` (fresh reviewer, did
not write the deliverable); reviewed deliverable tip `deee36e57d2e5ce6034862500e7cc038a1bec4b5`;
`REVIEW.md` copied to `reports/20261215-10-engineering-summary/REVIEW.md`, sha256
`bf0a1ef339abeeab8c726b5ec219a198d29fde412bdd8431ee96e51de6be4854`. The reviewer independently recomputed
the smoke figures, lease accounting (13.5647 with staging / 12.9463 excluding / 12.9418 prior rounded),
desk-margin assessment, fixture/T1-constants matches and policy compliance.

Three non-blocking documentation minors were addressed in the follow-up report commit (evidence seal and
sealed summary unchanged; reviewed tip remains `deee36e57`):
- **M1** added the `SHA256SUMS` self-hash to the hash table above.
- **M2** clarified that attempts 1–3 rows in the summary's GPU-hour table are worker-only two-card totals;
  their shared continuous TASL-7 proposer lease (3.9025 GPU-h) is the separate row, and all cumulative
  totals include it. No figure changed.
- **M3** noted the ≈4,855 s sidecar residence is approximate: `sidecar.log` creation `02:42:00Z` is
  consistent with the committed driver-log times (`02:41:37Z` wrapper start, `02:42:13Z` first admission
  observation, `04:02:53Z` last launch.json write, `04:02:56Z` driver rc 0); it is bounded by the
  4,865.366575 s TASL-2 worker lease and does not change any GPU-hour total.

## Running, idle and blocked

- **Running (ours):** none. Both preflight tmux jobs on TASL-2 ended cleanly (`d3c-node-preflight-20261215a`
  at `05:19:05Z`, `d3c-node-preflight-cifar-20261215b` at `05:19:50Z`); no remote job, lease or process
  remains. The failed CIFAR preflight attempt 1 and corrected attempt 2 are both preserved on the host and
  in the projection evidence.
- **Idle/next ready:** after review, this summary and the projection are delivered; coordinator records the
  smoke result row and prepares the production pre-declaration rebind. The non-blocking release-watchdog
  fd/heartbeat follow-up remains for the next round if no higher-priority card appears.
- **Blocked:** production D.3c launch waits on coordinator smoke result row, production pre-declaration
  rebind → tier-E review → author signature → separate launch note. No action from Compute until then.

## What happens next

1. Fresh independent review of this branch; then copy the review file into the report directory and record
   its verdict/branch/tip here (a follow-up commit on this report branch; the reviewed deliverable tip is
   the commit before the review copy).
2. Coordinator binds the reviewed engineering summary, smoke-summary hash, root seal digest and reviewed
   projection in the D.3c smoke result row; informs the author that cumulative held GPU time is ≈13.56
   GPU-h including staging (≈12.95 excluding staging), more than twice the 6.2 GPU-h reporting threshold
   already reported at attempt 5.
3. Production pre-declaration rebind uses final commits and preflight findings (CIFAR worker reserve
   ≥1,110 MiB, Breakout `jax312`, reporting line 150 GPU-h); tier-E review and author signature follow.

## Decided alone

Recomputed figures from the sealed summary instead of copying rounded report values; corrected the
cumulative lease accounting to include the staging lease as the note requires; recorded the 25 s workerpeak
measurement separately; did not change any signed file, pin, receipt, smoke result or host state.
