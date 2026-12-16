# local/20261216-16 — audited-increment sidecar for Kev-Decision and the M1 signed utility column (tier 2 / tier 1 development)

for: coordinator / compute / science

## Stated before the work

- **Task ID.** `local/20261216-16` (P0; the only Local card in the fetched 16 Dec queue; tier 2 engineering plus tier 1 development analysis). D.3c remains P2 and untouched.
- **Pause and holder.** No `.work-edits/paperbc-flow/PAUSED`; `ENABLED` holds session `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `origin/coord/coordinator:COORDINATOR` names the same Claude Code session; `STATE.md` says RUNNING under the explicit owner restart. No pause blocker.
- **Base SHAs at start.** `origin/main` `910f19f98` (latest PLAN commit at fetch); task base = accepted `local/20261216-15` commit `b753323f236328810e1975caa87fff3840df3df0` (card says -15 is merged together with this card after one matched suite); `origin/coord/local` `35795f2d09d33d51b2e2c307324ffc5f3508a57d`. Latest fetched `origin/coord/coordinator` at completion `f8600c4f789987382189ab9afcf1a315e5a0a02f` (next card `local/20261216-17` is queued).
- **Next action stated before the work.** Add the audited-increment sidecar materializer and bindings, teach both loaders to accept it by digest, add the M1 signed priced utility column with paired contrasts and reference rows, run synthetic/affected tests, one matched full suite on final code, push the detached task branch and report. Reuse the verified Local task slot; zero new local branches/worktrees.

## Result (five lines)

- **Delivered on remote task branch** `local-20261216-16-audited-increments` @ `48b52f72fa9bd683999c34e00d7d64b1f8c44a23` (tree `96093e00746fdd16e50df193f89ae2514d255948`), parent `b753323f236328810e1975caa87fff3840df3df0`; pushed fast-forward, advertised SHA verified. No local branch created; no new worktree; no remote job, submission, protected/test read, model call or service launch by Local.
- **Sidecar materializer delivered (`r1/c3/kev_fold_increments.py`).** Writes `increments.jsonl` with exactly `proposal_id, root_id, task, delta_label, label_kind` plus `increments_manifest.json` binding both train/dev label receipts (`f06e37a9…`, `de95b218…`), the P3 split digest (`b5967dd7…`), the folds digest (`88c52535…`) and the fold-bundle attempt-4 manifest digest (`244b37ed…`). Uses the same allowlist reader (`read_table_train_dev` / `read_labels_train_dev` → `release.traindev_labels`) and the same 72 train/dev roots; does not change the fold bundle or its digests. `divergent` rows carry `delta_label: null`; `rule_noop` rows carry `delta_label: 0.0` and follow the frozen selector specification; duplicates have `label_kind: null, delta_label: null`. Refuses evaluation-half fields, unknown roots, a second row for an id, and any soft target that does not equal the released `labels.soft_label` recomputation from the increment on the fold rows.
- **Both loaders accept the sidecar by digest.** `kev_fold_selector` and `m1_table` expose `--increments-dir`, `--expected-increments-sha256`, `--expected-increments-manifest-sha256`; without the sidecar they behave exactly as before (old tests pass unchanged). The selector verifies the sidecar's fold-bundle digest against the actual `fold_inputs_manifest.json` digest and overlays increments only after validating root/task/label kind/soft presence, so Kev-Decision now has common support when the sidecar exists. `m1_table` applies the sidecar to the 181 development rows and adds, for every forecast and for fixed `run_all`/`skip_all` reference policies, signed priced utility in noise units `(retained_increment − 0.1·sigma_node·charged_run)/sigma_node` under the frozen A5 rules, with agreements kept, task-equal means, within-task start bootstrap, paired contrasts against the task training mean and supervised Kev, and supported counts per task before scoring. Local has no host access, so the real sidecar and 181-row utility are not computed here; the updated local M1 rerun on the cleared copies still reports `not_computed` with 0 supported rows (no sidecar) and reproduces the accepted RPS; exact Compute commands are below.
- **Affected tests.** Python 3.14.5 venv `venv-bc-20261216`, `python -B -m pytest -q -p no:cacheprovider -rfE r1/tests/test_kev_fold_increments.py r1/tests/test_kev_fold_materialize.py r1/tests/test_kev_fold_selector.py r1/tests/test_m1_table.py r1/tests/test_selector_ranking.py r1/tests/test_kev_fold_inputs.py` → **46 passed, 0 failed** (4.90 s). 13 new synthetic cases: soft sign contradiction refused, divergent/no-op/duplicate semantics, digest/unknown-root/duplicate/eval-field refusals, sidecar-enabled Kev-Decision support, both-criteria agreement, planted lower-error setting with lower utility, and utility contrasts/reference policies. Full suite on final code `48b52f72f`: **136 failed / 5,405 passed / 169 skipped / 56 errors / 61 subtests passed in 1,325.70 s**; 192 sorted unique FAILED/ERROR IDs, canonical sha256 `3e9973e6…` identical to the `b753323f` base set (0 new, 0 missing).
- **Review verdict / tier.** Tier 1 development finding + tier 2 engineering: no Science review, formal review loop or author signature; Coordinator technical acceptance owns acceptance. No frozen/pinned file, PLAN row, STOP, attempt, limit, branch, worktree or existing accepted code changed. D.3c P2 untouched.

## Delivered files and hashes

| File | SHA-256 at `48b52f72f` |
|---|---|
| `r1/c3/kev_fold_increments.py` | `8ccd2aca406174d8295fb902e3ff8653b71f304720efcd0b4e0c62fe6f6ffbf6` |
| `r1/c3/kev_fold_selector.py` | `c78783fe3f6688988f1feb40921556f8b65c4d778cd744149144bbeef003e3f9` |
| `r1/c3/m1_table.py` | `d3a566699769b7142335bd0797f2763ea4fea96efa8fcbbf58ea32414a164828` |
| `r1/tests/test_kev_fold_increments.py` | `d8653668b6bc704df209b09142a04db1d0d57a4540e75cfee768c188933bf7b4` |
| `r1/tests/test_kev_fold_selector.py` | `b0a067f0c468ffb880549253dac996191d47c6a995e0918505e1f415905b0264` |
| `r1/tests/test_m1_table.py` | `43bdf21be67ed4dfeff4465aaad3dcb9d5c2413f3a20455e2b51d4746ca36ae2` |

## M1 utility column (tier 1 development; no paper claim or model/teacher choice)

- **Supported counts before scoring.** Local copies without the sidecar: 0/181 rows have an audited increment (`audited_increment_rows_by_task = {}`), so every forecast and both fixed reference policies report `status: not_computed, supported_rows: 0`; no utility is imputed from soft targets or `delta_hat`. Once Compute materializes the sidecar and reruns the table, the result records `roster.audited_increment_rows_by_task` and each forecast's `signed_priced_utility.supported_by_task`; the command requires the sidecar manifest and rows digests.
- **Definition.** Under the frozen A5 rule layer: `skip = 0`, `run_discard = −0.1`, `run_keep = retained/sigma_node − 0.1`, where `retained = 0` on a no-op and the audited `delta_label` otherwise; agreements are included as zero differences.
- **Forecasts and contrasts.** Every forecast row carries `signed_priced_utility` with `task_equal`, `pooled`, `bootstrap` (95% within-task start resampling, 2,000 draws, seed 20261216), `supported_by_task`, and `contrasts.task_training_mean` / `contrasts.supervised_kev_4b` (paired difference on common supported rows, agreements kept, same bootstrap). Top-level `utility_reference_policies` carries `run_all` (run+keep every supported row, charging one run) and `skip_all` (skip every row, utility 0), with the same contrasts and intervals.
- **Local rerun.** The updated table on the cleared copies (`.scratch/card16-m1-local-nosidecar.json`) reproduces the accepted task-equal RPS for D3-Mini (`0.030121`) and all other forecasts, and remains `not_computed` for utility until the sidecar exists. No model, teacher or prompt choice is made here.

## Exact commands for Compute

1. **Sidecar materialize (deepthought2, fresh output directory).** Use a full clean clone of the accepted task commit `48b52f72fa9bd683999c34e00d7d64b1f8c44a23` on deepthought2; do not modify fold-bundle attempt 4.

```sh
ROOT=/tmp/pbc-20261216-16-kev-increments
SRC=$ROOT/src   # full clean clone at 48b52f72fa9bd683999c34e00d7d64b1f8c44a23
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PYTHONPATH="$SRC" /home/dwong/anaconda3/bin/python3 -B -m r1.c3.kev_fold_increments \
  --folds /work/dwong/paperb/grouped_dev_audit_v1/attempt-01/folds.json \
  --fold-inputs /work/dwong/paperb/kev_fold_inputs_v1/attempt-04 \
  --expected-fold-bundle-sha256 244b37ed2231990960ba804a8e4e6d7b355d3d581d52bcbbcc1d002fc892ee86 \
  --sweep1-table /ceph/srv/dwong/paperb/b2-ab79b4ce-20261119T002306Z/table \
  --sweep1-release /work/dwong/s2_release_20261123/release_sweep1_traindev \
  --sweep1-receipt f06e37a95266aa3267f978dd1d471722f418c1b6b34f6212df6dfd2b7eb665c1 \
  --sweep2-table /work/dwong/s2_audit_20261122/table \
  --sweep2-release /work/dwong/s2_release_20261122/release_sweep2_traindev_v2 \
  --sweep2-receipt de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c \
  --out /work/dwong/paperb/kev_fold_increments_v1/attempt-01
