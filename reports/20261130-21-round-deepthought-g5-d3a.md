# Compute round 20261130-21 — deepthought access re-check accepted; G.5 `mlgym_fmnist` audits-wave2 and D.3a a02 monitoring

**Tasks:** `compute/20261130-17` (deepthought access and D.3a audit conditions; re-check), the standing
`compute/20261128-24` (G.5 main run) and `compute/20261129-22` (D.3a a02 monitoring).
**Base:** `origin/main` `09c327977fd91a5d67409a6c206bc9aad95fbbcf`.
**Queue:** `origin/coord/coordinator` `630e30e34` (15:50Z; no Compute card after `-17`).
**Report branch:** `coord-compute-report-20261130-21`, based on `origin/coord/compute`
`85a4786f6`.
**Result: no STOP.** The `-17` record is re-reviewed and accepted with non-blocking minors. G.5
`mlgym_fmnist` `audits-wave2` completed and sealed, and `mlgym_breakout_minatar` `campaigns-wave1`
is running; D.3a is 38/49 with 11.34 % charged failures, below the 18.53 % STOP. Deepthought's
detached access path is in place; the terminal audit remains blocked on the missing reviewed G6
production launcher, now carded to Local as `local/20261130-21`.

## `compute/20261130-17` — deepthought access and the D.3a audit conditions

**Deliverable branch:** `compute-20261130-17-deepthought-access` @
`54313177a` (review commit; record reviewed at `7fd8b2206`).
**Review:** fresh independent reviewer, **ACCEPTED WITH MINORS** at
`7fd8b2206c4c0d9e2336b1ed6b52f71d03e60753`; review `REVIEW_R2.md` on the branch. The first review
had been **NOT ACCEPTED** on F1 (the free-core check hard-coded a 16-worker offset while 0 audit
workers were running); F1 is fixed and the PASS survives. F2–F8 are non-blocking provenance, wording
and hygiene minors (residual uncaptured §1/§2 observations, a warm-import mislabel, residual SSH/SFTP
overclaims, the `~/.ssh/rc` removal being contingent on the audit launch, CRLF whitespace in the raw
SSH trace, a one-off §4 chunk-count wording, and uncaptured standing-work context). No number or
conclusion changes.

**What changed.** `captures/condcheck.sh` now takes `cpus`/`our_workers` from the environment and
computes `free_for_others = cpus − max(0, load1 − our_workers)`. The fresh 16:00–16:04Z check records
`cpus=40, our_workers=0` and six samples of 13.96–14.40 free cores, all ≥ 10. The previously
gitignored `cotenancy.log`, `watch.log` and `condcheck_run.log` are now force-added and verify from a
clean `git archive`; `SHA256SUMS.txt` binds 20 files. The full four-run history of the detached
`GO` runner (15:21 `rc=143`, 15:31 `rc=0`, 15:44 `rc=0`, 16:00 `rc=0`) and the `~/.ssh/rc` permissions
are disclosed.

| Required hash | Value |
|---|---|
| `RECORD.md` | `8a672ada5c235cd04f9e0c949e6922e905be22a7584c5a40b01cb2e443641b11` |
| `COMMANDS.md` | `1ad397b7f99451c0557512e7943c1e6106985a8c02d1dd8acb436aa1c55383f3` |
| `SHA256SUMS.txt` | `ef193b77b80e64125bbb9faf56db90e395b33a3c4faad87435016395a7419795` |
| `captures/cotenancy.log` | `5a64884f213ac11d87bab01e616dabd16371a174ccd4b968e0cb50c373e15d8e` |
| `captures/condcheck.sh` | `60c66f08bdd0f8b977244e5d5f9b18a6c8c39c85089cb331b5b1b53702e4307d` |
| `captures/watch.log` | `04ea20fca7faf5c40b15ceab7a8342695ca9c7a20a3397f7f0e56c1fa7a0a45f` |
| `captures/env.txt` | `e3652b8dfcff83c20568dd8cca8d38c10ec912bb10ded45fcf8a45ce020bf41f` |
| `captures/harness.txt` | `66af67428445a21abe21a0e0407189e64a4d58f7f7b252a76e9985143b185ae7` |

**Tests / checks.** `shasum -a 256 -c SHA256SUMS.txt` 20/20 OK in the worktree and in a clean
`git archive HEAD` checkout; the fix commit passes `git diff --check`; there is no `r1/` change (report
directory only; the review commit adds `REVIEW_R2.md`). The reviewer independently recomputed every free-core sample and
reproduced 13.96/14.05/14.12/14.19/14.26/14.40.

