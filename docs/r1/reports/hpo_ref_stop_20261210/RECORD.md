# HPO-REF production attempt 1 — STOP after 252/252 campaigns, before any audit

**Task.** `compute/20261210-01` — P1 HPO-REF preparation and the signed production launch
(PLAN §10 10 Dec (a), `R1-HPO-REF-STAGE`).
**Result.** **STOP.** All 252 campaigns completed and sealed with 5,040/5,040 worker
successes and zero failures; the launcher then died at `_sigma_table()` with
`KeyError: 'openml_climate'` before the first audit. No audit seed ran, no
`outcome_table.json` or `stage.json` was written, and no RS/SMAC3 reference contrast exists.
**Scene.** `/work/dwong/hpo_ref_stage_20261210/stage-20261210f/run` is preserved; its
`SHA256SUMS` verifies 11,757/11,757 entries (rc 0). No process and no CPU lease remains.

## Identity and bases

| Item | Value |
|---|---|
| Task | `compute/20261210-01` (launch part); `compute/20261210-02` unchanged and blocked |
| Signed note | `docs/r1/authorizations/hpo_ref_20261210.md`, sha256 `b2c4fa1fa5116ff498c2dbcc48f66ff1aa5767ab8f3ac6ea04b1a62ecc9de96e` |
| Paper commit | `e97890db73c04c33b69ede4de7da2dd7dde647ca` |
| Launch checkout | `f09d73f19b1470de4467d15b4cf90609a0993201` (signed note; 13 `docs/` paths over the paper commit) |
| Launcher | `r1/c3/d3/hpo_stage.py`, sha256 `efb2a96641b8f376203325300db894f4588aab56bbdfbf3cd79596378c27c27d` (matches the note) |
| Preflight receipt | `/work/dwong/hpo_ref_stage_20261210/stage-20261210f/preflight.json`, sha256 `83a3628a7ef1914d77ca5ebe85f6ca52307d04658a0b9a4b440b50ef329aed2e`; `verdict: PASS`, `inert: true`, `worker_runs: 0` |
| Plan | canonical `a40e4f1a71de7be66a6c02d44be48a3d7927b68d6c5202cd6a14c75dc609c3f9`; file sha256 `b1694cd60ff157adbf4b0ee5a68d24a26dfc375f3debf36896590eaadfbe6269` |
| Frozen pre-declaration | `docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md`, sha256 `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Analysis script | `r1/c3/d3_analysis.py`, sha256 `e10118d32203b77e35399c72ddd63f442dd3fb137b2f6f72830ffd69576c42bb` |
| Queue (report time) | `origin/coord/coordinator` `f492bb76dd08dd4ae8630bf24924140a7c213c2a` |
| Report parent | `origin/coord/compute` `cbc7f424e` (report 178) |
| Deliverable branch | `compute-20261210-hpo-ref-stop`, based on `origin/main` `f09d73f19` |

## Remote job

| Item | Value |
|---|---|
| Stable name / job | `tmux:hpo-ref-prod-20261210a`; pane pid `122481`, launcher pid `122485` |
| Stage | `/work/dwong/hpo_ref_stage_20261210/stage-20261210f` |
| Log | `/work/dwong/hpo_ref_stage_20261210/prod-20261210a.log` |
| Started / ended (UTC) | `2026-12-10T09:15:30Z` / `2026-12-10T09:41:26Z` (wall 25 m 56 s) |
| Host / lease | deepthought, CPUs 0–23 (`cpus-0-23.lock`); 8 campaign jobs; CPUs 24–39 untouched; no GPU |
| Exit | `HPO_REF_RUN_RC=1`; `prod-20261210a.rc` contains `1` |
| Session state at read-back | no tmux server, no `hpo_stage` process, `cpus-0-23.lock` free |

## What completed

- **252/252 campaigns** (`RS`, `SMAC3` × seven T0 nodes × seeds 6201–6218 × 1 repetition),
  each with `worker_runs = 20`, `worker_successes = 20`, `worker_failures = 0`.
- **5,040/5,040 charged worker runs succeeded; pooled failure rate 0.00 %** (limit 18.53 %).
  No zero-success campaign; no campaign over W or the 80-draw cap.
- **3.2185 worker-CPU-hours** (11,586.538595 s), consistent with the 2.52 h smoke
  projection and below the 37.5 h stage bound.
- The run's `campaigns.json` has 252 rows; every campaign summary has `status: complete`.
- **No audit ran:** `run/audits/` is empty, there is no `outcome_table.json`, no `stage.json`,
  and `STOP.json` records `records: 252`, `status: STOP`.
- **No label, test or evaluation value was read; no GPU was used.** The campaign phase only
  writes T0 train-side campaign records under the run directory.

## What failed

The launcher reached the post-campaign audit stage and crashed at
`r1/c3/d3/hpo_stage.py:956` → `_sigma_table()` at line 747:

```text
File ".../r1/c3/d3/hpo_stage.py", line 956, in _run_stage_locked
    sigma = _sigma_table()