INC=/work/dwong/paperb/kev_fold_increments_v1/attempt-01
INC_SHA=$(sha256sum "$INC/increments.jsonl" | awk '{print $1}')
INC_MAN_SHA=$(sha256sum "$INC/increments_manifest.json" | awk '{print $1}')
```

2. **Stage the committed cleared model rows for M1** (deepthought2; `SRC` above):

```sh
STAGE=/ceph/dwong/m1-scoring-20261216/card16-inputs
mkdir -p "$STAGE"
git -C "$SRC" fetch origin coord/compute
git -C "$SRC" show origin/coord/compute:reports/20261216-06-m1-models/d3mini/d3mini_rows.jsonl > "$STAGE/d3mini_rows.jsonl"
git -C "$SRC" show origin/coord/compute:reports/20261216-10-m1/cpu/d3ultra/d3ultra_rows.jsonl > "$STAGE/d3ultra_rows.jsonl"
git -C "$SRC" show origin/coord/compute:reports/20261216-12-glide-cpu-scoring/glide_rows.jsonl > "$STAGE/glide_cpu_rows.jsonl"
sha256sum "$STAGE"/d3mini_rows.jsonl "$STAGE"/d3ultra_rows.jsonl "$STAGE"/glide_cpu_rows.jsonl
# expected: fbde1750…686dfc, f6782708…8218fc, f72c4eef…d15822
```

3. **M1 table with signed utility (fresh output; requires the sidecar above):**

```sh
PYTHONPATH="$SRC" /home/dwong/anaconda3/bin/python3 -B -m r1.c3.m1_table \
  --dev-inputs /ceph/dwong/m1-scoring-20261216/data/dev.inputs.jsonl \
  --dev-targets /ceph/dwong/m1-scoring-20261216/data/dev.targets.jsonl \
  --folds /ceph/dwong/m1-scoring-20261216/data/folds.json \
  --train-targets /ceph/dwong/qwen4_20261206/roster-decision-20261207/train.targets.jsonl \
  --model d3-mini="$STAGE/d3mini_rows.jsonl" \
  --model d3-ultra="$STAGE/d3ultra_rows.jsonl" \
  --model glide-27b-cpu="$STAGE/glide_cpu_rows.jsonl" \
  --vector supervised_kev_4b=/ceph/dwong/qwen4_20261206/scoring-inputs/pred-kev-4b-dev.jsonl \
  --missing-baseline 'lightgbm=no cleared 181-row vector' \
  --missing-baseline 'base_kev_4b=no cleared 181-row vector' \
  --missing-model 'nemotron-lightning=no valid readout' \
  --expected-sha256 model:d3-mini=fbde175015b3b15ec0b236c564aa2eb768b97eb5b89cde7db8471ea7ed686dfc \
  --expected-sha256 model:d3-ultra=f6782708bc8cf26ade24da082650c7ca1124f992e2807253de6608e8bc8218fc \
  --expected-sha256 model:glide-27b-cpu=f72c4eefd614defc904aaa748d2ad3e22ae1bd6e27d29a8c475de29b6ad15822 \
  --expected-sha256 vector:supervised_kev_4b=429bdea08c2bfc3806b980e27a106f319001105928ebe94cd4078fc3df0a8ded \
  --increments-dir "$INC" \
  --expected-increments-sha256 "$INC_SHA" \
  --expected-increments-manifest-sha256 "$INC_MAN_SHA" \
  --out /work/dwong/paperb/m1-card16/attempt-01.json
