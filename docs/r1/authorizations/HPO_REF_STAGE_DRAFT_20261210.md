# HPO-REF CPU stage — draft authorization (EVIDENCE)

`compute/20261210-01` · Tier E draft · `approved: false` · `ENGINEERING_ONLY` until signed.
This file authorizes nothing. It binds the reviewed HPO-REF unit and the inert preflight; the author signs by
copying it to `docs/r1/authorizations/hpo_ref_<YYYYMMDD>.md`, setting `approved: true`, filling
`signed_by: author` and the final receipt, and recording the stage approval under
[R1-STAGE-APPROVAL](../PLAN.md#27-november-2026--stage-approvals-and-daily-reporting-author).
The production command names the signed copy with `--note`; the plan's bound draft path is only the fallback.

```text
stage: hpo_ref
approved: false
label: EVIDENCE
phase: hpo_ref_cpu
signed_by: <pending: author>
predeclaration: docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md
predeclaration_sha256: 259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af
paper_commit: d49b362600b93c1359a9ad092fb569a627afd650
harness_commit: 9bb416805175149eb87b71f28d77530572aa4bce
analysis_sha256: e10118d32203b77e35399c72ddd63f442dd3fb137b2f6f72830ffd69576c42bb
launcher_sha256: 5ee0920142e311984e621952ba725c950e3aaed106ec15e0f478aa8663b27ff2
data_cache_root: /work/dwong/screen_fix_20261127/data_cache_20261127T134927Z
data_cache_manifest_sha256: 1987cc004aba9ead9705788d98cf05720855c5c0977be5c8eb3404f375382c21
data_cache_tree_sha256: 3843b53cddca6c32f00f5a1eeb96f34a78ca2871720900f4e6b8c0f724130d07
smac_pins_sha256: f2362f0c15703610ed9202343f635f16d3e55caac1de388ea8a7cf8812a6392c
preflight_receipt: /work/dwong/hpo_ref_stage_20261210/stage-20261210e-20261210e/preflight.json
preflight_receipt_sha256: ddea02ee4480f75bea8401f952861e80714912541dce04c052a8d2a39450260e
plan_sha256: 0a31b4857fcee87465ad49c092c9948a36d7c4e33fff5e2aa77078170ac0d59e
audit_python: /ceph/dwong/r1_prepare_20261025/venv/bin/python
worker_python: /home/dwong/anaconda3/bin/python3
arms: RS, SMAC3
nodes: digits_mlp, openml_breast_w, openml_climate, openml_credit_approval, openml_ionosphere, openml_sonar, tabular_mlp
instances: 6201-6218
W: 20
proposal_cap: 80
repetitions: 1
audit: K = 10, seeds 6701-6880
host: deepthought CPU only
workers: 16
```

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
terminal audit is **2,520 seed runs** (252 campaigns × K = 10); the `Y(w)` snapshots and every kept
incumbent are audited in addition, so the total audit seed-run count depends on the observed keeps and is
reported separately. Worker runs and manager usage are reported separately; HPO-REF has **no manager and
makes zero LLM calls**, so `manager_calls` is 0 and the RS/SMAC configuration proposals are reported in a
separate `proposals` field. No GPU is used; `gpu_model` is null.

## Code and environment pins

| Item | Pin |
|---|---|
| Paper code | `paper_commit` in the key block; the launch checkout is that commit or a descendant that changes only `docs/` or `r1/tests/` (enforced) with `r1/` clean including untracked files |
| Harness | `9bb416805175149eb87b71f28d77530572aa4bce`, tracked-clean |
| Pre-declaration | frozen revision 7, `docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md`, sha256 `25960536…` (checked against the frozen constant, not only the note) |
| Analysis | `r1/c3/d3_analysis.py`, sha256 `e10118d3…` (checked against the frozen revision-7 §9 hash) |
| Stage launcher | `r1/c3/d3/hpo_stage.py`, sha256 `launcher_sha256` |
| SMAC3 | `smac==2.4.0` with the exact distribution versions in `r1/c3/d3_hpo_ref.py::SMAC_PINS`; the launcher refuses any other version |
| Campaign worker | `worker_python` in the key block, probed at the preflight and re-probed at launch; a changed interpreter or package list is a STOP |
| Audit worker | `audit_python` in the key block, the e1 interpreter `/ceph/dwong/r1_prepare_20261025/venv/bin/python`, probed against the revision-7 §7.2 basis: Python 3.13.15, scikit-learn 1.8.0, NumPy 2.4.4, pandas 3.0.3, SciPy 1.17.1; a difference is a STOP. Audits run in a separate e1 subprocess (`r1/c3/d3/hpo_audit_exec.py`) |
| OpenML cache | `data_cache_root`, overall tree `data_cache_tree_sha256`, manifest `data_cache_manifest_sha256`; every `openml_*` node's tree is re-hashed at the start |
| Host | deepthought, user `dwong`, CPU only; at most 16 workers, at least 10 of 40 CPUs left free; no GPU lease |

The SMAC3 environment is separate from the campaign worker interpreter and from the e1 audit interpreter.
The campaigns run under the pinned SMAC environment; the audits run under the e1 interpreter in a fresh
subprocess, so the audit's `worker_runtime` check sees the §7.2 Python and packages.

## Inert preflight (already run before signature)

The preflight is inert: it starts no campaign, charges no worker run and makes no manager call. It checks
the note, the code and harness pins, the frozen pre-declaration and analysis hashes, the seven configuration
spaces and G1 start hashes, every OpenML cache tree, the pinned SMAC3 environment, the campaign worker and
the e1 audit worker, the host capacity and the fresh stage path. It writes `plan.json`, `preflight.json` and
`SHA256SUMS` to a fresh stage directory (`/work/dwong/hpo_ref_stage_20261210/stage-20261210e`, which does not exist
before the run); the key block binds the plan and the receipt.

```bash
AR_HARNESS_ROOT=/work/dwong/d3-audit-harness-20261128 \\
  /work/dwong/hpo_ref_smac_20261210/bin/python -m r1.c3.d3.hpo_stage preflight \\
  --repo /work/dwong/hpo_ref_stage_20261210/code \\
  --harness /work/dwong/d3-audit-harness-20261128 \\
  --note /work/dwong/hpo_ref_stage_20261210/code/docs/r1/authorizations/HPO_REF_STAGE_DRAFT_20261210.md \\
  --data-cache-root /work/dwong/screen_fix_20261127/data_cache_20261127T134927Z \\
  --worker-python /home/dwong/anaconda3/bin/python3 \\
  --audit-python /ceph/dwong/r1_prepare_20261025/venv/bin/python \\
  --workers 16 --out /work/dwong/hpo_ref_stage_20261210/stage-20261210e
```

The receipt is `/work/dwong/hpo_ref_stage_20261210/stage-20261210e/preflight.json`; `verdict: PASS`, `inert: true`,
`worker_runs: 0`, `manager_calls: 0`. A second copy with the same bytes is kept under
`docs/r1/reports/hpo_ref_stage_20261210/` for review.

## Production launch (only after the author signs)

```bash
AR_HARNESS_ROOT=/work/dwong/d3-audit-harness-20261128 \\
  /work/dwong/hpo_ref_smac_20261210/bin/python -m r1.c3.d3.hpo_stage run \\
  --stage-dir /work/dwong/hpo_ref_stage_20261210/stage-20261210e \\
  --note /work/dwong/hpo_ref_stage_20261210/code/docs/r1/authorizations/hpo_ref_<YYYYMMDD>.md \\
  --jobs 8
```

The launcher refuses unless the published note passed with `--note` has `approved: true` and
`signed_by: author`, its `paper_commit` is the launch commit's ancestor with only `docs/` or `r1/tests/`
changes since, its `plan_sha256`, `launcher_sha256`, frozen pre-declaration and analysis hashes and
`preflight_receipt_sha256` match, the campaign worker and e1 audit worker re-probe to the preflighted
identities, `r1/` is clean including untracked files, and the stage directory has no prior `run/`.
Every campaign writes to a fresh `run/campaigns/<campaign_id>/`; every audit writes to a fresh
`run/audits/<campaign_id>/`. Nothing resumes. The stage writes `campaigns.json`, `outcome_table.json`,
`stage.json` and `SHA256SUMS`.

## Accounting, STOPs and acceptance

- **Success:** all 252 campaigns complete, each campaign's `charged_runs.json` is sealed, the pooled
  worker-failure rate is at or below 18.53 % (revision 7 §10; failures are charged and classified), all
  primary terminal audits are finite, the validated `r1_d3_outcome/v2` HPO-REF table is written, and
  `SHA256SUMS` verifies. `stage.json` reports `manager_calls: 0` and `proposals` separately.
- **STOP:** any preflight FAIL, code/harness/pre-declaration/analysis/cache/SMAC/worker/audit pin
  mismatch, a dirty or under-pinned launch checkout, an unadmitted worker `runtime_error`, a failed or
  non-finite audit seed, a campaign over W or the 80-draw cap, a seed outside the declared blocks, a
  sealed/test/T1 read, or a pooled failure rate above 18.53 %. The stage is reported as stopped with the
  completed campaigns, no table and no contrast. The scene is preserved; any remedy needs an author row.
- **Infrastructure:** an attempt lost to the host (kill, reset, connection loss) is not an outcome. The
  reviewed campaign unit seals the lost attempt and starts the whole campaign again in a fresh attempt
  directory, with no attempt limit (R1-NO-TIMEOUT, R1-CARD-SHARE). The audit follows §7.2.
- **Resource reporting:** HPO-REF has no GPU-hour cap. Report worker CPU time, wall time, campaign
  proposals and manager calls (0); reaching no figure stops the work because none is defined for this
  CPU-only stage.

## What the author approves

One line: **“批准 HPO-REF CPU 阶段：RS 与 SMAC3，七个 T0 节点 6201–6218，W = 20；按已审 preflight 与冻结 rev 7 运行。”**
This approves the stage scope and its inert preflight; it does not change the D.3a/D.3b analyses or any
signed D.3 note. The coordinator publishes the signed note and the stage record; the launcher never pushes
`main`.
