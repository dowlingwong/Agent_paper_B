# Compute round 20261130-22 — D.3a 39/49 at 11.41 %; G.5 `mlgym_breakout_minatar` campaigns-wave1; deepthought exec still stalls; terminal audit still blocked

**Tasks:** `compute/20261130-17` (closed by the coordinator; recorded here for the report trail), the
standing `compute/20261128-24` (G.5 main run) and `compute/20261129-22` (D.3a a02 monitoring).
**Base:** `origin/main` `63a66ed20e938236ffd7df26c0977bb8916b5bcf` (30 Nov 17:55 CET, which merges
`compute/20261130-17`). **Queue:** `origin/coord/coordinator` `c8e4e2af9` (17:50 CET); no Compute
card after `-17`. **Report branch:** `coord-compute-report-20261130-22`, based on
`origin/coord/compute` `85a4786f6` via `4e0251ad0`; this round also puts the round-21 side-branch
report on `coord/compute` for the first time.

**Result: no STOP.** D.3a is 39/49 with all `chunk_rc=0` and 11.41 % charged failures, below the
18.53 % STOP, and no 49/49 projection crosses it. G.5 `mlgym_fmnist` audits-wave2 is sealed clean and
`mlgym_breakout_minatar` campaigns-wave1 is at 68 of 84 run records. Deepthought SSH *exec* still
stalls; SFTP and the detached runner (`watch.sh`, pid `2462496`) are healthy. The D.3a terminal audit
remains blocked on the G6 production launcher (`local/20261130-21`, ACCEPTED at `c577cd8f`, not on
`main` at 17:05Z) and on the author's addendum signature. The round later submitted the next G.5 job
(`mlgym_breakout_minatar` audits-wave1); see the update at the end of the G.5 section.

## `compute/20261130-17` — closed and merged

- **Merge:** `63a66ed20` — "Merge compute-20261130-17-deepthought-access (54313177): deepthought SSH
  exec stalls are host-side; detached audit runner in place; D.3a audit conditions at the snapshot;
  FINAL ACCEPTED WITH MINORS @ 7fd8b220 (R2; R1 NOT ACCEPTED at 2ffa1701)".
- **Branch tip:** `54313177a` (review commit; record reviewed at `7fd8b2206`); **base**
  `09c327977fd91a5d67409a6c206bc9aad95fbbcf`. Scope is the report directory only (23 files; no
  `r1/` code change).
- **Review:** fresh independent reviewer. Round 1 **NOT ACCEPTED** on F1 (the free-core check
  hard-coded a 16-worker offset while 0 audit workers ran). Re-check **ACCEPTED WITH MINORS** at
  `7fd8b2206`; F1 is fixed (16:04Z samples `cpus=40, our_workers=0`, 13.96–14.40 free cores, all
  ≥ 10) and the PASS survives. F2–F8 are non-blocking provenance, wording and hygiene minors; they
  were left as recorded because the unit was accepted and merged.
- **Required hashes:** `RECORD.md` `8a672ada5c235cd04f9e0c949e6922e905be22a7584c5a40b01cb2e443641b11`;
  `COMMANDS.md` `1ad397b7f99451c0557512e7943c1e6106985a8c02d1dd8acb436aa1c55383f3`;
  `SHA256SUMS.txt` `ef193b77b80e64125bbb9faf56db90e395b33a3c4faad87435016395a7419795`;
  `captures/cotenancy.log` `5a64884f213ac11d87bab01e616dabd16371a174ccd4b968e0cb50c373e15d8e`.
- **Tests/checks:** `shasum -a 256 -c SHA256SUMS.txt` 20/20 in the worktree and in a clean
  `git archive HEAD`; the fix commit passes `git diff --check`; docs-only, so no `r1/tests` run. No
  evidence run, label or evaluation read was started by the record.

## D.3a a02 — 39/49, 11.41 %, no projection crosses 18.53 %

**Snapshot:** `2026-11-30T17:04:50Z`; reviewed analysis script
`docs/r1/reports/d3a_audit_window_20261130/captures/d3a_analysis.py` sha256
`426d7fc01813a882c502e5591502607c1b2e294d715f1ec9bd88a34df39b498f` (reused from `-09`); `chunks.tsv`
sha256 `2114b8817cc5757e7ad5acedfd58adb9646b93e34f0a56bebb3601c8f0d1b2f4`; `driver.log` sha256
`37329ce41cc2be63a863cbeeea615b8799e83f069924cd6d1a0908b89585e5ad` (live, grows).

