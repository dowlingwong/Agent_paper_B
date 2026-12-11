# HPO-REF final record — de-duplicated random search and SMAC3 reference rows on the D.3 T0 instances

**Status.** Publication copy of the accepted HPO-REF evidence. The independent result review
`review-20261211-hpo-result-claude` @ `c19c68aa` accepted the completion and the single analysis with
wording fixes W1–W4; those fixes are applied in this `RECORD.md`. The four rows are **descriptive reference
rows**. They are not a Holm family and carry no verdict on the HPO proposers.

**Task and authority.**

- Task: `compute/20261210-01` — HPO-REF preparation, stage launch, audit completion, the single analysis, and this record.
- PLAN §10 rows: 10 Dec (a) `R1-HPO-REF-STAGE`; 10 Dec (b) `R1-HPO-REF-STAGE-B`;
  10 Dec (c) `R1-HPO-REF-STAGE-REMEDY-B`; 10 Dec (d) `R1-HPO-REF-STAGE-COMPLETION`;
  11 Dec (a) `R1-HPO-REF-STAGE-COMPLETION-RETRY`; 11 Dec (c) `R1-HPO-REF-STAGE-COMPLETION-B`.
- Signed note for the runs that produced this record:
  `docs/r1/authorizations/hpo_ref_20261210d.md`, sha256 `13e3e8ab159087cb1418a6fa11d2fef69c42a7642a077de3a755aa6c27cbc77e`.
  The earlier notes `hpo_ref_20261210.md` (`b2c4fa1f…`), `…b` (`d1ca8933…`) and `…c` (`9a5773d1…`) are on
  `main`; this record does not copy or alter them.
- Base `origin/main` for this assembly: `cddfdf26dfc74c91da8fa438725ad7bc27c1af3c`.
- Run code: `39914c8f54992549d3c06a017c118c7c2a8e6782` (full, non-sparse, clean checkout); harness
  `9bb416805175149eb87b71f28d77530572aa4bce`; analysis `r1/c3/d3_analysis.py` `e10118d3…`.
- Result review: `review-20261211-hpo-result-claude` @ `c19c68aa`, file
  `docs/r1/reviews/HPO_REF_RESULT_CLAUDE_REVIEW_20261211.md` — **ACCEPTED WITH MINOR WORDING FIXES W1–W4**.
- Completion result review: `review-20261211-hpo-completion2-result` @ `1862b3d3` — **ACCEPTED WITH MINORS**.
- No code, note, pin, table or sealed file was changed by this assembly. The files below are byte copies of the
  accepted artifacts; only this `RECORD.md` and the directory `SHA256SUMS` are new.

## 1. Result

Reference rows on the same 126 paired T0 instances as D.3a (7 nodes × 18 instances), outcome in `sigma_node`
units. Each row is the paired difference `Y(arm) − Y(reference)`.

| Contrast | Estimate (σ_node) | Unadjusted 95 % t interval | 95 % bootstrap interval | Paired instances |
|---|---:|---|---|---:|
| RS − A0 | −0.209338 | [−0.655910, +0.237233] | [−0.662367, +0.177813] | 126 |
| SMAC3 − A0 | +0.053277 | [−0.329511, +0.436064] | [−0.338682, +0.395096] | 126 |
| RS − A2 | −0.169163 | [−0.615022, +0.276695] | [−0.620298, +0.220622] | 126 |
| SMAC3 − A2 | +0.093452 | [−0.272563, +0.459466] | [−0.280642, +0.421844] | 126 |

**Descriptive; unadjusted 95 % intervals; no p-value, Holm or verdict.** Each row has `n_nodes = 7`,
`n_instances = 126`, `df = 119`, and its `se`; no row carries `p_two_sided`, `p_holm`, `reject_holm` or
`holm_direction`. The family status is `descriptive (R1-D3-HPO-REF; outside the Holm families; no verdict)`.

The pooled rows hide large between-node heterogeneity, so the per-node means are shown here **beside the pooled
estimate** (mean paired difference in σ_node units; `n = 18` per node). These are descriptive cell means, not
separate tests.

| Node (n = 18) | RS − A0 | SMAC3 − A0 | RS − A2 | SMAC3 − A2 |
|---|---:|---:|---:|---:|
| `digits_mlp` | −0.122 | −0.066 | −0.129 | −0.073 |
| `openml_breast_w` | −0.259 | −0.140 | −0.259 | −0.141 |
| `openml_climate` | −2.402 | −2.490 | −2.810 | −2.898 |
| `openml_credit_approval` | +0.238 | +0.466 | +0.204 | +0.432 |
| `openml_ionosphere` | +1.260 | +1.375 | +1.267 | +1.381 |
| `openml_sonar` | +0.771 | +1.211 | +0.842 | +1.282 |
| `tabular_mlp` | −0.952 | +0.018 | −0.300 | +0.671 |
| **Pooled (126)** | **−0.209** | **+0.053** | **−0.169** | **+0.093** |