```

4. **Selector, only when all 27 Kev fold fits exist** (copy/stage the 27 fit directories and the fold inputs/sidecar on one host; `FIT_ROOT` is the directory holding `pbc-20261216-12-kev-fit-f{fold}-{lr}-s{seed}-attempt01`):

```sh
FIT_ROOT=/path/to/27/fit/dirs
FIT_ARGS=""
for f in 0 1 2; do for lr in 1e-5 3e-5 1e-4; do for s in 0 1 2; do
  FIT_ARGS="$FIT_ARGS --fit-dir $FIT_ROOT/pbc-20261216-12-kev-fit-f${f}-${lr}-s${s}-attempt01"
done; done; done
PYTHONPATH="$SRC" /home/dwong/anaconda3/bin/python3 -B -m r1.c3.kev_fold_selector \
  --fold-inputs /work/dwong/paperb/kev_fold_inputs_v1/attempt-04 \
  $FIT_ARGS \
  --expected-fold-inputs-sha256 244b37ed2231990960ba804a8e4e6d7b355d3d581d52bcbbcc1d002fc892ee86 \
  --increments-dir "$INC" \
  --expected-increments-sha256 "$INC_SHA" \
  --expected-increments-manifest-sha256 "$INC_MAN_SHA" \
  --out /work/dwong/paperb/selector-card16/attempt-01.json