| Field | Value |
|---|---|
| Finalized chunks | **39 / 49**, all `chunk_rc=0` |
| Current chunk | **40** `EGATE__openml_sonar__r0`, started `17:01:43Z` |
| Campaigns / charged runs | **702 / 13,856** |
| Charged failures | **1,581** (1,559 `invalid_config` + 22 `runtime_error`) = **11.4102 %** vs the **18.53 %** STOP |
| Precheck rejections | 154 `proposal_precondition_failed` (not charged), plus 846 other failed records outside the charged definition |
| By node | `digits_mlp` 0/2,484; `openml_breast_w` 439/2,484 (17.67 %); `openml_climate` 298/2,480 (12.02 %); `openml_credit_approval` 350/2,484 (14.09 %); `openml_ionosphere` 283/2,484 (11.39 %); `openml_sonar` 211/1,440 (14.65 %) |
| GPU-hours | **22.512** vs the 33.8 projection / **140** reporting threshold (16.1 %) |
| Projections to 49/49 | P1 **9.975 %**, P2 **9.879 %**, P3 **11.410 %**; none crosses 18.53 % |
| Chunk 49 seal | 10 chunks left; last-10 durations mean 34.4 min / median 38.6 → **~22:55Z (mean) to ~23:35Z (median)**, later than the earlier 22:13Z central |
| Infra | no chunk rerun; `llama-server` 2017115 resident; GPU `GPU-3719bd35…` (card 7) |

## G.5 — `mlgym_fmnist` sealed; `mlgym_breakout_minatar` campaigns-wave1 running

**`mlgym_fmnist` audits-wave2** finished `NODE_EXIT=0` at 16:24:53Z. Attempt sealed at 16:25:40Z
(`out.tar` `49ebb231…`); node sealed at 16:25:55Z. `1,040/1,040` rows: 1,020 `ok`, 20
`divergent`, 0 error (520 label + 520 evaluation seeds). `wave_checks_wave2.json` (sha256
`f60c7598…`) has `stops: []`, `warnings: []`. `gpu_seconds` 14,555.5 = **4.043 GPU-h** for this
audit chunk.

**`mlgym_breakout_minatar` campaigns-wave1** (launched 16:26:14Z): tmux
`g5-a1-mlgym-breakout-minatar-campaigns1-20261130`, pane `3256618`, `g5_tasl.py` `3256631`,
campaign engine `audit_g5` `3256946`; attempt
`/home/dowling/r1_tracks/t1_tasl/runs/c3_t1_labels_20261128/mlgym_breakout_minatar/campaigns-wave1/attempt-1`;
server record sha256 `8069cc5588e9e02246f98d370eb34c4fd0923a9014adcad4f6841019f13e7721`; node log
`_logs/mlgym_breakout_minatar-20261130T162614Z-3256618.node.log`. Four instances × (20 trials +
baseline) = 84 run records: **68 done** — instances 1–3 complete (21/21 each), instance 4 at 5/21.
At the 17:07Z snapshot it had 70/84 run records.

**Update 17:20Z — campaigns-wave1 finished clean and audits-wave1 launched.** `NODE_EXIT=0` at
17:16:42Z; the wrapper auto-sealed the attempt (17:17Z): `out.tar` 109,363,200 bytes, `job_record.json`,
`diagnostics.json`, `SHA256SUMS`; `{"ok": true}`. Campaign diagnostics: 80 proposals, **60 ran**,
7 kept, 18 duplicates, 2 refused, 0 invalid, 0 divergent-in-campaign, 0 infrastructure-final, 0
`ledger_stops`; `gpu_seconds` 3,053 = **0.848 GPU-h**. Four ledgers.