**Descriptive; unadjusted 95 % intervals; no p-value, Holm or verdict.** All four pooled intervals include
zero. For example, RS − A0 runs from −2.40 on `openml_climate` (sd 5.93) to +1.26 on `openml_ionosphere`;
SMAC3 − A0 is −2.49 on `openml_climate` and +1.37 on `openml_ionosphere`. The wide pooled intervals reflect
that heterogeneity.

## 2. What ran, in order

| Attempt | Directory | Outcome |
|---|---|---|
| Stage attempt 1 (original, note `b2c4fa1f…`) | `stage-20261210f` | 252 campaigns, 5,040/5,040 worker successes, 3.218 worker-CPU-h; STOP at the first audit: `KeyError: 'openml_climate'` from the wrong sigma table. Never audited, read for outcome or tabled. |
| Stage attempt 2 (remedy-A re-run, note `d1ca8933…`) | `stage-20261210g` | 252 campaigns, 5,040/5,040 worker successes, 3.1451 worker-CPU-h; 216/252 audits, then STOP at the first `tabular_mlp` audit: the §7.2 worker-python probe failed (cause not preserved; the probe passes now). Sealed at `run/STOP.json` `4062d1c3…`. |
| Completion attempt 1 | `stage-20261210g/completion-attempt-20261210a` | 0 audits; `FileNotFoundError` for the missing D28 summary after the lease. Preserved pair `2e1305fd…` / `f5c158bb…`. |
| Completion attempt 2 | `stage-20261210g` | 36/36 missing `tabular_mlp` audits completed; 0.9318 audit-CPU-h. `completion.json` `3ab26844…`; `stage.json` `5b033fca…`; 252 audits total. |
| Single analysis | `analysis-20261211a` | One `d3_analysis analyse --hpo-ref` run, rc 0, `report.json` `6547c280…`; exact D.3a/D.3b reproduction (§3). |

The stage attempt-2 STOP is deliberately preserved in `run/STOP.json`; it is the historical stage STOP, not
the final state. The later `stage.json` and `completion.json` are the completion receipts. The completion
re-verified the 29,937-entry sealed manifest before and after, appended only the 36 missing audits and their
caches, and did not alter the 216 completed audits. `completion.json` records
`manifest_reverified_after: true`.

`outcome_table.json` has **252 rows** (126 RS, 126 SMAC3), 36 per node, 252 unique ids and 0 non-finite float
fields. The row order is the frozen builder's canonical `(arm, node, seed, repetition)` order — **not "plan
order"** (W1). All 252 rows are present; no row is selected by completion order.

## 3. Reproduction of the published D.3a/D.3b analysis

The single `d3_analysis analyse --hpo-ref` run used the frozen script at `e10118d3…` and the frozen inputs:
D.3a table `85c28272…`, D.3b table `81be8b5a…`, D.3b note `3410b8dd…`, rev 7
`259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af`, and the HPO table `cdd4f29f…`.
`reproduction.json` records the comparison against `docs/r1/reports/d3b_final_20261210/analysis.json`:

| Item | Result |
|---|---|
| `families["D.3a"]` | exact |
| `families["D.3b"]` | exact |
| `families["D.3a"]` vs `d3a_analysis_20261201/d3_analysis_20261201.json` | exact |
| `usage["D.3a"]` / `usage["D.3b"]` | exact / exact |
| `secondary["D.3a"]` / `secondary["D.3b"]` | exact / exact |
| `readings` / `design` | exact / exact |

The only differences from the published D.3b analysis are additive or expected: `inputs` (the relative
pre-declaration path and `hpo_ref_sha256`); `reference_rows` (from `not_run` to the four rows); a new
`usage["HPO-REF"]`; a new `secondary["HPO-REF"]`; and `secondary.runs_to_match`, which gains `RS` and `SMAC3`
keys while its nine existing arm entries (`A0`, `A0R`, `A1`, `A2`, `A3`, `A5`, `EGATE`, `FIXR3`, `LADDER`)
stay equal. Those two additive keys are listed here because the earlier report omitted them (W2). No mismatch,
so the analysis is not a STOP.

## 4. Usage

