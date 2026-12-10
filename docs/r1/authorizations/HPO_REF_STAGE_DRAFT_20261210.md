# HPO-REF CPU stage — draft authorization (EVIDENCE)

`compute/20261210-01` · Tier E draft · `approved: false` · `ENGINEERING_ONLY` until signed.
This file authorizes nothing. It binds the reviewed HPO-REF unit and the inert preflight; the author signs
by copying it to `docs/r1/authorizations/hpo_ref_<YYYYMMDD>.md`, setting `approved: true`, filling
`signed_by: author` and the final receipt, and recording the stage approval under
[R1-STAGE-APPROVAL](../PLAN.md#27-november-2026--stage-approvals-and-daily-reporting-author).

```text
stage: hpo_ref
approved: false
label: EVIDENCE
phase: hpo_ref_cpu
signed_by: <pending: author>
predeclaration: docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md
predeclaration_sha256: 259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af
paper_commit: 2878076c8c3bc630da25216ab1d916b357730145
harness_commit: 9bb416805175149eb87b71f28d77530572aa4bce
analysis_sha256: e10118d32203b77e35399c72ddd63f442dd3fb137b2f6f72830ffd69576c42bb
launcher_sha256: f97fc26565c16288d792723a198f1187edcec3084c94491b04cd2b00f1ab8357
data_cache_root: /work/dwong/screen_fix_20261127/data_cache_20261127T134927Z
data_cache_manifest_sha256: 1987cc004aba9ead9705788d98cf05720855c5c0977be5c8eb3404f375382c21
data_cache_tree_sha256: 3843b53cddca6c32f00f5a1eeb96f34a78ca2871720900f4e6b8c0f724130d07
smac_pins_sha256: f2362f0c15703610ed9202343f635f16d3e55caac1de388ea8a7cf8812a6392c
plan_sha256: 2bca46f7d37d00ffc7305aa2c0662c804451fc883a8a02a167cd06686e0360df
preflight_receipt: /work/dwong/hpo_ref_stage_20261210/preflight.json
preflight_receipt_sha256: f40a31c4c8b735b6d8aecfadf357ef6630e6ac60725c77cfb52552a0bdad9cc4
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
the stage checks and launcher are `r1/c3/d3/hpo_stage.py`.

The grid is exactly seven nodes × two arms × eighteen instance seeds × one repetition = **252 campaigns**.
At W = 20 this is **5,040 charged worker runs**. RS may draw at most 80 configurations per campaign
(**10,080 draws maximum**); SMAC3 evaluates exactly 20 asks per campaign (**2,520 asks**). The terminal
audit is **2,520 seed runs** (252 campaigns × K = 10). Worker runs and manager usage are reported
separately, as the card requires. No LLM call is made; `gpu_model` is null and no GPU is used.

## Code and environment pins

| Item | Pin |
|---|---|
| Paper code | `paper_commit` in the key block; the launch checkout is that commit or a docs-only descendant, with `r1/` clean |
| Harness | `9bb416805175149eb87b71f28d77530572aa4bce`, tracked-clean |
| Pre-declaration | frozen revision 7, `docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md` |
| Analysis | `r1/c3/d3_analysis.py`, sha256 `analysis_sha256` |
| Stage launcher | `r1/c3/d3/hpo_stage.py`, sha256 `launcher_sha256` |
| SMAC3 | `smac==2.4.0` with the exact distribution versions in `r1/c3/d3_hpo_ref.py::SMAC_PINS`; the launcher refuses any other version |
| Worker interpreter | the reviewed T0 CPU interpreter passed with `--worker-python`; its package identity is recorded in the preflight |
| OpenML cache | `data_cache_root`, overall tree `data_cache_tree_sha256`, manifest `data_cache_manifest_sha256`; every `openml_*` node's tree is re-hashed at the start |
| Host | deepthought, user `dwong`, CPU only; at most 16 workers, at least 10 of 40 CPUs left free; no GPU lease |

The SMAC3 environment is separate from the worker interpreter, as the reviewed unit requires. The preflight
loads `smac==2.4.0` and its exact `SMAC_PINS` and refuses if any installed distribution differs.

## Inert preflight (already run before signature)

The preflight is inert: it starts no campaign, charges no worker run and makes no manager call. It checks
the note, the code and harness pins, the seven configuration spaces and G1 start hashes, every OpenML cache
tree, the pinned SMAC3 environment, the worker interpreter, the host capacity and the fresh output path. It
writes `plan.json`, `preflight.json` and `SHA256SUMS` to a fresh directory; the key block binds the plan and
the receipt.

```bash
AR_HARNESS_ROOT=/work/dwong/d3-audit-harness-20261128 \\
  /work/dwong/hpo_ref_smac_20261210/bin/python -m r1.c3.d3.hpo_stage preflight \\
  --repo /work/dwong/hpo_ref_stage_20261210/code \\
  --harness /work/dwong/d3-audit-harness-20261128 \\
  --note /work/dwong/hpo_ref_stage_20261210/code/docs/r1/authorizations/HPO_REF_STAGE_DRAFT_20261210.md \\
  --data-cache-root /work/dwong/screen_fix_20261127/data_cache_20261127T134927Z \\
  --worker-python <reviewed worker python> --workers 16 \\
  --out /work/dwong/hpo_ref_stage_20261210
```

The receipt is `/work/dwong/hpo_ref_stage_20261210/preflight.json`; `verdict: PASS`, `inert: true`,
`worker_runs: 0`, `manager_calls: 0`. A second copy with the same bytes is kept under
`docs/r1/reports/hpo_ref_stage_20261210/` for review.

## Production launch (only after the author signs)

```bash
AR_HARNESS_ROOT=/work/dwong/d3-audit-harness-20261128 \\
  /work/dwong/hpo_ref_smac_20261210/bin/python -m r1.c3.d3.hpo_stage run \\
  --stage-dir /work/dwong/hpo_ref_stage_20261210 --jobs 8
```

The launcher refuses unless the published note is `approved: true` and `signed_by: author`, its
`paper_commit` is the launch checkout, its `plan_sha256` and `preflight_receipt_sha256` match the files in
the stage directory, the launcher hash matches, `r1/` is clean, and the stage directory has no prior `run/`.
Every campaign writes to a fresh `run/campaigns/<campaign_id>/`; every audit writes to a fresh
`run/audits/<campaign_id>/`. Nothing resumes. The stage writes `campaigns.json`, `outcome_table.json`,
`stage.json` and `SHA256SUMS`.

## Accounting, STOPs and acceptance

- **Success:** all 252 campaigns complete, each campaign's `charged_runs.json` is sealed, the pooled
  worker-failure rate is at or below 18.53 % (revision 7 §10; failures are charged and classified), all
  terminal audits are finite, the validated `r1_d3_outcome/v2` HPO-REF table is written, and
  `SHA256SUMS` verifies.
- **STOP:** any preflight FAIL, code/harness/pre-declaration/cache/SMAC/worker pin mismatch, a dirty
  launch checkout, an unadmitted worker `runtime_error`, a failed or non-finite audit seed, a campaign over
  W or the 80-draw cap, a seed outside the declared blocks, a sealed/test/T1 read, or a pooled failure rate
  above 18.53 %. The stage is reported as stopped with the completed campaigns, no table and no contrast.
  The scene is preserved; any remedy needs an author row.
- **Infrastructure:** an attempt lost to the host (kill, reset, connection loss) is not an outcome. The
  reviewed campaign unit seals the lost attempt and starts the whole campaign again in a fresh attempt
  directory, with no attempt limit (R1-NO-TIMEOUT, R1-CARD-SHARE). The audit follows §7.2.
- **Resource reporting:** HPO-REF has no GPU-hour cap. Report worker CPU time, wall time and manager calls;
  reaching no figure stops the work because none is defined for this CPU-only stage.

## What the author approves

One line: **“批准 HPO-REF CPU 阶段：RS 与 SMAC3，七个 T0 节点 6201–6218，W = 20；按已审 preflight 与冻结 rev 7 运行。”**
This approves the stage scope and its inert preflight; it does not change the D.3a/D.3b analyses or any
signed D.3 note. The coordinator publishes the signed note and the stage record; the launcher never pushes
`main`.
