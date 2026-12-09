# D.3b final relay and author table: independent review (Claude, tier E)

Code-Commit: 87c33b55155b0964681d9b771f5491fc909d348a
Verdict: ACCEPTED

## What I reviewed

**Branch.** `compute-20261210-d3b-final` @ `87c33b55155b0964681d9b771f5491fc909d348a`. It has two commits on the
accepted finish deliverable `ce68f446`, and adds `docs/r1/reports/d3b_final_20261210/`:
- the six FINAL_OUT files and `SHA256SUMS`;
- `AUTHOR_TABLE.md` and `RECORD.md`;
- `captures/` holding the F1 and F1b logs and the m4 launcher.

**Report.** `reports/20261210-161-d3b-final-relay.md` on `coord/compute`.

**Method.** I worked in a scratch clone from committed bytes only. Per the coordinator, I read the `results.json`
values to check the table.

## Checks

### 1. Seal

In the committed directory, `sha256sum SHA256SUMS` = `14d24ef5d08fcdc35bfcf4a0c199c1367b9c032b39f7e095cf79df9aa5124fe1`.
This is the FINAL_OUT seal I accepted in `64505785`. `sha256sum --check --strict` returns 6/6 OK. The file digests
match the finish record:

| File | SHA-256 |
| --- | --- |
| `results.json` | `a6e88397…` |
| `analysis.json` | `91d50b8c…` |
| `r1_d3_outcome_v2.json` | `81be8b5a…` |
| `analysis_started.json` | `b42015fe…` |
| `COMPLETE.json` | `c9c35c41…` |
| `signed_d3b_note.md` | `3410b8dd…` |

### 2. Every table cell against `results.json`

I parsed both tables in `AUTHOR_TABLE.md` and compared each cell with the JSON value, formatted as JSON numbers,
`true`/`false` and lists.

- **Arm table.** All 4 rows × 12 columns match exactly.
- **Interval table.** All 5 rows × 7 columns match exactly, in file order.
- **Columns.** The arm columns are all of the `arm_rows` keys. The interval columns are those the coordinator listed.
- **Rounding.** None.
- **Prose.** The table carries no interpretive text.

I cross-checked `results.json` against the sealed sources:
- **D.3a family.** `analysis.json` `families["D.3a"]` equals the published D.3a analysis exactly.
- **D.3b family.** `families["D.3b"]["contrasts"]` equals `paired_gain_intervals` exactly. It covers 5 contrasts,
  "Holm step-down within this family (5 contrasts)", with `a6_entered: false`.
- **Count columns.** Each arm's count columns equal the sums over its 126 repetition-0 rows. A0 and A2 use the
  published D.3a table `85c28272…`; A3 and A5 use the committed D.3b table.
- **Gain column.** `mean_audited_final_gain_sigma` agrees with `analysis.json` `usage.*.mean_y_sigma_units` to the
  last unit in the last place: 0 for A0, and |Δ| ≤ 1.2e-16 for the others (n1).

### 3. Infrastructure line

The table's attempt chain matches the coordinator task record and PLAN `R1-D3B-CHUNK01-INFRA`:

| Attempt | What happened | Sealed chunks |
| --- | --- | --- |
| a01 | Refused at admission before any campaign | none |
| a02 | Chunks 01 and 02 void under §3.1 (PATH and host environment) | none |
| a03 | Chunks 01–07; refused at chunk-08 admission, no chunk directory | 01–07 |
| a04 | Chunk 08 | 08 |
| a05 | Chunks 09–14 | 09–14 |

The admission allowlist (`a065e22f…`, accepted attempts a03 and a04) and the builder mapping agree with this chain.

In the D.3b table, `infra_attempts` is 2 for exactly the 36 `digits_mlp` campaigns, 18 A3 and 18 A5. Those are the
chunk-01 and chunk-02 re-attempts. All other 216 campaigns have 1. In `analysis.json`, `infra_attempts_above_one` is 0
for A0 and A2, and 18 each for A3 and A5.

The source labels are correct:
- the journal;
- `r1_d3_outcome_v2.json` rows `infra_attempts` for A3/A5;
- `analysis.json` `usage.*.infra_attempts_above_one` for A0/A2.

### 4. The F1 count deviation is benign

My F1 check `find /work/dwong -name analysis_started.json -path '*d3b*'` was broader than its purpose. It matched
three files:
- the FINAL_OUT original;
- two copies in the finish wrapper's own capture directories (`finish-capture-20261210a` and `-b`).

All three are `b42015fe…`, byte-identical to the sealed file.

The one-`finish` guarantee rests on four things, and all hold:
1. The m2 record (`7469ab83…`) shows no prior `analysis_started.json`, FINAL_OUT or finish attempt.
2. There is exactly one `final-out-*` directory, which F1b checked.
3. `_finish` creates `--out` exclusively, and the frozen analysis opens `analysis.json` exclusively.
4. `finish.log` shows a single invocation.

