# HPO-REF CPU stage — audit-completion attempt 2 draft authorization (EVIDENCE)

`compute/20261210-01` · Tier E draft · `approved: false` · `ENGINEERING_ONLY` until signed.
This file authorizes nothing. It is the attempt-2 completion prepared after the compute 195 STOP
(operator error: the attempt-1 sparse checkout lacked the two repository data files that
`_sigma_table()` reads). It is the successor of the signed `hpo_ref_20261210c.md`, which remains
valid for the sealed scene but cannot authorize a second run because attempt 1 already wrote
`COMPLETION-STOP.json` and `SHA256SUMS.completion` into `run/`.

The author signs by copying this file to the **new path
`docs/r1/authorizations/hpo_ref_20261210d.md`** (never overwrite `hpo_ref_20261210.md`,
`hpo_ref_20261210b.md` or `hpo_ref_20261210c.md`), setting `approved: true`, filling
`signed_by: author`, and filling the `<pending>` fields from the signing checklist. That new path is
the one named by `--note` and by the PLAN row.

> This file authorizes the HPO-REF CPU stage audit-completion attempt 2 of the sealed
> `stage-20261210g` scene under R1-HPO-REF-STAGE-B and the published author row `R1-HPO-REF-STAGE-COMPLETION-RETRY` (main `420266e22`).

