# HPO-REF CPU stage — re-issued draft authorization (EVIDENCE)

`compute/20261210-01` · Tier E draft · `approved: false` · `ENGINEERING_ONLY` until signed.
This file authorizes nothing. It is the remedy-A re-issue prepared after the compute 179 STOP: it binds
the fixed stage launcher, the new inert preflight and the fresh stage directory. The author signs by
copying it to the **new path `docs/r1/authorizations/hpo_ref_20261210b.md`** (never overwrite the
existing `hpo_ref_20261210.md`), setting `approved: true`, filling `signed_by: author` and recording the
stage approval under
[R1-STAGE-APPROVAL](../PLAN.md#27-november-2026--stage-approvals-and-daily-reporting-author). That new
path is the one named by `--note` and by the PLAN release row; the plan's bound draft path is only the
fallback. On the signed copy, also change the title to `# HPO-REF CPU stage — authorization (EVIDENCE)` and
replace the title's `re-issued draft`/opening `This file authorizes nothing` wording with the signed
statement below, so a signed copy never shows draft prose beside `approved: true`:

> This file authorizes the HPO-REF CPU stage under R1-HPO-REF-STAGE as re-issued in remedy A.

```text
stage: hpo_ref
approved: false
label: EVIDENCE
phase: hpo_ref_cpu
signed_by: <pending>
predeclaration: docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md
predeclaration_sha256: 259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af
paper_commit: f2e134ced83e859811b4c505326794a7e9ea9fbf
harness_commit: 9bb416805175149eb87b71f28d77530572aa4bce
analysis_sha256: e10118d32203b77e35399c72ddd63f442dd3fb137b2f6f72830ffd69576c42bb
launcher_sha256: b6babb5df75de6c64306be9f77d2a3461a3ac173e4292bf123ee39e81f7116bb
data_cache_root: /work/dwong/screen_fix_20261127/data_cache_20261127T134927Z
data_cache_manifest_sha256: 1987cc004aba9ead9705788d98cf05720855c5c0977be5c8eb3404f375382c21
data_cache_tree_sha256: 3843b53cddca6c32f00f5a1eeb96f34a78ca2871720900f4e6b8c0f724130d07
smac_pins_sha256: f2362f0c15703610ed9202343f635f16d3e55caac1de388ea8a7cf8812a6392c
preflight_receipt: /work/dwong/hpo_ref_stage_20261210/stage-20261210g/preflight.json
preflight_receipt_sha256: f3bc87c1f2276b3d4ece6bb4487e13b63f2e07f79266b3e6eba38fd609474738
plan_sha256: 7d831adc567c1ecbe2e2b8d0b24ab3f084c567516174404e757d45df9f76c51e
audit_python: /ceph/dwong/r1_prepare_20261025/venv/bin/python
worker_python: /ceph/dwong/r1_prepare_20261025/venv/bin/python
worker_pins_sha256: 6e8e4165452dad03875fd1b388af8bd58e669f6cd1a322e2e33a32af1c77741f
arms: RS, SMAC3
nodes: digits_mlp, openml_breast_w, openml_climate, openml_credit_approval, openml_ionosphere, openml_sonar, tabular_mlp
instances: 6201-6218
W: 20
proposal_cap: 80
repetitions: 1
audit: K = 10, seeds 6701-6880
host: deepthought CPU only
workers: 8
cpu_block: 0-23
```

## Re-issue after the compute 179 STOP (remedy A)

The first production launch (compute 178/179) sealed all 252 campaigns (5,040/5,040 worker successes,
0 failures, 3.218482943 worker-CPU-h) and then stopped before the first audit: `KeyError:
'openml_climate'` in `_sigma_table()`. The launcher called `dataset.noise_table()` with its default, the
22 Oct E1 summary, which has no `openml_climate` row. The pinned D.3 source is
`results/r1/noise/D28_REPAIR_20261027/summary.json` (sha256 `3d12ce05…`); its seven values reproduce the
D.3a `sigma_node` table. No audit, table or contrast exists, and the stopped scene is preserved and
verified 11,757/11,757.

**Supersession (R2).** The signed note `docs/r1/authorizations/hpo_ref_20261210.md`
(sha256 `b2c4fa1fa5116ff498c2dbcc48f66ff1aa5767ab8f3ac6ea04b1a62ecc9de96e`) is **superseded for any
launch** by this re-issue. The attempt-1 campaigns under
`/work/dwong/hpo_ref_stage_20261210/stage-20261210f/run` are **never audited, never read for an outcome
and never tabled**; they are a preserved STOP scene only. Only a launch bound to the signed
`hpo_ref_20261210b.md` and a fresh stage directory may produce the HPO-REF table.

This re-issue is remedy A (the author's row): one reviewed launcher fix, this re-issued note and a fresh
stage directory, then a full re-run of all 252 campaigns and their audits. The fix in
`r1/c3/d3/hpo_stage.py` reads only the pinned D28 summary (hash-checked), refuses a missing D.3 node, and
cross-checks every `sigma_node` bit for bit against the frozen G2 constants file
`docs/r1/reports/d3_g2_20261127/d3_constants.json` (sha256 `4f5f686b…`); the inert preflight records a
`sigma_source` check. The first attempt's 3.2185 worker-CPU-h is charged and reported; the re-run is a
fresh stage with no resume. Nothing else in the scope, grid, seeds, pins, worker or host changes.

## Scope and design

Run the two descriptive reference rows of R1-D3-HPO-REF in place of the manager on the seven D.3 T0
instances: random search with the rule layer's de-duplication (RS) and SMAC3, each at W = 20 charged
worker runs, with the byte-identical G1 start, the D.3 instance seeds 6201–6218, and the final incumbent
audited exactly as Y is. The stage is descriptive and outside both Holm families; it is reported whichever
way it falls. It reads no test label, evaluation value, T1 label or sealed path. The campaign unit is
`r1/c3/d3/hpo_runner.py`; the methods, configuration spaces and accounting are `r1/c3/d3_hpo_ref.py`;
the stage checks and launcher are `r1/c3/d3/hpo_stage.py`; the e1 audit subprocess is
`r1/c3/d3/hpo_audit_exec.py`.

The grid is exactly seven nodes × two arms × eighteen instance seeds × one repetition = **252 campaigns**.
At W = 20 this is **at most 5,040 charged worker runs**. RS may draw at most 80 configurations per campaign
(**10,080 draws maximum**); SMAC3 evaluates exactly 20 asks per campaign (**2,520 asks**). The primary
terminal audit is **2,520 seed runs** (252 campaigns × K = 10). The `Y(w)` snapshots and every kept
incumbent are audited in addition. The upper bound is four `Y(w)` snapshots plus at most 20 keeps plus one
distinct final record, i.e. **25 × K = 250 audit seed runs per campaign and 63,000 in total**; the observed
count is reported separately and is below that bound. Worker runs and manager usage are reported separately;
HPO-REF has **no manager and makes zero LLM calls**, so `manager_calls` is 0 and the RS/SMAC configuration
proposals are reported in a separate `proposals` field. No GPU is used; `gpu_model` is null.

## Code and environment pins

| Item | Pin |
|---|---|
| Paper code | `paper_commit` in the key block; the launch checkout is that commit or a descendant that changes only `docs/` or `r1/tests/` (enforced) with `r1/` clean including untracked files |
| Harness | `9bb416805175149eb87b71f28d77530572aa4bce`, tracked-clean |
| Pre-declaration | frozen revision 7, `docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md`, sha256 `25960536…` (checked against the frozen constant, not only the note) |
| Analysis | `r1/c3/d3_analysis.py`, sha256 `e10118d3…` (checked against the frozen revision-7 §9 hash) |
| Stage launcher | `r1/c3/d3/hpo_stage.py`, sha256 `launcher_sha256`; the campaign unit and method unit are the reviewed `r1/c3/d3/hpo_runner.py` and `r1/c3/d3_hpo_ref.py` |
| SMAC3 | `smac==2.4.0` with the exact distribution versions in `r1/c3/d3_hpo_ref.py::SMAC_PINS`; the launcher refuses any other version |
| Campaign worker | `worker_python` in the key block, the frozen §7.2 e1 interpreter `/ceph/dwong/r1_prepare_20261025/venv/bin/python`: Python 3.13.15, scikit-learn 1.8.0, NumPy 2.4.4, pandas 3.0.3, SciPy 1.17.1. The launcher checks all four versions against `WORKER_PINS` at preflight and re-probes the interpreter and package list at launch; a difference is a STOP. The separate SMAC environment is not the campaign worker. |
| Audit worker | `audit_python` in the key block, the same e1 interpreter, probed against the revision-7 §7.2 basis; audits run in a separate e1 subprocess (`r1/c3/d3/hpo_audit_exec.py`) |
| OpenML cache | `data_cache_root`, overall tree `data_cache_tree_sha256`, manifest `data_cache_manifest_sha256`; every `openml_*` node's tree is re-hashed at the start |
| Host | deepthought, user `dwong`, CPU only; 8 campaign jobs in the declared `cpu_block` 0–23; no GPU lease |

The campaign worker and the audit worker share D.3's package basis. Python 3.13.15 differs from Ada's
3.11.12 exactly as revision 7 §7.2(4) already discloses. The SMAC3 environment is a third, separate
interpreter; SMAC runs in the campaign runner's child process under that environment, while every
node worker run uses the e1 interpreter.

## CPU lease and co-tenancy (M2)

The stage holds the declared block **CPUs 0–23** (`cpus-0-23.lock` at the stage root,
`/work/dwong/hpo_ref_stage_20261210/cpus-0-23.lock`) with
`taskset`/`sched_setaffinity`; 8 campaign jobs run one thread each (the `THREAD_ENV` caps below), so 16 of
the block's 24 CPUs stay free. CPUs 24–39 are outside the lease and remain available to a later C1,
A4/gate or terminal-audit job; HPO-REF does not overlap those jobs. The lock is non-blocking: a second
holder stops before writing anything. `cotenancy.log` records, at the start and end of every campaign and
every audit, the other users' process count and resident memory only (no names or command lines), together
with the block, our worker count and the UTC time.

```bash
OMP_NUM_THREADS=1
OPENBLAS_NUM_THREADS=1
MKL_NUM_THREADS=1
NUMEXPR_NUM_THREADS=1
VECLIB_MAXIMUM_THREADS=1
```

`workers: 8` in the key block and `--jobs 8` in the production command are the same number. The audit
subprocess is one campaign at a time and inherits the same block and thread caps.

## Inert preflight (run before signature)

The preflight is inert: it starts no campaign, charges no worker run and makes no manager call. It checks
the note, the code and harness pins, the frozen pre-declaration and analysis hashes, the seven configuration
spaces and G1 start hashes, every OpenML cache tree, the pinned SMAC3 environment, the campaign worker's
`WORKER_PINS`, the e1 audit worker, the host capacity, the fresh stage path, and the sigma table
(the pinned D28 summary, all seven D.3 nodes, and every value equal to the frozen G2 constants). It writes `plan.json`,
`preflight.json` and `SHA256SUMS` to a fresh stage directory
(`/work/dwong/hpo_ref_stage_20261210/stage-20261210g`, which does not exist before the run); the key block
binds the plan and the receipt.

```bash
AR_HARNESS_ROOT=/work/dwong/d3-audit-harness-20261128 \
  /work/dwong/hpo_ref_smac_20261210/bin/python -m r1.c3.d3.hpo_stage preflight \
  --repo /work/dwong/hpo_ref_stage_20261210/code-remedy \
  --harness /work/dwong/d3-audit-harness-20261128 \
  --note /work/dwong/hpo_ref_stage_20261210/code-remedy/docs/r1/authorizations/HPO_REF_STAGE_REISSUE_DRAFT_20261210.md \
  --data-cache-root /work/dwong/screen_fix_20261127/data_cache_20261127T134927Z \
  --worker-python /ceph/dwong/r1_prepare_20261025/venv/bin/python \
  --audit-python /ceph/dwong/r1_prepare_20261025/venv/bin/python \
  --workers 8 --out /work/dwong/hpo_ref_stage_20261210/stage-20261210g
```

The receipt is `/work/dwong/hpo_ref_stage_20261210/stage-20261210g/preflight.json`; `verdict: PASS`,
`inert: true`, `worker_runs: 0`, `manager_calls: 0`. A second copy of the receipt and of the plan,
with the same bytes, is kept at
`docs/r1/reports/hpo_ref_remedy_20261210/captures/preflight.json` and
`docs/r1/reports/hpo_ref_remedy_20261210/captures/plan.json` for review.

## Engineering smoke (M1, before signature)

Before the signature the real worker and audit path ran on the D.3 smoke instances **6301–6302** (never in
the production grid), two node types × two arms = **8 campaigns**, 160 charged worker runs. It used
the exact production envelope: the same e1 campaign interpreter and `WORKER_PINS`, the same CPU block and
thread caps, the same cache staging and campaign unit, and the same §7.2 audit runner on engineering-only
audit seeds (6311–6320 for 6301, 6321–6330 for 6302; never an outcome table). The PASS receipt is
`/work/dwong/hpo_ref_stage_20261210/smoke-20261210c/smoke.json`, sha256
`3c66f1100033156b92f66cdee1000c03d2eeeca046442b57593105d4e81f673b`; a byte copy and `cotenancy.log` are
committed under `docs/r1/reports/hpo_ref_stage_20261210/smoke-20261210c/` with `SHA256SUMS`.

| Smoke | Value |
|---|---|
| Campaigns / charged worker runs | 8 campaigns / 160 charged worker runs |
| Worker successes / failures | 160 succeeded / 0 failed (every campaign 20/20) |
| Audit runs completed (engineering seeds) | 80 (8 campaigns × K = 10 engineering seeds), all finite |
| Mean campaign worker seconds / projected campaign worker hours (252 campaigns) | 36.034 s / 2.5224 h |
| Mean final-incumbent audit seconds / projected primary audit hours (2,520 seed runs) | 20.013 s / 1.4009 h |
| Measured primary projection (final-incumbent audits only) | **3.9233 h** (campaign 2.5224 + primary audit 1.4009) |
| Expected full-stage projection (secondary audits at 3.6–7× the primary audit work, rev 7 §11) | **≈ 9.0–13.7 h** (campaign 2.5224 + audit 6.444–11.207) |
| Absolute full-stage upper bound (25 × K = 250 audit seed runs per campaign; 63,000 total) | **≈ 37.54 h** (campaign 2.5224 + audit 35.0222 at the measured 2.0013 s/seed-run) |
| Per-campaign worker successes and failure classes | 20 successes, 0 failures, no failure class, in all 8 campaigns |

The smoke measures the primary terminal audit only (10 seeds per campaign). The expected full-stage
row prices the secondary `Y(w)` and kept-incumbent audits at revision 7 §11's 3.6–7× the primary audit
work; the absolute upper bound prices all 63,000 audit seed runs the note allows (four `Y(w)` snapshots,
up to 20 keeps and the final record, 25 × K per campaign) at the smoke's measured 2.0013 s per seed
run. The production stage reports the observed secondary count, which is below the bound. The measured
primary projection is 3.9233 h; the full-stage projection is ≈ 9.0–13.7 h expected and at most 37.54 h,
so the stage carries a measured CPU-hour figure, as revision 7 §11 asks.
The smoke receipt, `smoke.json`, is an ENGINEERING_ONLY record; it is not a table row and no contrast is
computed from it. Two earlier ENGINEERING_ONLY attempts are sealed and disclosed: attempt a stopped at a
missing audit scratch path, attempt b at the audit worker-identity check because the in-process audit
resolved `python3` from the SMAC environment; both had run 160/160 worker successes and completed no audit
seed. Attempt c applies the PATH fix (`d3(hpo-ref): lead the smoke audit PATH with the probed interpreter`)
and is the only PASS receipt.

### Additional five-node audit-path check (R1 recommendation, 10 Dec)

The remedy review recommended one further ENGINEERING_ONLY smoke on the **five nodes the first smoke
skipped**, so the audit stage cannot fail again after a full 252-campaign production run. It uses the
same production envelope and the frozen launcher; an external driver overrides only the in-memory smoke
selection (RS, instance seed 6301, engineering audit seeds 6311–6320), changing no committed launcher
byte. It ran on deepthought at 12:07:33–12:13:29Z (5.9 min wall), receipt
`/work/dwong/hpo_ref_stage_20261210/smoke5-20261210a/smoke.json`, sha256
`511e0891b9ad1f0220d989bf6d07ce53494b966fa35ac480dc6ccf8aa87baada`; the driver, wrapper,
`cotenancy.log` and `SHA256SUMS` are committed under
`docs/r1/reports/hpo_ref_remedy_20261210/smoke5-20261210a/`. **Verdict: PASS.**

| Node | Worker successes / runs | Failure classes | Audit runs (engineering seeds) | Audit status |
|---|---|---|---|---|
| `openml_climate` | 20 / 20 | none | 10 | finite, no error |
| `openml_credit_approval` | 20 / 20 | none | 10 | finite, no error |
| `openml_ionosphere` | 20 / 20 | none | 10 | finite, no error |
| `openml_sonar` | 20 / 20 | none | 10 | finite, no error |
| `tabular_mlp` | 20 / 20 | none | 10 | finite, no error |

Totals: **5 campaigns / 100 charged worker runs / 100 successes, 0 failures; 50 audit seed runs, all
finite, 0 audit errors.** The RS-only check's mean campaign worker time is 47.498 s (the first
`openml_climate` campaign warms the cache at 86.749 s; the other four are 37.0–38.7 s) and its mean
audit time is 23.109 s, giving a primary-only projection of 4.9425 h. That projection is reported as a
conservative coverage check, **not substituted** for the mixed-arm projection above; the full-stage
projection and the 37.54 h bound are unchanged. The check is ENGINEERING_ONLY: it writes no outcome
table and computes no contrast.

## Analysis (M3)

After the sealed table exists, one later analysis run uses the frozen rev-7 §9 script at `e10118d3`:

```bash
python -m r1.c3.d3_analysis analyse \
  --d3a docs/r1/reports/d3a_g7_20261201/r1_d3_outcome_v2.json \
  --d3b docs/r1/reports/d3b_final_20261210/r1_d3_outcome_v2.json \
  --d3b-note docs/r1/reports/d3b_final_20261210/signed_d3b_note.md \
  --hpo-ref <sealed HPO-REF table> \
  --predeclaration docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md \
  --out <a fresh, exclusive-create output path>
```

Inputs and digests: D.3a table `docs/r1/reports/d3a_g7_20261201/r1_d3_outcome_v2.json`
sha256 `85c282728706fcab9450b517b56dc0faff077001d3a3507080253cef7fe656b0`; D.3b table
`docs/r1/reports/d3b_final_20261210/r1_d3_outcome_v2.json`
sha256 `81be8b5a03ad9ca7e404531cf24e781e51653c771c34f43d983ca88e09a73ea5`; signed D.3b note
`docs/r1/reports/d3b_final_20261210/signed_d3b_note.md`
sha256 `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4`; frozen pre-declaration
`25960536…`. The reference rows are reported as differences only (RS/SMAC3 − A0 and RS/SMAC3 − A2), with
no p-value and no verdict. The same run recomputes the D.3a and D.3b families as a reproduction check; a
difference from the published families is a STOP. An HPO-REF STOP stops only these reference rows. The
output path is exclusive-create and is named in the stage record; it is not inside a sealed tree.

## Production launch (only after the author signs)

```bash
AR_HARNESS_ROOT=/work/dwong/d3-audit-harness-20261128 \
  /work/dwong/hpo_ref_smac_20261210/bin/python -m r1.c3.d3.hpo_stage run \
  --stage-dir /work/dwong/hpo_ref_stage_20261210/stage-20261210g \
  --note /work/dwong/hpo_ref_stage_20261210/code-remedy/docs/r1/authorizations/hpo_ref_20261210b.md \
  --jobs 8
```

The launcher refuses unless the published note passed with `--note` has `approved: true` and
`signed_by: author`, its `paper_commit` is the launch commit's ancestor with only `docs/` or `r1/tests/`
changes since, its `plan_sha256`, `launcher_sha256`, frozen pre-declaration and analysis hashes and
`preflight_receipt_sha256` match, the campaign worker re-probes against `WORKER_PINS` (the note's
`worker_pins_sha256` is checked at preflight), the e1 audit worker re-probes to the preflighted audit
identity, the declared CPU block is present and the lock is free,
`r1/` is clean including untracked files, and the stage directory has no prior `run/`.
Every campaign writes to a fresh `run/campaigns/<campaign_id>/`; every audit writes to a fresh
`run/audits/<campaign_id>/`. Nothing resumes. The stage writes `campaigns.json`, `cotenancy.log`,
`outcome_table.json`, `stage.json` and `SHA256SUMS`.

## Accounting, STOPs and acceptance

- **Success:** all 252 campaigns complete, each campaign's `charged_runs.json` is sealed, **every campaign
  has at least one successful worker run**, the pooled worker-failure rate is at or below 18.53 %
  (revision 7 §10; failures are charged and classified), all primary terminal audits are finite, the
  validated `r1_d3_outcome/v2` HPO-REF table is written, and `SHA256SUMS` verifies. `stage.json` reports
  `manager_calls: 0`, `proposals` separately, per-campaign worker successes and failures, and the worker
  CPU seconds. A campaign with zero successful worker runs halts the stage and is reported before the
  table is built.
- **STOP:** any preflight FAIL, code/harness/pre-declaration/analysis/cache/SMAC/worker/audit pin
  mismatch, a dirty or under-pinned launch checkout, an unadmitted worker `runtime_error`, a failed or
  non-finite audit seed, a campaign over W or the 80-draw cap, a seed outside the declared blocks, a
  sealed/test/T1 read, the CPU block leased by another job, or a pooled failure rate above 18.53 %. The
  stage is reported as stopped with the completed campaigns, no table and no contrast. The scene is
  preserved; any remedy needs an author row.
- **Infrastructure:** an attempt lost to the host (kill, reset, connection loss) is not an outcome. The
  reviewed campaign unit seals the lost attempt and starts the whole campaign again in a fresh attempt
  directory, with no attempt limit (R1-NO-TIMEOUT, R1-CARD-SHARE). The audit follows §7.2.
- **Resource reporting:** HPO-REF has no GPU-hour cap. Report worker CPU time, wall time, campaign
  proposals, manager calls (0), the measured projection and the audit seed-run count; reaching no figure
  stops the work because none is defined for this CPU-only stage.

## What the author approves

One line: **“批准 HPO-REF CPU 阶段：RS 与 SMAC3，七个 T0 节点 6201–6218，W = 20；按已审 preflight 与冻结 rev 7 运行。”**
This approves the stage scope, the inert preflight and the measured engineering-smoke projection; it does
not change the D.3a/D.3b analyses or any signed D.3 note. The coordinator publishes the signed note and
the stage record; the launcher never pushes `main`.
