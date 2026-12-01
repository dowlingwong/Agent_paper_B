# Compute report 20261201-02 — D.3a terminal audit running; Paper C (b) held behind it

**Task.** `compute/20261201-02` (signed launches: D.3a terminal audit and Paper C (b) reissue).
**Base.** `origin/main` `2365285749674ecb152a1e339e1a6a287b17cea5`.
**Queue.** `origin/coord/coordinator` `597af69ec`.
**Report branch.** `coord-compute-report-20261201-02`, based on `origin/coord/compute` `fb91b7939`.

**Result: D.3a terminal audit RUNNING on deepthought; no STOP at launch.** The a02 admission
receipt prerequisite was reviewed and accepted in `compute/20261201-01` (unit tip `3a1fc7f5d`,
review `5749b3c99`, re-check `32d68e24`). Audit authority and runtime checks both PASS at the
current published main; GO was released at `2026-12-01T02:52:38Z` through the detached watcher.
**Paper C (b) was deliberately not launched**: its worker root is deepthought, which the signed
task card excludes while the D.3a audit is staged or running (Paper B priority). No duplicate
C(b) attempt exists.

## D.3a terminal audit — launch record

| Field | Value |
|---|---|
| Signed authorization | `docs/r1/authorizations/d3a_audit_20261130.md`, sha256 `8e4d206ac68faf0ae8b082ad40a1ceb182602faf6e43a64079f44a3cfd046ef7` |
| Audit code | `c577cd8fa2dde81354b6bc439d00d5f47b3e5a31` (clean checkout; review sha `391b4c80231de1a86d43e502a693720730771b1a58d7e0d67c653df1f767f2c0`) |
| Admission | reviewed receipt sha256 `6172f10529d2fe6b9132888d9ad8f4d2a19b2e9c2e485c8d2bd376276826547a` (17,368 charged / 1,615 failures = 9.29871 %) |
| Staged inputs (Ada) | `/data1/zli538/paperb_d3a_20261129/work/d3a-a02-audit-inputs-20261201-a`; seal `458c38408f300981b63461188f20d0f0cb4e5fa3bcbde9484ac050e718869867`; 8,838 files |
| Staged inputs (deepthought) | `/work/dwong/d3a_audit_20261130/staged-20261201-a`; transfer verified 8,838/8,838 files, same seal |
| Transfer | Ada → Mac relay → deepthought tar stream, `2026-12-01T02:47:17Z`; `sha256sum -c` exit 0 |
| Authority check | PASS against published main `236528574`; PLAN `746c3f6f…`, campaign note `80e65daf…`, rev 7 `25960536…`, addendum `8e4d206a…` |
| Runtime check | PASS: harness `9bb416805175149eb87b71f28d77530572aa4bce`, audit Python `3.13.15`, campaign Python `3.11.12`, 40 CPUs, 16 single-thread workers |
| Watcher | `2462496` (detached `watch.sh`), alive since 30 Nov |
| `run.sh` sha256 | `7316635a181423af3e169a0992e3db06a8b4c2597c2a0682b76eda4d07433a92` |
| GO | `2026-12-01T02:52:38Z` (`GO.20261201T025238Z`); pre-GO load 1.35/40, 499 GB available, no live audit and no audit lock |
| Run PID / log | `2842844`; `/work/dwong/d3a_audit_20261130/run.20261201T025238Z.out` |
| Checkout | `/work/dwong/d3a_audit_20261130/paper-d3a-terminal-audit-20261201-a` @ `c577cd8f`, four authority overlays from published main |
| Output / scratch | `/work/dwong/d3a_audit_20261130/out-d3a-terminal-audit-20261201-a`, `scratch-d3a-terminal-audit-20261201-a` |
| `PREFLIGHT.json` | sha256 `5b25c7087c11a24a6d699188d2d14016e50e879acf2aabb05c31ff2a0d0cc015`, written 03:54Z |
| Prelaunch / first samples | `cotenancy.log` sha256 `b3950a57abeb84ca9a7e333f4e0aff3631107373a29e543ccc72aa7460c0ee21`; first `during` samples `our_workers=16`, `load1` 12.4–14.7, `free_for_others=40`, `ok=true` |
| First audited group | `A0__digits_mlp__r0` (16 workers; 36 JSONL part files by 02:56Z); no STOP, no error line in the run log |