```text
stage: hpo_ref
approved: false
label: EVIDENCE
phase: hpo_ref_cpu
signed_by: <pending>
predeclaration: docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md
predeclaration_sha256: 259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af
paper_commit: <pending: the exact clean attempt-2 completion code commit used for the detached checkout>
harness_commit: 9bb416805175149eb87b71f28d77530572aa4bce
analysis_sha256: e10118d32203b77e35399c72ddd63f442dd3fb137b2f6f72830ffd69576c42bb
launcher_sha256: 5711c268a3363fceea2d7d4db9669eebdba48036cb495df6b994fb93d5e22973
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
completion_attempt: 2
completion_preserved_attempt_dir: /work/dwong/hpo_ref_stage_20261210/stage-20261210g/completion-attempt-20261210a
completion_attempt1_stop_sha256: 2e1305fd08537e6dc2649a1514e30163465ad4512456d3d0b735d718972cf6bf
completion_attempt1_manifest_sha256: f5c158bb0cdb671c0e553b6c922d88a8fe3c83f632dccde8aadec18460bc5edc
checkout_mode: full
completion_checkout: full non-sparse detached checkout of paper_commit; the two receipts below moved out of run/; --note is the absolute published main copy copied untracked into the checkout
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

## Why attempt 2 (compute 195 STOP)

Attempt 1 under the signed `hpo_ref_20261210c.md` started once at `2026-12-10T21:56:40Z`, acquired the
0–23 CPU lease at `21:57:31Z`, and stopped at `21:57:56Z` before any audit or worker run. The launcher
raised `FileNotFoundError` in `_sigma_table()`: the report-194 checkout was sparse and omitted
`results/r1/noise/D28_REPAIR_20261027/summary.json` (sha256 `3d12ce05…`) and
`docs/r1/reports/d3_g2_20261127/d3_constants.json` (sha256 `4f5f686b…`). `check-completion` did not
exercise `_sigma_table()`, so the omission was invisible before the lease. The sealed scene is intact:
`run/SHA256SUMS` (`672ad65f…`, 29,937 entries) verifies, `run/STOP.json` (`4062d1c3…`) is unchanged,
252 campaign directories and 216 completed audits are unchanged. The only new files are
`COMPLETION-STOP.json` (`2e1305fd…`) and `SHA256SUMS.completion` (`f5c158bb…`, 29,939 entries).

The once-signed note says no retry without a new author row. The author gave that row on 11 Dec
(`R1-HPO-REF-STAGE-COMPLETION-RETRY`, main `420266e22`); it allows one further attempt after a
reviewed fix and delegates publication of the re-issued note to the coordinator. This draft is that
re-issue.

## What changes in code (attempt-2 preparation)

| Item | Change |
|---|---|
| `r1/c3/d3/hpo_stage.py::check_completion` | Read-only pre-run check now calls `_sigma_table()` and hashes the four audit-phase code paths before it reads the sealed scene. A checkout that lacks the D28 summary or G2 constants stops before any CPU lease. It also accepts `--preserved-attempt` and verifies the attempt-1 receipts; with `--note` it runs the signed-note/pre-lease check (pins, full checkout, host state) too. |
| `r1/c3/d3/hpo_stage.py::_completion_scene` | Refuses both attempt-1 extras inside `run/`. With `preserved_attempt`, it accepts exactly two files outside `run/` — `COMPLETION-STOP.json` and `SHA256SUMS.completion` — at the exact attempt-1 hashes; a third file or a changed byte is a STOP. The original manifest stays strict (`allow_extra=False`). |
| `r1/c3/d3/hpo_stage.py::_verify_completion_note` | An attempt-2 note must carry `completion_attempt: 2`, `checkout_mode: full`, the preserved-directory path and both attempt-1 receipt hashes; each is verified against the directory and the frozen constants. A sparse checkout, or a checkout missing the D28 summary or G2 constants, is a pre-lease STOP. |
| `r1/c3/d3/hpo_stage.py::complete_audits` | Calls `_sigma_table()` **before** `_apply_cpu_block()` and the CPU lease, passes the verified sigma table into the audit loop, and threads the preserved attempt-1 directory through the scene checks. |
| `r1/tests/test_d3_hpo_completion.py` | Adds the sigma-input refusal, the moved-receipts PASS, a third-file refusal, a changed-receipt refusal and a prior completion-manifest refusal. |

The campaign unit, method unit, audit unit, analysis unit, pre-declaration, seeds, grid, caps, worker
and audit pins, CPU block and host are unchanged. The completion uses the same frozen §7.2 audit
interpreter and the same sealed campaign paths.

## Operator step: carry the attempt-1 receipts (only after the author row)

The two attempt-1 receipts move out of `run/` into the preserved sibling directory named above. The
move changes no entry of `run/SHA256SUMS`; it is not a deletion (the files are preserved).

```bash
stage=/work/dwong/hpo_ref_stage_20261210/stage-20261210g
pres="$stage/completion-attempt-20261210a"
test ! -e "$pres"                       # a fresh preserved directory
mkdir "$pres"
sha256sum "$stage/run/COMPLETION-STOP.json"        # 2e1305fd… must match
sha256sum "$stage/run/SHA256SUMS.completion"       # f5c158bb… must match
mv "$stage/run/COMPLETION-STOP.json" "$pres/"
mv "$stage/run/SHA256SUMS.completion" "$pres/"
(cd "$stage/run" && sha256sum -c SHA256SUMS)       # the 29,937 sealed entries still verify
```

`check-completion` then verifies the moved pair and the sealed scene:

```bash
AR_HARNESS_ROOT=/work/dwong/d3-audit-harness-20261128 PYTHONPATH="$PWD" \
  python -m r1.c3.d3.hpo_stage check-completion \
  --stage-dir "$stage" --preserved-attempt "$pres" --note "$note"