**Access condition.** SSH exec to deepthought still authenticates, accepts `exec` and then resets with
`Broken pipe`; six variants each died at a 12 s timeout (`rc=124`, `captures/ssh_variants.txt`) while
`sftp` `ls`/`get` returned `rc=0` (`captures/sftp_check.txt`). The detached `GO` runner (`watch.sh`,
pid 2462496) remains the audit launch path. **No evidence run was started by this record.**

**What happens next.** The D.3a terminal audit is blocked on the production G6 launcher (Local
`local/20261130-21`). At chunk 49, re-read the load/co-tenancy and the four R1-SWEEP2-B2-GO conditions;
only with the reviewed launcher on `main` stage the 882 campaign `snapshots/` from Ada and launch
through the detached runner. Remove `~/.ssh/rc` immediately after the audit `GO` is consumed.

## G.5 — `mlgym_fmnist` sealed; `mlgym_breakout_minatar` `campaigns-wave1` running

**`mlgym_fmnist` `audits-wave2` finished clean.** tmux `g5-a2-mlgym-fmnist-audits2-20261130`
(pane `3112052`, wrapper `3112066`, `audit_g5` `3112427`) on TASL-2 card 0
`GPU-4d623e76-7587-ee15-a633-46f60d220d94`; attempt
`/home/dowling/r1_tracks/t1_tasl/runs/c3_t1_labels_20261128/mlgym_fmnist/audits-wave2/chunk-0/attempt-1`;
node log `_logs/mlgym_fmnist-20261130T122216Z-3112054.node.log`. `NODE_EXIT=0` at **16:24:53Z**.

| Check | Result |
|---|---|
| Rows | **1,040 / 1,040**: 1,020 `ok`, 20 `divergent`, **0 error** |
| Job record | `stop: null`, `stop_class: null`, `wave: 2`; `job_record_sha256` `c0f970ab…` |
| Wave checks | `{"stops": [], "warnings": [], "wave": 2}` |
| Attempt seal | `out.tar` `49ebb231…`, `SHA256SUMS` `c768ceb0…`, sealed `16:25:40Z` at `sealed_g5/c3_t1_labels_20261128/mlgym_fmnist/audits-wave2/chunk-0/attempt-1` |
| Other attempts | campaigns-wave1, campaigns-wave2 and audits-wave1 sealed `16:25:50Z` (their attempts had no `SEAL_RECEIPT.json` yet; `seal-node` refuses without it) |
| Node seal | `16:25:55Z` at `sealed_g5/c3_t1_labels_20261128/mlgym_fmnist/_node`; `wave_checks_wave1.json` `20859286…`, `wave_checks_wave2.json` `f60c7598…` |

**`mlgym_breakout_minatar` `campaigns-wave1` launched.** Because the TASL-2 tmux server had no session
left after the audit's session ended, the launch created a new detached session at **16:26:14Z**:

- tmux **`g5-a1-mlgym-breakout-minatar-campaigns1-20261130`**, pane `3256618`, wrapper `3256618`,
  `g5_tasl.py` `3256631`; the campaign engine `audit_g5` is `3256946`.
- Attempt `runs/c3_t1_labels_20261128/mlgym_breakout_minatar/campaigns-wave1/attempt-1` (created
  16:26Z); node log `_logs/mlgym_breakout_minatar-20261130T162614Z-3256618.node.log`.
- Command: `t1_tasl_node.sh g5 sweep2/t1_tasl/g5_tasl_spec.json mlgym_breakout_minatar
  docs/r1/authorizations/c3_t1_labels_20261128.md campaigns-wave1
  runs/c3_t1_labels_20261128/mlgym_cifar10/server_record.json --enable` from the
  `paper_g5_launch_20261128` checkout (`HEAD 2178bc6e`, `origin/main` `09c327977`).
- Server record sha256 `8069cc5588e9e02246f98d370eb34c4fd0923a9014adcad4f6841019f13e7721`
  (pid `3096456`, TASL-7 `GPU-ab72fb4a…`, 21,587 MiB). The launch preflight passed: attempt directory
  exists and the campaign engine is running.
- Journal: intent+submitted recorded for key `g5-a1-mlgym-breakout-minatar-campaigns1-20261130`,
  task `compute/20261128-24`, host `TASL-2`, kind `tmux`.

The G.5 note (sha256 `4000c1db…`) and spec (`7dcc5815…`) are unchanged; `check-note` and
`validate --launch` both passed in the launch checkout after `git fetch`.