The audit is CPU-only. The campaign's D.3a GPU-hour figure was 23.5 GPU-h at the 42/49
snapshot and remains far below the 140 GPU-h reporting threshold; the audit adds no GPU hours.
The launcher writes `cotenancy.log` every five seconds; a free-for-others value below 10 during
dispatch is a sealed STOP, and a prelaunch breach defers the launch. The watcher writes
`run.exit` on completion; `COMPLETE.json` must show 882 campaigns and seven groups, with a
verified `SHA256SUMS`, before the G7 handoff.

## Paper C (b) reissue — disposition

Signed artifacts verified on published main:

| Artifact | sha256 |
|---|---|
| `docs/r1/authorizations/paperc_measure_b_20261127.md` | `e4a3e2b6aa45cec5aef8d120af23da0b7d1d28d18545570d217103aabdaf4c7d` |
| `docs/r1/proposals/PAPERC_MEASURE_B_RUN_SPEC_REISSUE_20261130.json` | `355758cc57de8fa7f353caa2302a8f977a43c39ebaed7890600cf1fc112a490f` |
| `paperC/seeds/registry_v1.json` | `e1f57ddd7d4c627fcbf9e5548b169efd4f890e8708a56c75b5461b5179fdc733` |

Ada card 2 (`GPU-f439cca8…`) was free at `02:44:48Z` (5 MiB used of 49,140 MiB) and its lease is
present, so the proposer side is available. **Not launched** because the signed card says
"Not on deepthought while the D.3a audit is staged or running", and the C(b) worker root needs
deepthought. The next round launches it only after the audit has exited and been reviewed, or
under a later coordinator decision. At launch the operator still must: `git fetch` before each
root, put the signed venv `bin` first on `PATH`, set the four one-thread caps, match CLI paths to
the spec, use route R1 (Mac two-hop, `caffeinate`), and re-check the Ada card 2 lease, server
owner/PID, GPU UUID, both loopback listeners and the endpoint digest.

## G.5 — running elsewhere

`mlgym_breakout_minatar` campaigns-wave2 is running on TASL-2 (tmux
`g5-a2-mlgym-breakout-minatar-campaigns2-20261201`, pane `3670590`, `g5_tasl.py` `3670604`,
`audit_g5` `3670964`; attempt `.../campaigns-wave2/attempt-1`). It was not touched or duplicated.
Next: on `NODE_EXIT=0`, run the wave-2 check, seal, then `audits-wave2`; then node 7
`mlgym_houseprice`, node 8 `autoresearch_fixedtokens`, and addenda 1–4 in spec order.

## Tests / review

- No `r1/` code changed in this unit; no `r1/tests` run applies.
- Staging verification: `sha256sum -c SHA256SUMS` on Ada and on deepthought, both exit 0, seal
  `458c3840…` both sides.
- Authority check: `_authority` PASS (published main `236528574`, code commit `c577cd8f`, review
  sha `391b4c80…`, PLAN row binding, addendum key block, P11 pins).
- Runtime check: `_runtime` PASS (e1 environment basis, clean pinned harness, 40-CPU layout,
  thread caps).
- Admission review: **ACCEPTED WITH MINORS @ 3a1fc7f5d** (review `5749b3c99`, re-check
  `32d68e24`; F1 fixed, F2 documented).

## Decided alone

- Kept the stable name `d3a-terminal-audit-20261201-a` in the attempt suffix, checkout, output and
  scratch directory names so the next round can find the work even after an SSH drop.
- Staged on Ada from a clean `c577cd8f` worktree of the existing repository (`git worktree add`),
  not from a branch tip.
- Transferred the 53 MB / 8,838-file staging tree through the Mac relay because Ada and
  deepthought share no filesystem and direct exec sessions are intermittent.
- Did not launch Paper C (b) while the audit is running, per the signed card's deepthought
  exclusion; did not start a second G.5 job.

## What happens next

1. **D.3a audit:** check `run.exit`, `run.20261201T025238Z.out`, `out-…/COMPLETE.json`,
   `SHA256SUMS`, `PREFLIGHT.json`, `cotenancy.log` and all three `Y_*.jsonl` plus
   `g7_rows.jsonl`. A co-tenancy breach or a failed/non-finite seed is a sealed STOP and is
   reported at once. On exit 0 and a reviewed seal, hand off to G7.
2. **Paper C (b):** launch only after the audit clears deepthought, with the signed note/spec and
   route R1; report the new attempt id and root lock.
3. **G.5:** wave-2 exit → wave-2 check/seal → `audits-wave2`; then the remaining node and addenda.