```

It writes nothing and must report 252 campaigns, 216 completed audits, 36 missing `tabular_mlp`
audits, the seven `sigma_node` values, the four code hashes and the note hash. Any STOP here is a
pre-lease refusal; `--note` is omitted only before the note is signed.

## Engineering evidence before signature

- Focused suite `r1/tests/test_d3_hpo_completion.py`: **21 passed** at the attempt-2 preparation
  tip; the nine new tests cover the sparse-checkout refusal, the missing pinned input, the
  sigma-source refusal before any lease, the moved attempt-1 receipts, a third preserved file, a
  changed preserved receipt, and the prior completion manifest in `run/`.
- `_sigma_table()` on a full local checkout returns the seven frozen values and the pinned
  `3d12ce05…` / `4f5f686b…` inputs; this is the check that the attempt-1 sparse checkout missed.
- Full-suite base vs tip: recorded in the preparation record before signature (zero new failure IDs;
  the only delta is the new tests).
- The attempt-1 scene facts above are read from the compute 195 report and the sealed manifest; the
  attempt-2 code does not read a label, an evaluation value or a sealed outcome.

## Signing checklist (fill before publication)

1. Check out (detached) the reviewed attempt-2 code commit; never run from a main merge commit.
   The checkout must be **full (non-sparse)**: `git sparse-checkout list` empty, and both
   `results/r1/noise/D28_REPAIR_20261027/summary.json` and
   `docs/r1/reports/d3_g2_20261127/d3_constants.json` present at their pinned hashes.
2. Fill `paper_commit:` with that exact commit. `check-completion --preserved-attempt <dir>
   --note <signed note copy>` must pass on it, and `_sigma_table()` must return the seven frozen
   values.
3. Re-hash `launcher_sha256:` with `sha256sum r1/c3/d3/hpo_stage.py` at that commit (this draft
   carries `5711c268…`, the launcher hash at the preparation tip; re-hash after any review edit).
4. Do **not** change `plan_sha256`, `preflight_receipt_sha256`, `completion_seal_sha256`,
   `completion_stop_sha256`, the attempt-1 hashes, the grid or any pin above.
5. Copy to `docs/r1/authorizations/hpo_ref_20261210d.md`, set `approved: true` and
   `signed_by: author`, replace the draft header with the signed statement, and publish the PLAN row.
6. Copy that published note, untracked, into the completion checkout's `docs/`, and pass its absolute
   path to `--note`; do not commit it, so `HEAD` stays `paper_commit` and `r1/` stays clean.

## Launch (only after the author signs)

```bash
AR_HARNESS_ROOT=/work/dwong/d3-audit-harness-20261128 \
  PYTHONPATH=<full detached checkout of paper_commit> \
  /work/dwong/hpo_ref_smac_20261210/bin/python -m r1.c3.d3.hpo_stage complete-audits \
  --stage-dir /work/dwong/hpo_ref_stage_20261210/stage-20261210g \
  --note <absolute path of the published main copy>/docs/r1/authorizations/hpo_ref_20261210d.md \
  --jobs 8
```

The launcher refuses unless the signed attempt-2 note matches the sealed plan/preflight and the
completion code/launcher; `_sigma_table()` passes before the lease; the preserved attempt-1 pair is
exactly two files at the frozen hashes; the sealed manifest verifies with no extra file; the completed
set is exactly 216; the missing set is exactly the 36 `tabular_mlp` campaigns; no missing audit
directory holds a file; no prior completion output exists; and the CPU block is free. It writes no
campaign and makes no manager call.

## Accounting, STOPs and acceptance

- **Accounting:** 36 audit campaigns, expected about **1.5 CPU-h**; no new campaign worker runs. The
  3.15 worker-CPU-h of the sealed attempt-2 campaign phase remains charged and reported. No GPU.
- **Success:** all 36 audits complete, every primary terminal audit is finite, the 252-row
  `r1_d3_outcome/v2` table validates, the original manifest still verifies 29,937/29,937, and
  `SHA256SUMS.completion` verifies. `stage.json` reports `existing_audits: 216`,
  `completed_audits: 36`, `manager_calls: 0`.
- **STOP:** any sealed-manifest mismatch, any extra file (including the attempt-1 pair left inside
  `run/`), a changed or third preserved receipt, a missing set other than the 36 `tabular_mlp`
  campaigns, a missing sigma/code input, a non-finite audit, a table-validation failure, a prior
  completion output, or a held CPU lease. Pre-lease refusals fail before the completion writes
  anything; a failure after the lease writes `COMPLETION-STOP.json` and preserves the scene. No retry
  without a new author row.