| Item | Value |
|---|---|
| Campaigns | 252 (126 RS, 126 SMAC3), each 20 worker runs, `W = 20` |
| Worker runs | 5,040; 5,040 successes; pooled failure rate `0.0`; 0 manager calls |
| RS proposals | 2,394 draws (19.0 per campaign): the start run plus 19 drawn configurations, 0 rule skips, 0 duplicates |
| SMAC3 proposals | 2,520 asks (20.0 per campaign); proposals total 4,914 |
| LLM calls / tokens | 0 / 0 |
| Proposer GPU | **no GPU** (W3); the frozen analysis prints `["None"]` for the null `gpu_model` |
| Campaign CPU | 11,322.381 s = **3.1451 worker-CPU-h** |
| Completion audits | 3,354.449 s = **0.9318 audit-CPU-h** for the 36 `tabular_mlp` audits |
| Earlier 216 audits | 7,090 distinct audit seed runs, ≈3.94 audit seed-h at the smoke rate (≈5.2 h wall) |
| Stage attempt 1 campaigns | 3.218 worker-CPU-h, charged separately; never audited, read for outcome or tabled |
| Declared bound | 37.5 CPU-h; the completed work is well below it |
| Mean Y | RS 0.295 σ_node; SMAC3 0.558 σ_node |
| Campaigns with an improving keep | RS 89/126; SMAC3 122/126 |

The completion ran on CPUs 0–23 of `deepthought` with `--jobs 8`, audit parallelism 1, and no GPU. The
completion co-tenancy log records 8 workers per capture and foreign occupancy of 898–940 processes and
17,916.6–24,114.2 MiB RSS (17.50–23.55 GiB); counts and memory only. No other user's process was touched.

## 5. Files, sources and hashes

All sizes are bytes. `source` is the file on `deepthought` (except `reproduction.json`, which is the committed
report artifact on `origin/coord/compute`). Every copied file was hashed locally and against the deepthought
original; the two values agree for every row.

| File here | SHA-256 | Bytes | Source |
|---|---|---:|---|
| `report.json` | `6547c2804d61038170d4f1a71502341de3e611ec0bec319979bbef7687e7267a` | 85,070 | `/work/dwong/hpo_ref_stage_20261210/analysis-20261211a/report.json` |
| `reproduction.json` | `619294f35ca57705533f22df2890677525c5b610997ad5a20720becd0243f1b4` | 1,014 | `origin/coord/compute` `reports/20261211-202-reproduction.json` |
| `outcome_table.json` | `cdd4f29fa3920dc66a1f603e42284b1ca934eb433504031db99f72def0d6e4bc` | 375,698 | `…/stage-20261210g/run/outcome_table.json` |
| `stage.json` | `5b033fcae58e53e35a72f68af09139554c9a62eaa359bd87d317722c05df3cf6` | 2,792 | `…/stage-20261210g/run/stage.json` |
| `completion.json` | `3ab2684460074436db63f5b23ff8e329f140afb9e37f49c4da24c494e958c0ed` | 15,380 | `…/stage-20261210g/run/completion.json` |
| `SHA256SUMS.completion` | `6029600500002d6a75f656988b572d23b030af16df65fdcd49bbe35cc697bc31` | 5,466,512 | `…/stage-20261210g/run/SHA256SUMS.completion` |
| `completion-cotenancy.log` | `720ac8e27a4737256784a1ce615126a7d7c8e2a4d79d6fce1010e5fc0ec2753c` | 17,316 | `…/stage-20261210g/run/completion-cotenancy.log` |
| `run/STOP.json` | `4062d1c3c3c6b283a78c827e5baffd20ca3d75c8003fda65e0c80936cdacb226` | 1,285 | `…/stage-20261210g/run/STOP.json` |
| `run/SHA256SUMS` | `672ad65fbb4f980edc5e00c46009018e293d5bab373bcfdea982635ef922a012` | 5,085,365 | `…/stage-20261210g/run/SHA256SUMS` |
| `run/campaigns.json` | `277036900b09e8ab98b60c4416edeeeb6cc768b2c0e69f29ade47b00720e78cc` | 78,415 | `…/stage-20261210g/run/campaigns.json` |
| `completion-attempt-20261210a/COMPLETION-STOP.json` | `2e1305fd08537e6dc2649a1514e30163465ad4512456d3d0b735d718972cf6bf` | 2,425 | `…/stage-20261210g/completion-attempt-20261210a/COMPLETION-STOP.json` |
| `completion-attempt-20261210a/SHA256SUMS.completion` | `f5c158bb0cdb671c0e553b6c922d88a8fe3c83f632dccde8aadec18460bc5edc` | 5,085,529 | `…/stage-20261210g/completion-attempt-20261210a/SHA256SUMS.completion` |