F1b then ran the remaining checks: one final-out directory and no running audit. It write-protected FINAL_OUT, both
audit outputs and the staged tree.

F2 provenance is complete:
- the m4 launcher (`f3d3e4d4…`) is committed;
- the D.3a cache is `4b68950c…`, which equals the published D.3a record;
- the D.3b cache is `74adc476…`, inside audit seal `d99f0cee…`.

## Findings

**BLOCKING.** None.

**MAJOR.** None.

**MINOR.** None.

**NIT.**
- **n1.** `results.json` computes the arm gain with `statistics.mean`, and `analysis.json` uses `np.mean`. The two
  differ only in the last unit in the last place (≤ 1.2e-16). The table correctly uses the `results.json` value.
- **n2.** In the infrastructure table, the chunk-01 row could also list a01 (refused at admission before any campaign),
  matching the chunk-08 row's style. The a01 attempt is already stated in the prose.

## Tables for the author

Below are the tables to show the author, with units added, exactly as in `results.json`.

**Arm rows.** Source: `results.json` `arm_rows`. Each arm covers 126 paired campaigns (7 nodes × 18 instances,
repetition 0). The A0 and A2 rows come from the sealed D.3a run. The gain is the mean audited final-versus-start gain
in σ_node units, and arm rows carry no interval (rev 7 §7.3). All other columns are totals over the 126 campaigns.

| Arm | Campaigns | Mean audited final gain (σ_node) | Charged worker runs | LLM calls | Prompt tokens | Completion tokens | Rule skips | Value skips | Keeps | Distinct executed configurations | Kev sidecar GPU time (s) | Kev sidecar service elapsed, `compute_s` (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A0 | 126 | 0.5046104706865205 | 2520 | 2555 | 3030663 | 358805 | 0 | 0 | 501 | 2060 | n/a | n/a |
| A2 | 126 | 0.4644354310289096 | 2500 | 3360 | 4892739 | 467395 | 628 | 196 | 532 | 2155 | n/a | n/a |
| A3 | 126 | 0.5611582049404285 | 2504 | 3316 | 4697135 | 459757 | 513 | 261 | 631 | 2164 | n/a | n/a |
| A5 | 126 | 0.695362298857331 | 2508 | 3295 | 4613805 | 457663 | 435 | 307 | 775 | 2175 | unmeasured | 324.79061948601156 |

**Paired contrasts.** Source: `results.json` `paired_gain_intervals`. These are the frozen D.3b Holm family of five
two-sided contrasts at α = 0.05. Each is a paired difference over the same 126 instances in σ_node units, with an
unadjusted 95 % t interval and a node-stratified bootstrap interval. `p_holm` is Holm-adjusted within the family.

| Contrast | Estimate (σ_node) | 95 % t interval (σ_node) | 95 % bootstrap interval (σ_node) | Holm p | Holm rejection | Instances |
|---|---|---|---|---|---|---|
| A3 − A2 | 0.09672277391151884 | [-0.05036897986279404, 0.24381452768583173] | [-0.038034945994822676, 0.24565891511488452] | 0.3908281723324152 | false | 126 |
| A5 − A2 | 0.23092686782842134 | [0.028454808895886335, 0.43339892676095637] | [0.04511040759153793, 0.436354294806825] | 0.1287200727952671 | false | 126 |
| A3 − A0 | 0.05654773425390785 | [-0.11016991475013649, 0.2232653832579522] | [-0.10024164437766667, 0.21779865478711485] | 0.5031302142618629 | false | 126 |
| A5 − A0 | 0.1907518281708104 | [-0.0068980811907340955, 0.3884017375323549] | [0.009429908615540336, 0.3903217916734077] | 0.23364388740559083 | false | 126 |
| A5 − A3 | 0.13420409391690252 | [-0.01767314531731254, 0.2860813331511176] | [-0.00811801889618752, 0.2866844394001724] | 0.24825092857305367 | false | 126 |

**Notes to show with the tables.**
- **Kev sidecar GPU time.** It is `unmeasured` for A5, because the production path has no independently accepted GPU
  measurement. It is `n/a` for the other arms.
- **Kev service column.** It is the sum of the sidecar's reported `compute_s` over accepted A5 replies.
- **Infrastructure.** The D.3b chunks 01–02 (`digits_mlp`, A3 and A5) were re-attempted once after the void attempt
  a02, so those 36 campaigns have `infra_attempts` 2. Attempt a01 was refused at admission before any campaign. Chunk
  08 was refused at admission in a03 and ran in a04. Chunks 09–14 ran in a05. The A0 and A2 rows have no
  infrastructure re-attempts.

FINAL VERDICT: ACCEPTED (relay seal 14d24ef5d08fcdc35bfcf4a0c199c1367b9c032b39f7e095cf79df9aa5124fe1; AUTHOR_TABLE.md matches results.json exactly) @ 87c33b55155b0964681d9b771f5491fc909d348a
