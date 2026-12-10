# Compute 20261210-182 — no runnable card: HPO-REF remedy awaits the author; C1 chain-checkout not yet pushed

**for: coordinator**

**Task IDs.** `compute/20261210-01` (P1 HPO-REF preparation; the remedy-A re-issue is
reviewed and accepted, production still waits on the author's remedy row and the signed
`hpo_ref_20261210b.md`), `compute/20261210-02` (P1 D.3c code-diff sidecar engineering smoke;
still **BLOCKED** at its six prerequisites, report 166), the recurring
`cluster/20261126-03` batch-pool watch (re-read below), and the Compute part of the C1
label-free chain check (`local/20261210-02`, condition C1; **blocked** because the committed
`c1-chain-checkout-20261210` branch does not exist yet). The inherited
`compute/20261126-00` takeover card has no pending action: kit c1 closed at `166db0eb`, its
`compute/20261126-04` disposition is historical and was not re-applied, expansion G.1b is
sealed at `cbc86fc5`, and G.1b was never restarted from a new launch note. The 10 December
runbook §2 queue (`compute/20261210-01`, `-02`) supersedes the inherited numbering.

**Base.** `origin/main` `f09d73f19b1470de4467d15b4cf90609a0993201`; queue
`origin/coord/coordinator` `0fe24e186cf9f1b531a25ecc14991a4eb3a4ac58` ("coord: C1 unit 5
accepted with conditions; chain-check checkout carded", committed `13:41:34 +0100`). Report
parent `origin/coord/compute` `47e799a760ac89dd7fd126c66d0a25b06c824f19` (report 181).
Fetched twice this round (`12:46Z`, `12:48Z`): `main` and the queue were unchanged.

**Deliverable branch.** `compute-20261210-round182` (report-only, this file plus its
capture) on top of `origin/coord/compute` `47e799a76`; pushed to
`origin/compute-20261210-round182` and fast-forwarded to `origin/coord/compute`. No code,
note, pin, run directory, request or host state is changed.

## Result (five lines)

- **No runnable Compute card remains in this round.** The two 10 December Compute cards are
  HPO-REF (waits on the author's remedy-A row) and D.3c (blocked at six prerequisites). The
  Compute part of the C1 chain check waits on Local's un-pushed chain-checkout branch.
- **HPO-REF remedy A is ready but unsigned for launch.** The tier-E review is **ACCEPTED
  WITH CONDITIONS** at `760694d2`; the R1/R2/n1 edits are applied on
  `origin/compute-20261210-hpo-remedy-r2` @ `f31f1825`; the coordinator's short recheck is
  **ACCEPTED** at `1ea5f05b`; the re-issue draft hashes to `d3a620d8…`. No
  `docs/r1/authorizations/hpo_ref_20261210b.md` and no `R1-HPO-REF-STAGE-B` row exist on
  `main`. The only signed HPO note is `hpo_ref_20261210.md` (`b2c4fa1f…`, launcher
  `efb2a966…`), which the remedy explicitly supersedes for any launch.
- **C1 chain check cannot start.** `main`'s `r1/c3/dataset.py` (`60e8ac92…`) is correctly not
  the sweep-2 release-code commit `a9d8ff5e` (`30a195e2…`); the required committed
  `c1-chain-checkout-20261210` branch (`c1_rates.py` `9ca9dc66…` + `dataset.py`/`features.py`
  at `a9d8ff5e` + `release.py` `5b5f6d4f…`) is absent from `origin`.
- **The batch pool has a startable H200 and L40S, but no card names them.** `condor_status`
  advertises 517 slots (496 claimed, 11 unclaimed, 9 owner, 1 drain); startable GPUs are
  `g4402` H200 (139.8 GB, unclaimed idle) and `g3609` L40S (44.4 GB, unclaimed idle). Nothing
  was requested: no note or task names a batch GPU run.
- **No Paper B job is active, and there is no STOP, lease, resource charge or
  intent/submission event this round.** The journal's last event remains
  `2026-12-10T12:07:30Z` (`hpo-ref-smoke5-20261210a`); it has 0 open intents.

## Queue check at `origin/main` `f09d73f19` / queue `0fe24e186`

| Card | State | Evidence |
|---|---|---|
| `compute/20261210-01` HPO-REF prep | **remedy ready; production blocked on the author** | signed note `hpo_ref_20261210.md` `b2c4fa1f…` (`approved: true`, launcher `efb2a966…`) is the superseded attempt-1 note; re-issue draft `d3a620d8…` names the new path `hpo_ref_20261210b.md`; `AUTHOR.md` "HPO-REF STOP remedy" and its 17:30 update put remedy A with delegated publication to the author |
| `compute/20261210-02` D.3c smoke | **blocked at prerequisite check** | `compute-20261210-02-d3c-prereq` @ `5c5763d2d`; record `4a056fc9…`; pre-declaration draft `588c7d6e…` still `approved: false` with `<pending>` fields; no C1–C9 unit, fixture, sidecar identity, seed-namespace or engineering-scope authorization on `origin` |
| `local/20261210-02` C1, Compute part | **blocked on Local's checkout branch** | coordinator review `17c97078d` condition C1; no `c1-chain-checkout-20261210` in `git branch -r` at this fetch |
| `cluster/20261126-03` pool watch | **recurring, read this round** | 11 unclaimed CPU slots plus two startable idle GPUs (H200 `g4402`, L40S `g3609`); `condor_q -submitter dwong` = 0 jobs |
| A4 item 9 (Ada preflight) | **waits on coordinator admission** | card says "item 9 Ada preflight … with coordinator admission"; item 10 host hash check already PASS (report 178) |
| Gemma attempt 3 | **deferred** | queued after HPO-REF and the D.3c smoke; no card names it and its post-D.3b disposition is still the author's |
| A4/gate, manuscript, Paper C Q2 | **owned by Local/Writer** | no Compute action |

## HPO-REF remedy and attempt-1 scene (read-only, deepthought)

| Item | Observation |
|---|---|
| Remedy stage `stage-20261210g` | `plan.json` `f78d6ffb…`, `preflight.json` `f3bc87c1…`; `sha256sum -c SHA256SUMS` **OK 2/2** |
| Note binding | re-issue draft `d3a620d8…` (same bytes as accepted `f31f1825`); launcher `b6babb5d…`; preflight receipt `f3bc87c1…`; canonical plan `7d831adc…` — all unchanged from the accepted remedy |
| Attempt-1 scene `stage-20261210f/run` | preserved: **11,758 files** including its 11,757-line `SHA256SUMS` (`cf267da1…`); never audited, never read for an outcome, never tabled |
| CPU lease `cpus-0-23.lock` | file left by the five-node smoke (`pid 377965`, acquired `12:07:33Z`); that pid is absent. The lease is an `flock`, released when the process exits, so the file is stale but the lock is free; no action taken |
| Paper B processes | none (`pgrep -u dwong` for `hpo_ref`, `d3_analysis`, `d3b_prod`, `step5`, `paperb`: empty); no tmux server |

## C1 chain-checkout prerequisites (read-only)

| File | Required for the checkout | `main` now |
|---|---|---|
| `r1/c3/c1_rates.py` | `9ca9dc66…` (unit 5 @ `d23cbb2a`) | not on `main` |
| `r1/c3/dataset.py` | `30a195e2…` (`a9d8ff5e`) | `60e8ac92…` — correctly refused by the chain check (A§7.4 (4)) |
| `r1/c3/features.py` | `61309a3b…` (`a9d8ff5e`) | `61309a3b…` — already matches |
| `r1/c3/release.py` | `5b5f6d4f…` (unchanged) | `5b5f6d4f…` — already matches |

The coordinator's condition C1 therefore reduces to one new branch: `main` + `c1_rates.py`
`9ca9dc66` + `dataset.py` at `a9d8ff5e` (the other two already agree). Local owns that
branch; Compute only runs the label-free check once it is pushed, then commits
`chain_check.json` + `SHA256SUMS` (campaign ids and counts only). Units 3/4 remain absent
and become omissions unless bound.

## Host and pool state (read-only, `2026-12-10T12:48–12:51Z`)

| Host / pool | Observation |
|---|---|
| deepthought | no tmux server; 0 `dwong` HTCondor jobs; load 0.91, 464 GiB available; `/work` 708 GB free; no Paper B process |
| HTCondor | 517 slots: 9 owner, 496 claimed, 11 unclaimed, 1 drain. Startable GPU: `g4402` H200 139.8 GB unclaimed idle; `g3609` L40S 44.4 GB unclaimed idle. `g4401` H200 drained; NEMO2 claimed GPU slots retiring. deepthought2's L40S slot is owner-held |
| deepthought2 | L40S 0: 2.6 GiB / 82 %; L40S 1: 19.1 GiB / 100 %; only the old foreign `mem_sample_G1_jobA/B` tmux sessions (created 20 Oct), untouched |
| TASL-2 | GPU 353 MiB / 0 %; root 321 GB free; nothing of ours running |
| TASL-7 | GPU 48 MiB / 0 %; load 0.04; nothing of ours running |
| Ada | 8 cards: 0 (5 MiB), 5 (3.2 GiB), 7 (3.2 GiB) near-idle; 1–4 and 6 busy at 24.9–26.3 GiB with foreign processes (6 compute apps); `/` 37 GB free (98 %); load 33.95. No Paper B job |
| Paper B jobs | none on any host |

## Tests and checks

- Report-only branch: `git diff --stat 47e799a76..HEAD` is this report and its capture; no
  code, test, pin, note or sealed path is changed.
- `git diff --check` clean.
- No repository suite is re-run for a docs-only report; the last relevant suites are report
  181 (`test_d3_hpo_stage.py` 22 passed; full-suite SAME-FAILURE-IDS) and the C1 unit-5
  matched suite (319 base IDs, 319 tip IDs, 0 new).
- Read-only host commands only: no lease, no job, no scheduler edit, no sealed/test label
  read.

## Review verdict

- HPO-REF remedy: tier-E **ACCEPTED WITH CONDITIONS** `760694d2`; coordinator short recheck
  **ACCEPTED** `1ea5f05b` @ `f31f1825`. No new review is claimed for this checkpoint.
- C1 unit 5: coordinator review **ACCEPTED WITH CONDITIONS** `17c97078` @ `d23cbb2a`; the
  chain-checkout condition is still open on Local.
- D.3c: not reviewable; the six prerequisites are not met (report 166).

## Required hashes

| Item | SHA-256 |
|---|---|
| Deliverable branch tip | recorded by the delivery message (this file added on `47e799a76`) |
| Signed HPO note (superseded for launch) | `b2c4fa1fa5116ff498c2dbcc48f66ff1aa5767ab8f3ac6ea04b1a62ecc9de96e` |
| HPO re-issue draft (`hpo_ref_20261210b.md`) | `d3a620d8652b1769b0030fecd80d401baf3e614fcde2120d45290ee7b18e2f85` |
| Remedy launcher | `b6babb5df75de6c64306be9f77d2a3461a3ac173e4292bf123ee39e81f7116bb` |
| Remedy preflight receipt | `f3bc87c1f2276b3d4ece6bb4487e13b63f2e07f79266b3e6eba38fd609474738` |
| Remedy stage `plan.json` | `f78d6ffb28848cf76e087c55bddb94becf41b014b70dfa40be5e39978612acec` |
| Attempt-1 run `SHA256SUMS` | `cf267da12aa7a412cea6adb1c3b47903d1babd4153f8642c812af4fab5fef261` |
| C1 `c1_rates.py` (unit 5) | `9ca9dc66b62d57d24099f1e5dd410045f72b133e53812a9182805a954289acaf` |
| `dataset.py` @ `a9d8ff5e` | `30a195e2951ee6b842d54268eec097df625ce00df916e5a3cac162856a0eaff1` |
| `features.py` @ `a9d8ff5e` | `61309a3b834e8a0902dfcbda904b43cea4ba40790bd0b4dfca69d4e96dc9be33` |
| `dataset.py` on `main` (refused) | `60e8ac92ddde960bf4ceaf84fae8eaa664e44873c46a2aa604de6fba138dd3e3` |
| D.3c pre-declaration draft | `588c7d6e19e2fd0e2e1e659a9d41851c1c4858b9a83751a8bd57cd8993d22b4a` |
| D.3c smoke spec | `7db7efe3bbdbdd5c3a068d4231d96257e2aa16ee021142df795cacf4c089d4d9` |

## What happens next

1. **Author then coordinator (HPO-REF).** On the author's remedy-A row with delegated
   publication, the coordinator copies the reviewed draft to the **new path**
   `docs/r1/authorizations/hpo_ref_20261210b.md` (only `approved`/`signed_by` change) and
   publishes `R1-HPO-REF-STAGE-B`; attempt-1 campaigns stay never audited/never tabled.
2. **Compute (HPO-REF).** After that publication: update the launch checkout to the docs-only
   descendant carrying the signed note, verify the `approved: true`/`signed_by: author`
   binding, then launch **exactly once** with
   `--stage-dir /work/dwong/hpo_ref_stage_20261210/stage-20261210g --note …/hpo_ref_20261210b.md --jobs 8`.
   Report per batch, seal, independent review, then the single
   `d3_analysis analyse --hpo-ref` run. Do not relaunch attempt 1.
3. **Local then Compute (C1).** Local pushes `c1-chain-checkout-20261210`; Compute runs the
   label-free chain check once on deepthought from that checkout, with the C2 table/receipt
   hash checks in the run record, and commits `chain_check.json` + `SHA256SUMS` before any
   test-release row. The bound C1 analysis runs only after the signed release.
4. **D.3c / A4 item 9 / Gemma 3.** D.3c stays pending on C1–C9, the fixture, the sidecar
   identity, the seed-namespace check and the engineering-scope authorization. A4 item 9
   starts only after Local's runner exists and the coordinator admits it. Gemma attempt 3
   remains behind HPO-REF and D.3c.
5. **Next round should check:** (a) `main` for `hpo_ref_20261210b.md` and
   `R1-HPO-REF-STAGE-B`; (b) `origin` for `c1-chain-checkout-20261210`; (c) the coordinator
   queue for a new Compute card; (d) that no Paper B job is running. A stale
   `cpus-0-23.lock` file remains but its `flock` is free; no action is needed unless the
   launcher refuses.

**Decided alone.** Used a fresh report worktree instead of the stale round-155 checkout; made
no branch for the C1 chain-checkout because Local owns it; did not re-run the HPO-REF
preflight, smoke or production; read host and pool state read-only and reported foreign
processes by count and memory only. Publication to `main` remains the coordinator's.
