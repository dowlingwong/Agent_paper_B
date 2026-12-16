# compute/20261216-10 — M1 large-model scoring complete on the 181 development rows (tier 1, exploratory)

for: coordinator / local / science

## Stated before the work

- **Task ID.** `compute/20261216-10` (continued): reconcile the running M1 large-model jobs by their recorded IDs, collect the finished results, and deliver the single M1 report once all three models are done (plus the D3-Mini option-order check). Tier 1 development scoring only; no formal stage, paper claim, protected read, teacher choice or signature.
- **Pause and holder.** Checked first: no `PAUSED` marker in `.work-edits/paperbc-flow`; `ENABLED` holds session `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `origin/coord/coordinator:COORDINATOR` names the same Claude Code session 76a2b79d, and fetched `STATE.md` says RUNNING under the explicit owner restart of 16 Dec. No pause blocker.
- **Base SHAs at start.** `origin/main` `a3e98cb7b48647d264126caf1c502beb68deed3a`; `origin/coord/coordinator` `c934db15ae432b386395b2c0104fa7ea691421cd`; `origin/coord/compute` `5dabef8310b5a84dd3a6587f88ec72cc4873ce07`.
- **Next action stated before the work.** Verify the recorded remote job IDs and live host state read-only, submit no duplicate job, collect the three completed model outputs and the D3-Mini option-order output, and write one M1 report. Reuse the verified detached report slot; no new local branch, worktree or remote submission.

## Result

All three large models finished on the same 181 Sweep 2 development rows (21 starts, 7 tasks; inputs `6e9f4355…`, targets `2c68f5a2…`, folds `88c52535…`), with zero failed rows and no coercion or padding. The task training mean is 0.0213 (no-effect 0, conditional 0.0213).

| Forecast (with edit / without edit) | Coverage | Total RPS with | No-effect with | Conditional with | Total RPS without | No-effect without | Conditional without | Brier with / without | ECE all bins with / without | ECE top-1 with / without | s/row with / without |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| D3-Ultra (CPU, BF16) | 181/181 | 0.0290 | 0.0021 | 0.0269 | 0.4823 | 0.4477 | 0.0346 | 0.2781 / 1.1547 | 0.0534 / 0.1576 | 0.2988 / 0.9457 | 9.39 / 8.80 |
| Nemotron 3.5 Lightning (CPU, BF16) | 181/181 | 0.0558 | 0.0021 | 0.0536 | 0.0690 | 0.0059 | 0.0631 | 0.6345 / 0.6749 | 0.1148 / 0.1217 | 0.6060 / 0.6299 | 3.83 / 3.51 |
| GLiDE-27B (two L40S, BF16) | 181/181 | 0.0605 | 0.0028 | 0.0577 | 0.0694 | 0.0024 | 0.0671 | 0.4034 / 0.5089 | 0.0322 / 0.0503 | 0.2606 / 0.3589 | 8.55 / 8.53 |
| D3-Mini baseline (reference from the accepted screen; unchanged) | 181/181 | 0.0344 | 0.0014 | 0.0330 | 0.2302 | 0.2046 | 0.0256 | 0.1980 / 0.6147 | 0.0257 / 0.1084 | 0.1262 / 0.6343 | 0.10 / 0.10 |
| Task training mean (757 training rows) | — | 0.0213 | 0 | 0.0213 | — | — | — | — | — | — | — |

- **Coverage by task (all models, scored/total):** `digits_mlp` 19/19, `openml_breast_w` 16/16, `openml_climate` 29/29, `openml_credit_approval` 29/29, `openml_ionosphere` 23/23, `openml_sonar` 27/27, `tabular_mlp` 38/38. Start-level 95 % intervals over the 21 starts are in each `*_metrics.json`.
- **Frozen rule-layer decisions (descriptive only, no priced-utility or outcome claim):**
  - D3-Ultra: execute 0→1 = 126, 1→0 = 0; keep 0→1 = 32, 1→0 = 0 (execute with/without 126/0; keep with/without 32/0).
  - Lightning: execute 0→1 = 0, 1→0 = 0; keep 0→1 = 6, 1→0 = 11 (execute with/without 181/181; keep with/without 121/126).
  - GLiDE-27B: execute 0→1 = 56, 1→0 = 34; keep 0→1 = 10, 1→0 = 4 (execute with/without 146/124; keep with/without 32/26).
  - D3-Mini baseline: execute 0→1 = 31, 1→0 = 0; keep 0→1 = 44, 1→0 = 9 (execute with/without 181/150; keep with/without 72/37).
- **D3-Mini option order (181/181 rows, reversed order 11…0 mapped back by category id).** Original total RPS 0.034384 → reversed 0.032347 (change −0.002037); no-effect part 0.001378 → 0.001430 (change +0.0000524); conditional part 0.033006 → 0.030917 (change −0.002090). Mean absolute change over all bins: 0.016617. Per-bin mean absolute change in category order `cat_00`…`cat_11`: `[0.009853, 0.011814, 0.015088, 0.015305, 0.022903, 0.010116, 0.034432, 0.021730, 0.014395, 0.019190, 0.014207, 0.010365]` (largest 0.1775 at `cat_10` maximum, not mean). Latency mean 0.105 s/row.
- **Observed diagnostic, no interpretation:** GLiDE-27B returned exactly uniform probability vectors on 146/181 with-edit rows (124/181 without) and exactly one-hot `cat_02` on the remaining 35/57; all 181 rows passed the vector checks and are retained without coercion. The warm synthetic distribution was also uniform. This is reported for the single Science review / Coordinator acceptance; this report makes no ranking or teacher choice.
- **Resources.** D3-Ultra ran 06:35:29Z–07:31:51Z with 48 CPU threads and Lightning 07:31:51Z–07:54:50Z with 32 CPU threads, sequential on deepthought2 (128 logical CPUs; at least 80 CPUs left free). GLiDE ran 06:35:45Z–07:28:06Z on L40S 0+1 with 32/36 layers split, free memory ≥ 6,028 MiB on card 0 and ≥ 7,560 MiB on card 1 during calls (stop rule < 2,048 MiB); the same two foreign python processes (about 13.1 and 12.7 GiB) were present at start and end and were untouched. D3-Mini option order ran 06:35:49Z–06:36:16Z on TASL-7 RTX 4090 under `gpu0.lock`.
- **Recorded job IDs (no new submission this round).** `pbc-20261216-10-m1-cpu` (deepthought2, sequential CPU; `d3ultra_rc=0`, `lightning_rc=0`), `pbc-20261216-10-m1-glide` (deepthought2 L40S 0+1; `glide_rc=0`), `pbc-20261216-10-m1-d3mini-optorder` (TASL-7; `RC=0`). Attempt 1 of the reduced-X fit and its refused shallow-clone invocation remain preserved under `reports/20261216-10-a4-reduced-x/`; no refit was run.

## Evidence and hashes

| Item | Value |
|---|---|
| Report branch / base | `coord/compute`; base `5dabef8310b5a84dd3a6587f88ec72cc4873ce07` |
| D3-Ultra metrics / rows / provenance | `054c763b7687ca4df032bc1f2b7380b40bc31c291497d1934049e409cc44e454` / `f6782708bc8cf26ade24da082650c7ca1124f992e2807253de6608e8bc8218fc` / `277a1099205582f77f53c8950246de7ce74574df71233822db5fc244c4495607` |
| Lightning metrics / rows / provenance | `22c18579db934063dab7ece99397f87f4ec393f7ae8f9b8f28e782eed190235f` / `c510566755a7000781e8386283c417da3173688f459dca27169fbf7cac41d28a` / `6ef44f04623b421bd53c8b1683f9e2e3e091b4ec5650df08e1e12a03bacbcb7c` |
| GLiDE metrics / rows / provenance | `5416f261b9d6621b4e5045a36c36eb2dda4c999ab15e4653a1be65db81208d7c` / `cfcfca4a86a69cd3784a45e33632289b0a6ed6679b711d0f734097f01a202731` / `f665b0aa9b90f3a98d38f88e94080ae6ba3fb9dc10cbfea3c43a53c5f2fad72c` |
| D3-Mini option order metrics / rows | `bc7f2df827d134f8c188c1b7e61dfcadbb3777378178047c5117bb5e15bfc245` / `1937bdb59e8e913ef1555dd330760291b6b8347a14588df7b58c1b4d8da67aca` |
| D3-Mini baseline rows | `fbde175015b3b15ec0b236c564aa2eb768b97eb5b89cde7db8471ea7ed686dfc` |
| Evidence dirs | `reports/20261216-10-m1/{cpu/d3ultra,cpu/lightning,glide,optorder,d3mini_baseline}/` (each with `SHA256SUMS`) |
| Job records | `reports/20261216-10-m1/job-records.json` sha256 `b76b4b0fbd2445c965443d65fd0e138ec04cb1f3832e20405c86039de970b68b` |
| Adapter commit | `18d70f856db3f9e68836e27cce75c1fcb3eed419` (accepted adapters unchanged) |

All raw 12-bin rows (`d3ultra_rows.jsonl`, `lightning_rows.jsonl`, `glide_rows.jsonl`, `d3mini_optorder_rows.jsonl`, and baseline `d3mini_rows_original.jsonl`) are in the evidence dirs for Local's common table.

## Tier, tests, review and next

- **Tier 1.** Exploratory development scoring; no repository code changed and no test suite is implicated. Coordinator technical acceptance owns this report; no Science signature or review is requested here. No ranking, calibration choice or teacher choice is made by Compute.
- **Reconciliation.** No new remote job, retry or duplicate submission. Deepthought2 has no own tmux session or process; deepthought has no tmux server; TASL-7 has no tmux server; dual-v100 has no project process/tmux (tmux not installed); `condor_q -submitter dwong` = 0. D.3c remains P2 and untouched; its STOPs are preserved.
- **Slots and inherited name.** Report slot reused after `--check-reuse` at `5dabef8310b5a84dd3a6587f88ec72cc4873ce07`; local branches 20/20 and worktrees 321/32; no new branch or worktree. Inherited temporary local name `compute-20261209-round155` @ `b787b04b9bc52df53fcedafec55c928a1e639bcf` remains an active worker dependency and is not detached or released by this task. Remote task branch: none new; report destination `coord/compute` (fast-forward, no force).
- **Next.** Coordinator technical acceptance; Local can consume the raw rows for its common table. One Science review decides calibration/teacher/interpretation. The fold-bundle line is reported as a STOP separately; no `compute/20261216-06` D fit started.