File ".../r1/c3/d3/hpo_stage.py", line 747, in _sigma_table
    return {node: float(table[node]["sigma_node"]) for node in D3.NODES}
KeyError: 'openml_climate'
```

`_sigma_table()` calls `noise_table()` with its default argument, the 22 Oct E1 summary
`results/r1/pilot/E1_20261022T214606Z/summary.json`, which has no `openml_climate` row.
The D.3 analysis pins the merged D28 repair summary
`results/r1/noise/D28_REPAIR_20261027/summary.json`
(sha256 `3d12ce058c584d862b683bf9e0c79b8c1f7609343c7b62b839c00c4a83c34310`), which has
all seven D.3 nodes. A read-only check on deepthought at the launch checkout shows that
source reproduces the D.3a `sigma_node` values exactly (max difference < 1e-12):
`openml_climate = 0.005471612522515804`, and the other six values match the sealed
D.3a table.

The inert preflight and the 6301–6302 engineering smoke exercised the campaign and audit
paths, but neither called this stage-level `_sigma_table()`; the bug therefore escaped
both. The signed launcher is unchanged and its sha256 still equals the note's pin.

## Disposition (needs an author row)

The note's STOP paragraph applies: *"The stage is reported as stopped with the completed
campaigns, no table and no contrast. The scene is preserved; any remedy needs an author
row."* This is not a host-loss infrastructure retry: the failure is deterministic in the
signed launcher.

| Option | Content | Assessment |
|---|---|---|
| **A (recommended)** | Author row re-issues HPO-REF with a reviewed one-line launcher fix (`noise_table(NOISE_SOURCE_PATH)`), a new `launcher_sha256`, and a fresh stage directory; full 252-campaign re-run plus audits. | Restores the two reference rows at ≈ 3.2 CPU-h campaigns + ≈ 6.4–11.2 CPU-h audits (expected full ≈ 9.0–13.7 CPU-h; bound 37.5). |
| B | Report HPO-REF as stopped and omit the RS/SMAC3 reference rows. | No fabricated or partial contrast; loses a planned descriptive reference. |
| C | Audit-only continuation from the sealed campaigns. | Needs new loader code, a review and an explicit exception to "Nothing resumes"; not recommended for a 3.2 CPU-h saving. |

**Recommended: A**, with the fix reviewed as its own unit and the re-issued note binding
the new launcher hash and a fresh stage path. Option C would also require an author row and
is more review work than a clean re-run.

## Required hashes

| Item | SHA-256 |
|---|---|
| `captures/STOP.json` | `35a5bdaa3c314ad8e58a6536f95cf76f04792fdd5ffbad6b77606bc9c916fb29` |
| `captures/campaigns.json` | `030b06c77ab50621288cb05c9eee1f5e7da6aea9b56c97283f6b9bdd3e73fd2c` |
| `captures/cotenancy.log` | `a054158bd0c80b49e6715c66cb544d1e140d9699bdda830f4cc31e635f0309b7` |
| `captures/plan.json` | `b1694cd60ff157adbf4b0ee5a68d24a26dfc375f3debf36896590eaadfbe6269` |
| `captures/preflight.json` | `83a3628a7ef1914d77ca5ebe85f6ca52307d04658a0b9a4b440b50ef329aed2e` |
| `captures/prod-20261210a.log` | `0452833c818aa7a70cfdeeb375eae2ce67a46629cda64077fc66ed7a4710722e` |
| `captures/prod-20261210a.rc` | `4355a46b19d348dc2f57c046f8ef63d4538ebb936000f3c9ee954a27460dd865` |
| `captures/run-SHA256SUMS.txt` | `cf267da12aa7a412cea6adb1c3b47903d1babd4153f8642c812af4fab5fef261` |
| `captures/stage-SHA256SUMS.txt` | `0e51f6e4020991b9e7f720b7178a41ec2d82611fc07da6696ec59dd723b1dcf7` |
| `captures/traceback.txt` | `a58d696d6bc96cf5a9543d87d17a379d6df120f2e59eb4da0db938c76be0dd79` |
| `captures/campaign-summary.json` | `c453605640c959a9fa6f5fc6d6d0142f97b35bccc491e3443b36d47fbd7e2f7c` |
| `captures/cotenancy-summary.json` | `066def9043b1a55573661574a0a9d72fa9ef56ceaf622726677363d724e7e8fa` |
| `captures/root-cause.txt` | `9058e739fa94bdce0c93eabd2cca5848e76a47e1b29a3983026b594d9cad823d` |
| `captures/SHA256SUMS` | verifies the 13 captures above |
| Signed note | `b2c4fa1fa5116ff498c2dbcc48f66ff1aa5767ab8f3ac6ea04b1a62ecc9de96e` |
| Launcher (buggy, note-pinned) | `efb2a96641b8f376203325300db894f4588aab56bbdfbf3cd79596378c27c27d` |

## Tests and checks

- `sha256sum -c SHA256SUMS` over the sealed run: **11,757/11,757 OK, rc 0** (6.1 s).
- `sha256sum -c SHA256SUMS` over the stage directory: **2/2 OK**.
- `campaigns.json` recomputation: 252 rows, 5,040 successes, 0 failures, 0 zero-success
  campaigns, 3.218482943 worker-hours.
- `cotenancy.log`: 504 records (252 starts + 252 ends), host deepthought, block `0-23`,
  8 workers, foreign process count 923–970, foreign RSS 20,278–20,793 MiB; no co-tenancy
  breach and no foreign process touched.
- Read-only root-cause check in the launch checkout; JSON only, no campaign, audit, label
  or test read.
- Docs-only deliverable: no `r1/` code changed, so no `r1/tests` claim is made.

## Independent review

**Pending at this commit.** A fresh agent reviews the captures, the sealed hashes and the
root-cause claim from the branch, with no host write and no job. Its `REVIEW.md` and the
final verdict are added by a follow-up commit on this branch and stated in the
`coord/compute` report; this record does not self-certify.

## What happens next

1. **Coordinator:** route the launcher fix for independent review; if accepted, bring the
   re-issued HPO-REF note (new launcher hash, fresh stage path) to the author as one line.
2. **Author:** decide Option A, B or C; a remedy needs an author row.
3. **Compute after the signature:** new stage directory, `--note` the re-issued signed
   copy, `--jobs 8`, CPUs 0–23; report per batch as before.
4. **Unchanged:** `compute/20261210-02` (D.3c) stays blocked at its six prerequisites;
   A4 item 9 still waits for Local's runner; no HPO-REF table or contrast exists.
5. **If B:** the stopped scene stays as the record; no reference row is fabricated.

**Decided alone:** read back the finished session rather than assume it was still running;
preserved and verified the sealed scene; reported STOP instead of relaunching, because the
signed launcher pins the failing bytes and any remedy needs an author row.