The first `audits-wave1` submission (`g5-a1-mlgym-breakout-minatar-audits1-20261130`, session
`3298388`) ended at its preflight with **`STOP: fetch published main before launch`** (the launch
checkout's `origin/main` was `09c327977`; published main was `63a66ed2`). No attempt directory and no
job were created. Fixed by `git fetch origin` in the launch checkout: `origin/main` → `63a66ed2`;
checkout `HEAD` stayed at the pinned launch base `2178bc6e`, working tree clean, and `check-note`
(strict) passed again. Relaunched as **`...-audits1-20261130-a2`**: tmux session created 17:18:47Z,
pane `3298940`, `g5_tasl.py` `3298980`, `audit_g5` `3299360`; attempt
`…/mlgym_breakout_minatar/audits-wave1/chunk-0/attempt-1`; node log
`_logs/mlgym_breakout_minatar-20261130T171847Z-3298940.node.log`; `chunk.json` sha256
`2ca8daaad5fee2a2f09ede76d44e4ddad13aeecbfcf5332341ef185b70395ce4`, **54 units × K = 10 = 540 seed
runs**, deadline `2026-12-01T11:02:23Z`. First audit rows are landing (1 row at 17:19:30Z). The
journal has intent+submitted for the `a2` key, and the failed `a1` intent is preserved with the
preflight STOP above.

Next on `NODE_EXIT=0`: `wave-checks --wave 1`, then `campaigns-wave2`, `audits-wave2`, attempt and
node seals, then `mlgym_houseprice`, `autoresearch_fixedtokens` and addenda 1–4 under the signed note.

## Deepthought access and audit readiness

- **Exec probe 17:04Z:** `timeout 35 ssh deepthought 'date -u; uptime'` authenticated, then produced
  no output and was killed (`rc=124`). SFTP to the same host returned `rc=0` for `watch.pid`,
  `watch.log` and `run.exit`.
- **Detached runner:** `watch.pid` `2462496` alive; `watch.log` last run 16:00:13–16:04:40Z `rc=0`;
  `run.exit` 0; no `GO` consumed; no audit process.
- **Conditions:** last committed read 16:00:13–16:04:40Z PASS — `cpus=40`, `our_workers=0`,
  `free_for_others` 13.96–14.40, all ≥ 10; harness `9bb41680` clean; Python 3.13.15; authority files
  and worker-runtime probe inherited from P8. Load cannot be re-read while exec stalls; it must be
  re-read at chunk 49 through the detached runner, before any launch.
- **Blocked:** the G6 production launcher (`local/20261130-21`, ACCEPTED at `c577cd8f`) is not on
  `main` at 17:05Z, and the author has not yet signed the audit addendum. The worker count is not
  lowered; the audit waits (no time limit).

## Submissions, running, idle, blocked

- **Submissions this round:** one tmux job, G.5 `mlgym_breakout_minatar` `audits-wave1`
  (`g5-a1-mlgym-breakout-minatar-audits1-20261130-a2`; intent+submitted recorded). One earlier
  submission of the same job stopped at its launch preflight and created no job (session `3298388`;
  details above). No HTCondor job was submitted.
- **Running:** G.5 `mlgym_breakout_minatar` audits-wave1 (IDs above; 540 seed runs); D.3a chunk 40
  (`production_driver.sh` `2016823`, `llama-server` `2017115`, Ada card 7); TASL-7 proposer
  `3096456`; detached deepthought runner `2462496`.
- **Idle:** deepthought CPU (no audit process); Ada cards 2, 5, 6 (other cards carry co-tenants);
  TASL-2 CPU sets outside the running G.5 audit; TASL-7 CPU.
- **Blocked:** D.3a terminal audit (launcher + signature); Paper C (b) (author reissue approval);
  D.3b (arms-frozen record and §13 item 16); P.4 phase 2 (G.5 → T1 release); G.5 remaining nodes
  (after the current audit chunk).

## Decided alone

Published the round-21 side-branch report to `coord/compute` instead of opening another side branch
(the coordinator's 17:55 reminder); reused the reviewed `-09` analysis script rather than
re-deriving failure counts; left the accepted `-17` minors unapplied because the coordinator has
already merged the unit; did not use the `~/.ssh/rc` command channel for a load read; did not start
the terminal audit and did not lower the worker count. When the first `audits-wave1` submission
stopped at its "fetch published main" preflight, I fetched `origin` in the pinned launch checkout
(checkout `HEAD` unchanged) and retried once as a new `a2` attempt; the failed attempt created no job.

## What the next round checks

1. **G.5:** poll `mlgym_breakout_minatar` audits-wave1 (pane `3298940`, engine `3299360`; 540 runs);
   on `NODE_EXIT=0` run `wave-checks --wave 1`, then start `campaigns-wave2`; keep the attempt/node
   seals for the end of the node and then start `mlgym_houseprice`.
2. **D.3a:** chunk 40 → 49; refresh charges/failures/GPU-hours. At the chunk-49 seal re-read
   deepthought (16 workers, ≥ 10 of 40 free, clean harness, `cotenancy.log`); only with the reviewed
   G6 launcher on `main` and the signed addendum stage the 882 campaign snapshots from Ada and launch
   through the detached runner. Remove `~/.ssh/rc` after the `GO` is consumed and record the check.
3. **Queue:** fetch `origin/coord/coordinator`; expected cards are the audit launch once the launcher
   and signature land. Paper C (b) still waits on the author's reissue approval.
