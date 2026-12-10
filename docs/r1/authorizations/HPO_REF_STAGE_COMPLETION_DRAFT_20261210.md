# HPO-REF CPU stage — audit-completion (remedy B) draft authorization (EVIDENCE)

`compute/20261210-01` · Tier E draft · `approved: false` · `ENGINEERING_ONLY` until signed.
This file authorizes nothing. It is the remedy-B completion prepared after the compute 192 STOP at
216/252 audits. The author signs by copying it to the **new path
`docs/r1/authorizations/hpo_ref_20261210c.md`** (never overwrite `hpo_ref_20261210.md` or
`hpo_ref_20261210b.md`), setting `approved: true`, filling `signed_by: author`, filling the two
`<pending>` fields from the signing checklist, and recording the stage approval under
[R1-STAGE-APPROVAL](../PLAN.md#27-november-2026--stage-approvals-and-daily-reporting-author). That new
path is the one named by `--note` and by the PLAN row.

> This file authorizes the HPO-REF CPU stage audit-completion (remedy B) of the sealed
> `stage-20261210g` scene under R1-HPO-REF-STAGE-B.

```text
stage: hpo_ref
approved: false
label: EVIDENCE
phase: hpo_ref_cpu
signed_by: <pending>
predeclaration: docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md
predeclaration_sha256: 259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af
paper_commit: <pending: the exact clean remedy-B code commit used for the completion checkout>
harness_commit: 9bb416805175149eb87b71f28d77530572aa4bce
analysis_sha256: e10118d32203b77e35399c72ddd63f442dd3fb137b2f6f72830ffd69576c42bb
launcher_sha256: c6610f2e8f8360e9e01844c5faf8215cde2880556c0c074ab44ecc4af32d1af4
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
completion_of: /work/dwong/hpo_ref_stage_20261210/stage-20261210g
completion_seal_sha256: 672ad65fbb4f980edc5e00c46009018e293d5bab373bcfdea982635ef922a012
completion_stop_sha256: 4062d1c3c3c6b283a78c827e5baffd20ca3d75c8003fda65e0c80936cdacb226
completion_audits: 36
completion_nodes: tabular_mlp
```

## What this authorizes

Audit **exactly the 36 `tabular_mlp` campaigns** of the sealed attempt-2 stage
`/work/dwong/hpo_ref_stage_20261210/stage-20261210g` that have no audit. The 252 campaigns and the 216
completed audits are kept and **re-verified by hash**; no campaign is re-run, no completed audit is
re-run, and no audit result is replaced. The completion writes new files only: a fresh completion cache,
a fresh completion scratch tree, a fresh cotenancy log, 36 new audit directories, `outcome_table.json`,
`completion.json`, `stage.json` and `SHA256SUMS.completion`. The original `STOP.json` and `SHA256SUMS`
remain byte-identical; the original manifest must verify before and after the completion.

The 36 audits are the terminal/Y(w)/keep audits of the 36 `tabular_mlp` campaigns that have no audit,
all from the sealed stage. Audits are deterministic per campaign and seed, so completing them changes
no campaign, selection or value; this is a §3.1 infrastructure completion, not a resumed run.

## Why (compute 192 STOP)

The attempt-2 re-run under the signed `hpo_ref_20261210b.md` completed **252/252 campaigns**
(5,040/5,040 worker successes, 3.15 worker-CPU-h) and **216/252 audits** (six nodes 36/36 each). It
stopped at the first `tabular_mlp` audit, `HPO-REF__RS__tabular_mlp__s6201__r0`: the §7.2 audit
subprocess exited rc=1 at the `worker_runtime` interpreter probe. The failed audit directory is empty;
the same probe passes now (10 consecutive launches on the pinned `/ceph` interpreter at
0.135–0.152 s). The attempt's `STOP.json` (sha256 `4062d1c3…`) and `SHA256SUMS`
(sha256 `672ad65f…`, 29,937 entries) verify. No `outcome_table.json` or `stage.json` exists.

The attempt-2 STOP record did not preserve the probe's underlying exception class or timing: the old
`worker_runtime` raised a bare `ValueError` with no cause in the message, and the subprocess wrapper
kept only the last 800 characters of stderr. This preparation fixes the observability gap as well as
the retry.

## What changes in code

| Item | Change |
|---|---|
| `r1/c3/audit.py::worker_runtime` | The §7.2 probe is retried **only** for a transient launch/decode failure, at most **3 attempts, 30 s apart**. The interpreter/package identity check is **not** retried; a version or path mismatch remains an immediate STOP. A final failure names the exception class, message, elapsed seconds, command and timeout. |
| `r1/c3/d3/hpo_stage.py::_subprocess_audit` | A non-zero audit subprocess writes `probe_failure.json` in the audit directory with the return code, elapsed time, command, stdout/stderr tails and time. The STOP message points at that record. |
| `r1/c3/d3/hpo_stage.py::complete_audits` | New `complete-audits` command. It binds the sealed plan/preflight and the new code commit/launcher, verifies the sealed manifest and the exact 216/36 split, preserves the one empty failed audit directory under `preserved-empty-audit-dirs/`, audits the 36 with a **fresh** cache/scratch/cotenancy, re-verifies the original manifest after the audits, builds the validated table and writes its own receipts. |
| `r1/c3/d3/hpo_stage.py::check_completion` | New read-only `check-completion` command used before the run. On the sealed scene it reports 252 campaigns, 216 completed audits, 36 missing audits and the exact missing IDs. |

The campaign unit, method unit, audit unit, analysis unit, pre-declaration, seeds, grid, caps, worker
and audit pins, CPU block and host are unchanged. The completion uses the same frozen §7.2 audit
interpreter and the same sealed campaign paths.

## Engineering evidence before signature

- `check-completion` on the sealed scene (read-only) reports: 252 campaigns, 216 completed audits,
  36 missing audits, all `tabular_mlp`; the only empty audit directory is
  `HPO-REF__RS__tabular_mlp__s6201__r0`; the sealed manifest verifies all 29,937 entries.
- The probe latency measurement on the pinned `/ceph` audit interpreter is 10/10 successes,
  min 0.135 s, median 0.141 s, max 0.152 s. A transient stall above the 30 s probe timeout is the
  only remaining explanation consistent with the recorded scene; moving the interpreter off `/ceph`
  would change a signed pin and is not proposed.
- The remedy-B branch carries focused tests for the bounded retry, the no-retry identity mismatch,
  the preserved cause, the 216/36 scene check, the refusal of a changed completed audit, and a
  synthetic 36-audit completion that preserves the original manifest. The full `r1/tests` suite
  comparison (base versus branch, zero new failure IDs) is recorded in the remedy-B record before
  the note is signed.

## Signing checklist (fill before publication)

1. Merge or check out the reviewed remedy-B code commit. The completion must run with
   `paper_commit` **equal to the checkout HEAD**, with `r1/` clean including untracked files.
2. Fill `paper_commit:` with that exact commit.
3. Fill `launcher_sha256:` with `sha256sum r1/c3/d3/hpo_stage.py` at that commit. The draft value
   `c6610f2e…` is the reviewed candidate; re-hash after any review edit.
4. Do **not** change `plan_sha256`, `preflight_receipt_sha256`, `completion_seal_sha256`,
   `completion_stop_sha256`, the grid or any pin above.
5. Copy to `docs/r1/authorizations/hpo_ref_20261210c.md`, set `approved: true` and
   `signed_by: author`, replace the draft header with the signed statement above, and publish the
   PLAN row. The note's sha256 is recorded in the stage record and the PLAN row.

## Launch (only after the author signs)

```bash
AR_HARNESS_ROOT=/work/dwong/d3-audit-harness-20261128 \
  PYTHONPATH=<clean remedy-B checkout> \
  /work/dwong/hpo_ref_smac_20261210/bin/python -m r1.c3.d3.hpo_stage complete-audits \
  --stage-dir /work/dwong/hpo_ref_stage_20261210/stage-20261210g \
  --note <clean remedy-B checkout>/docs/r1/authorizations/hpo_ref_20261210c.md \
  --jobs 8
```

The launcher refuses unless the signed note matches the sealed plan/preflight and the completion
code/launcher; the sealed manifest verifies; the completed set is exactly 216; the missing set is
exactly the 36 `tabular_mlp` campaigns; no missing audit directory holds a file; no prior completion
output exists; and the CPU block is free. It writes no campaign and makes no manager call. The 36
audits run serially (as the signed stage's audits did); `--jobs 8` records the declared worker/CPU
envelope, not audit parallelism (`audit_parallelism: 1` in the receipts).

## Accounting, STOPs and acceptance

- **Accounting:** 36 audit campaigns (the primary terminal audit plus the observed `Y(w)` and kept
  incumbents), expected about **1.5 CPU-h**; no new campaign worker runs. The 3.15 worker-CPU-h of the
  sealed attempt-2 campaign phase remains charged and reported. No GPU.
- **Success:** all 36 audits complete, every primary terminal audit is finite, the 252-row
  `r1_d3_outcome/v2` table validates, the original manifest still verifies 29,937/29,937, and
  `SHA256SUMS.completion` verifies. `stage.json` reports `existing_audits: 216`,
  `completed_audits: 36`, `manager_calls: 0`.
- **STOP:** any sealed-manifest mismatch (missing or changed file), any extra file in a missing audit
  directory, a missing set other than the 36 `tabular_mlp` campaigns, a probe failure after the three
  bounded attempts, a non-finite audit, a table-validation failure, a prior completion output, or a
  held CPU lease. Pre-lease refusals (the note/plan/preflight/manifest/scope checks and the CPU-lock
  acquisition) fail before the completion writes anything and print `STOP:` only; a failure after
  the lease and the completion start writes `COMPLETION-STOP.json`, preserves the original scene and
  reports. No retry without a new author row.