## D.3a a02 — 38/49, 11.34 %, no projection crosses 18.53 %

**Snapshot:** `2026-11-30T16:18:33Z` (`analysis.py` reused from the reviewed `compute/20261130-09`
unit; script sha256 `426d7fc0…`; `driver.log` sha256 `b552aebd…`; `chunks.tsv` sha256 `2114b881…`).

| Field | Value |
|---|---|
| Finalized chunks | **38 / 49**, all `chunk_rc=0` |
| Current chunk | **39** `A2__openml_sonar__r0`, started `16:17:59Z` (no `chunk_rc` yet) |
| Campaigns / charged runs | **684 / 13,496** |
| Charged failures | **1,530** (1,508 `invalid_config` + 22 `runtime_error`) = **11.3367 %** vs the **18.53 %** STOP |
| By node | `digits_mlp` 0/2,484; `openml_breast_w` 439/2,484 (17.67 %); `openml_climate` 298/2,480 (12.02 %); `openml_credit_approval` 350/2,484 (14.09 %); `openml_ionosphere` 283/2,484 (11.39 %); `openml_sonar` 160/1,080 (14.81 %) |
| By arm | A0 333/2,160; A0R 364/2,160; A1 330/2,160; A2 294/1,796; EGATE 0/1,800; FIXR3 0/1,620; LADDER 209/1,800 |
| GPU-hours | **21.784** vs the 33.8 projection / **140** reporting threshold (15.6 %) |
| Projections to 49/49 | P1 9.998 %, P2 9.856 %, P3 11.337 %; **none crosses 18.53 %** |
| Next | chunks 39–49 (`openml_sonar`, then `tabular_mlp` 7 arms); at chunk 49 re-read deepthought before the terminal audit |

The live driver is `production_driver.sh` `2016823`; `llama-server` `2017115`; tmux
`d3a-prod-ada-20261129-a02` on Ada card `GPU-3719bd35…`. No chunk rerun, no STOP.

## Queue, submissions and what is idle

- **Queue:** `630e30e34` has no Compute card after `-17`; `local/20261130-21` (G6 production launcher)
  is the critical path. C(b) waits on the author's reissue approval; D.3b waits on the arms-frozen
  record and §13 item 16; P.4 phase 2 waits on G.5 → T1 release.
- **Submissions this round:** one tmux job, `g5-a1-mlgym-breakout-minatar-campaigns1-20261130`
  (intent+submitted recorded; key and remote ID above). No HTCondor job was submitted.
- **Running:** G.5 `mlgym_breakout_minatar` `campaigns-wave1` (IDs above); D.3a a02 chunk 39 (IDs
  above); TASL-7 proposer `3096456`; detached deepthought access runner `2462496`.
- **Idle:** deepthought CPU (no D.3 audit process); Ada cards 2/4/5/6; TASL-2 CPU sets outside the
  running G.5 job; TASL-7 CPU.
- **Blocked:** D.3a terminal audit (missing G6 launcher); G.5 remaining nodes (current campaign's
  `NODE_EXIT`); D.3b (arms freeze + sidecar route); P.4 phase 2 (T1 release); Paper C (b) (author).

## Decided alone

Reused the reviewed `-09` analysis script for the monitor instead of re-deriving failure counts;
reported the 38-chunk snapshot and the running chunk separately; ran the G.5 wave checks only after
`NODE_EXIT=0`; sealed all four `mlgym_fmnist` attempts and the node before launching the next node; did
not start the D.3a terminal audit; did not remove `~/.ssh/rc` before the audit launch because the
runner is the only launch path while exec stalls.

## What the next round checks

1. **G.5:** poll `mlgym_breakout_minatar` `campaigns-wave1` (session `3256618`, engine `3256946`); on
   `NODE_EXIT=0` run `wave-checks --wave 1`, seal its attempt, then the node; continue the node order
   (`mlgym_houseprice`, `autoresearch_fixedtokens`, addenda 1–4).
2. **D.3a:** chunk 39 → 49; update charges/failures/GPU-h; at chunk 49 re-check deepthought (16
   workers, ≥10 free cores, clean harness, `cotenancy.log`) and only then stage/launch the terminal
   audit if the reviewed G6 launcher is on `main`.
3. **-17:** merge the accepted branch; at the audit launch remove `~/.ssh/rc` and record the removal
   check.
4. **Queue:** fetch `origin/coord/coordinator`; no new Compute card yet.