```

## Tests and review

- **Affected tests** (final code `48b52f72f`): 46 passed / 0 failed in 4.90 s, Python 3.14.5 venv `venv-bc-20261216`, thread limits 1. New tests cover sidecar fields and bindings, divergent/no-op/duplicate semantics, soft-target sign contradiction, evaluation-half/unknown-root/duplicate-id/digest refusals, sidecar-enabled selector support, criteria agreement, a planted lower-error setting with lower utility, and utility contrasts/reference policies/bootstrap.
- **Matched full suite on final code `48b52f72f`** (`AR_HARNESS_ROOT` = `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/frozen18h`, harness `9bb416805175149eb87b71f28d77530572aa4bce`; fresh `TMPDIR=/tmp/pb-local-card16-suite.P0AuLR`; Python 3.14.5 venv `venv-bc-20261216`; thread limits 1; LightGBM off path; `--continue-on-collection-errors`; one run at a time; job `bash-52567408071c40f1`): **136 failed / 5,405 passed / 169 skipped / 56 errors / 61 subtests passed in 1,325.70 s**; log `.scratch/card16-suite-20261216/final-48b52f72f.log` sha256 `d089456a5a7cd5395ceefe7cc6a4fb7ff65925c831284b0203fc917688b18db1`. Sorted unique FAILED/ERROR IDs: **192**, canonical sha256 `3e9973e6cf6657a6eb86c0bf30b86228e9f625cbe7d6c0296760c0cf821af2f0`; against the `b753323f` base list: **new 0, missing 0** (the stored line list differs only because pytest truncates two monitor-protocol parameter IDs with a trailing ` failed]`; same 192 tests). Three earlier environment variants are preserved as non-receipts under `.scratch/card16-suite-20261216/env-*` (compute harness outer with missing PyYAML in the Local venv: one environment-only extra failure `test_gemma_context_pilot::test_pinned_context_patch_is_narrow`; no harness root: many harness-dependent failures/errors; nested `frozen18h/harness` path is not the repo root: many errors).
- **Review verdict / tier:** Tier 1/2; no Science review, formal review loop or author signature; Coordinator technical acceptance owns acceptance. No D.3c work (P2), no frozen/pinned/PLAN edit, no protected/test/gate/C1/predict-only/T1 read, no real model/service/campaign launch, no remote job or billing ID created or changed by Local.
- **What decided alone.** Sidecar schema (exactly the five requested fields) and null semantics (`divergent` no increment, `rule_noop` 0.0, duplicate unlabelled); manifest bindings to both receipts, P3 split, folds and fold-bundle attempt-4 digests; strict refusal of evaluation-half fields, unknown roots, duplicate ids and soft-target disagreement via released `soft_label`; loader overlay ordering and fail-closed root/task/label-kind/soft-presence checks; utility definition in noise units, agreements kept, task-equal aggregation, within-task start bootstrap, paired contrasts and `run_all`/`skip_all` references; refusing to fabricate a local sidecar and supplying exact Compute commands instead.

## State, slots, jobs, next

- **No active Local job after this report.** Full-suite job `bash-52567408071c40f1` completed (earlier environment-variant jobs `bash-4ac016c3f63543e0`, `bash-3ff1f87459544f30`, `bash-fb8edd72e9594787` all completed and preserved as non-receipts). No remote job/submission/billing ID created or changed by Local; Compute job `pbc-20261216-12-kev-fits-rest26` (remaining Kev fold fits on TASL-7) is active and untouched.
- **Slots.** Task slot `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-wrapper-recovery-20261213` is clean/detached at full SHA `48b52f72fa9bd683999c34e00d7d64b1f8c44a23`; `--check-reuse` passed after preserving its ignored `r1/c3/__pycache__` outside the slot; dependency: Coordinator technical acceptance and publication of the task branch. Report slot `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/local-report-20261213-90-storage-inventory` reused from fetched `origin/coord/local` `35795f2d09d33d51b2e2c307324ffc5f3508a57d` to carry this report. No worktree added/removed/pruned; local branches **20/20**, worktrees **321/32**; suite cache preserved outside slots.
- **Inherited temporary local name.** Assigned local worktree remains on `mac-screen-arff-content-20261127` @ `cb684870f939eec3a32b499a11a6bcce44d4dd57` with old WIP preserved/untouched; dependency for Coordinator collection after acceptance; no other inherited local name.
- **Next.** Coordinator technical acceptance/publication of `local-20261216-15` and `local-20261216-16` in one merge batch after a matched suite; Compute materializes the sidecar, reruns M1 with the signed utility column (reporting supported counts per task first), and runs the selector once all 27 fits exist; Science later reads the M1 table as exploratory development evidence only. D.3c remains P2; all pins/STOPs/attempts/limits preserved. Publication to `main` belongs to the Coordinator.