Other bound hashes: signed note `13e3e8ab…`; plan `7d831adc567c1ecbe2e2b8d0b24ab3f084c567516174404e757d45df9f76c51e`;
preflight `f3bc87c1f2276b3d4ece6bb4487e13b63f2e07f79266b3e6eba38fd609474738`; launcher
`5711c268a3363fceea2d7d4db9669eebdba48036cb495df6b994fb93d5e22973`; `r1/c3/audit.py`
`efab80b206ad34329d6160f07d2a51df7beb880686e2794cbee2a3d53209e286`; D28 summary
`3d12ce058c584d862b683bf9e0c79b8c1f7609343c7b62b839c00c4a83c34310`; G2 constants
`4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93`; completion cache
`99d28bb62feab7699def5885a123d1bd6f84cbc0f931b7de4b60506ef6c1e358`.

## 6. Verification at assembly

1. Twelve evidence files were assembled: 11 copied from `deepthought`, and `reproduction.json` taken from the
   committed report on `origin/coord/compute`. Each was hashed locally; every hash equals the source hash
   (`sha256sum` on the remote path where applicable) and the hash the accepted reports and review bind.
2. A detached, read-only session `tmux:hpo-final-verify-20261211a` (pane 1180946) ran `sha256sum -c --quiet`
   on the two sealed manifests in `stage-20261210g/run`:
   - `run/SHA256SUMS`: `672ad65f…`, **29,937 entries**, rc 0;
   - `run/SHA256SUMS.completion`: `60296005…`, **32,280 entries**, rc 0.
   The capture is `/work/dwong/hpo_final_verify_20261211a/verify-sealed.txt` and
   `…/verify-completion.txt`. This is a read-only re-verification of the same tree report 200 verified after
   the completion; it changes no file.
3. `report.json` was reproduced against the published D.3a/D.3b analysis exactly (§3), independently checked
   by `review-20261211-hpo-result-claude` from the committed bytes.
4. The four descriptive rows were recomputed by the reviewer from each row's `per_node` (`n`, mean, sd): the
   estimate is the 126-instance mean of the paired differences, `se` is the pooled within-node value with
   119 df / 126, and the t half-width is `1.98009988 × se` (t(0.975, 119)), with the bootstrap interval
   reported beside it. The estimator is the same one the frozen script applies to D.3a.
5. The completion receipt binding is intact: 216 existing + 36 completed = 252 audits; sealed manifest
   29,937 re-verified before and after; `run/STOP.json` `4062d1c3…` unchanged; preserved attempt-1 pair
   `2e1305fd…` / `f5c158bb…`.

## 7. How to verify this directory

From this directory:

```bash
sha256sum -c SHA256SUMS
```

`SHA256SUMS` lists the 12 evidence files and this `RECORD.md` (13 entries). The two stage manifests (`run/SHA256SUMS` and
`SHA256SUMS.completion`) are preserved evidence for the full stage tree, which remains on `deepthought`; they
verify only where that tree exists:

```bash
cd /work/dwong/hpo_ref_stage_20261210/stage-20261210g/run
sha256sum -c SHA256SUMS
sha256sum -c SHA256SUMS.completion
```

The 36 new audit directories and the per-campaign trees are deliberately not copied here; they stay on
`deepthought` behind `SHA256SUMS.completion`. This directory carries the tables, receipts, manifests and the
analysis output that the accepted review publishes.

## 8. Wording fixes W1–W4

- **W1.** The table order is the frozen builder's canonical `(arm, node, seed, repetition)` order, **not "plan
  order"** (§2).
- **W2.** The additive `usage["HPO-REF"]` and `secondary.runs_to_match` `RS`/`SMAC3` entries are listed among
  the analysis additions (§3).
- **W3.** The proposer used **no GPU**; `["None"]` is the frozen script's string form of the null
  `gpu_model` (§4).
- **W4.** The result and per-node tables carry "descriptive; unadjusted 95 % intervals; no p-value, Holm or
  verdict" beside the numbers, and the per-node means are shown beside the pooled rows (§1).

## 9. What this record does not say

It does not rank RS against SMAC3, or either against A0/A2: all four intervals include zero at this size. It
is not a gate read, not a D.3 family and not a claim about an HPO proposer. HPO-REF remains optional for the
submission under `R1-D3-HPO-REF`. No test or evaluation partition was read for this record.
