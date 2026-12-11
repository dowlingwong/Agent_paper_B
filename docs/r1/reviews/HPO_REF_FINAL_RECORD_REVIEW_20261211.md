# HPO-REF final record review — independent, fresh reviewer

**Reviewed.** `compute-20261211-round203` @ `ea4344254220df6f9873d41c050d986482f32232` (first review),
re-reviewed after fixes at `99b8938ed9473b45abf53f9bc82a10eb9301b84a`; base `origin/main`
`cddfdf26dfc74c91da8fa438725ad7bc27c1af3c`; one commit at first review, two at re-review. The diff against
`origin/main` adds only `docs/r1/reports/hpo_ref_final_20261211/` (13 files at first review, 14 after fixes).

**Authority used.** Accepted result review `review-20261211-hpo-result-claude` @ `c19c68aa`
(`docs/r1/reviews/HPO_REF_RESULT_CLAUDE_REVIEW_20261211.md`); completion result review
`review-20261211-hpo-completion2-result` @ `1862b3d3` (ACCEPTED WITH MINORS); acceptance card
`compute/20261210-01` section "HPO-REF result ACCEPTED … assemble the record for main".

**Method.** Read-only. I extracted the branch tree with `git archive` to a scratch directory (the review
worktree is based on `origin/main`, so the new directory is not checked out), hashed the committed bytes, and
re-hashed the deepthought originals over `ssh deepthought 'sha256sum …'`. I ran only reads on
`/work/dwong/hpo_ref_stage_20261210/stage-20261210g/run`; no stage file was written or moved. I did not touch
`origin/compute-20261211-round203`. This reviewer had no prior involvement in the HPO-REF unit.

## 1. Diff scope and packaging

`git diff --name-status origin/main origin/compute-20261211-round203` returns exactly 13 additions and no
modifications/deletions:

```
A docs/r1/reports/hpo_ref_final_20261211/RECORD.md
A docs/r1/reports/hpo_ref_final_20261211/SHA256SUMS
A docs/r1/reports/hpo_ref_final_20261211/SHA256SUMS.completion
A docs/r1/reports/hpo_ref_final_20261211/completion-attempt-20261210a/COMPLETION-STOP.json
A docs/r1/reports/hpo_ref_final_20261211/completion-attempt-20261210a/SHA256SUMS.completion
A docs/r1/reports/hpo_ref_final_20261211/completion.json
A docs/r1/reports/hpo_ref_final_20261211/outcome_table.json
A docs/r1/reports/hpo_ref_final_20261211/report.json
A docs/r1/reports/hpo_ref_final_20261211/reproduction.json
A docs/r1/reports/hpo_ref_final_20261211/run/SHA256SUMS
A docs/r1/reports/hpo_ref_final_20261211/run/STOP.json
A docs/r1/reports/hpo_ref_final_20261211/run/campaigns.json
A docs/r1/reports/hpo_ref_final_20261211/stage.json
```

No code, note, pin, table or sealed file outside the new directory is changed. There is no `.DS_Store`, scratch
directory, editor backup, or other stray file in the added tree, and no duplicate copy of an artifact. Every
committed file except `SHA256SUMS` itself is listed in `SHA256SUMS`.

**However, one card-required file is missing from the commit** — see B1 in the findings.

## 2. File hashes

The committed bytes were checked against `SHA256SUMS` with `sha256sum -c SHA256SUMS`:

```
sha256sum:  completion-cotenancy.log: No such file or directory
completion-attempt-20261210a/COMPLETION-STOP.json: OK
completion-attempt-20261210a/SHA256SUMS.completion: OK
completion.json: OK
outcome_table.json: OK
RECORD.md: OK
report.json: OK
reproduction.json: OK
run/campaigns.json: OK
run/SHA256SUMS: OK
run/STOP.json: OK
SHA256SUMS.completion: OK
stage.json: OK
[exit 1]
```

The 12 present entries match the manifest and the accepted report/review bindings exactly:

| File | Observed SHA-256 | Source original |
|---|---|---|
| `report.json` | `6547c2804d61038170d4f1a71502341de3e611ec0bec319979bbef7687e7267a` | deepthought `analysis-20261211a/report.json` |
| `reproduction.json` | `619294f35ca57705533f22df2890677525c5b610997ad5a20720becd0243f1b4` | `origin/coord/compute` `reports/20261211-202-reproduction.json` |
| `outcome_table.json` | `cdd4f29fa3920dc66a1f603e42284b1ca934eb433504031db99f72def0d6e4bc` | deepthought `stage-20261210g/run/outcome_table.json` |
| `stage.json` | `5b033fcae58e53e35a72f68af09139554c9a62eaa359bd87d317722c05df3cf6` | deepthought `stage-20261210g/run/stage.json` |
| `completion.json` | `3ab2684460074436db63f5b23ff8e329f140afb9e37f49c4da24c494e958c0ed` | deepthought `stage-20261210g/run/completion.json` |
| `SHA256SUMS.completion` | `6029600500002d6a75f656988b572d23b030af16df65fdcd49bbe35cc697bc31` | deepthought `stage-20261210g/run/SHA256SUMS.completion` |
| `completion-attempt-20261210a/COMPLETION-STOP.json` | `2e1305fd08537e6dc2649a1514e30163465ad4512456d3d0b735d718972cf6bf` | deepthought preserved attempt-1 pair |
| `completion-attempt-20261210a/SHA256SUMS.completion` | `f5c158bb0cdb671c0e553b6c922d88a8fe3c83f632dccde8aadec18460bc5edc` | deepthought preserved attempt-1 pair |
| `run/STOP.json` | `4062d1c3c3c6b283a78c827e5baffd20ca3d75c8003fda65e0c80936cdacb226` | deepthought `stage-20261210g/run/STOP.json` |
| `run/SHA256SUMS` | `672ad65fbb4f980edc5e00c46009018e293d5bab373bcfdea982635ef922a012` | deepthought `stage-20261210g/run/SHA256SUMS` |
| `run/campaigns.json` | `277036900b09e8ab98b60c4416edeeeb6cc768b2c0e69f29ade47b00720e78cc` | deepthought `stage-20261210g/run/campaigns.json` |
| `RECORD.md` | `7299d6aa471fdb8240c095ab0b95fda88f229ffc9a5e64d5c5f593fb61c6fa4f` | this assembly (manifest self-entry) |

The ten deepthought originals in the table were independently re-hashed over ssh and each equals the expected
manifest value. The eleventh deepthought original, `completion-cotenancy.log`, was also re-hashed over ssh and
equals `720ac8e27a4737256784a1ce615126a7d7c8e2a4d79d6fce1010e5fc0ec2753c` (17,316 bytes); it is absent from
the commit (B1). The `reproduction.json` hash equals
`git show origin/coord/compute:reports/20261211-202-reproduction.json | sha256sum` (1,014 bytes), and the
committed `reproduction.json` is the same 1,014-byte object.

`completion-cotenancy.log` **is not in the commit**, so its listed hash `720ac8e2…` cannot be checked from the
branch. It does exist in the assembler's own worktree (`.wt-r203`) and hashes correctly there
(`720ac8e27a4737256784a1ce615126a7d7c8e2a4d79d6fce1010e5fc0ec2753c`, 17,316 bytes): running
`sha256sum -c SHA256SUMS` in that worktree gives all 13 entries `OK`, exit 0. The omission is therefore a
commit/packaging error, not a content-corruption error.

## 3. Sealed manifests on deepthought

Read-only re-verification in `/work/dwong/hpo_ref_stage_20261210/stage-20261210g/run`:

```
SHA256SUMS entries: 29937
sha256sum -c --quiet SHA256SUMS          -> rc=0
SHA256SUMS.completion entries: 32280
sha256sum -c --quiet SHA256SUMS.completion -> rc=0
```

Both counts and both hashes (`672ad65f…`, `60296005…`) agree with the record and with the accepted review. I
issued only `sha256sum`/`wc` reads against the stage tree.

## 4. Wording fixes W1–W4

All four are present:

- **W1.** `RECORD.md` §2 and §8 say the order is the frozen builder's "canonical `(arm, node, seed, repetition)`
  order — **not "plan order"**". The committed table is in fact sorted by that key (see §5 below).
- **W2.** §3 lists the additive `usage["HPO-REF"]`, `secondary["HPO-REF"]`, and the `secondary.runs_to_match`
  `RS`/`SMAC3` keys among the differences from the published D.3b analysis; §8 repeats it. I confirmed the
  report has exactly those additive keys and that the nine pre-existing `runs_to_match` arms (`A0`, `A0R`, `A1`,
  `A2`, `A3`, `A5`, `EGATE`, `FIXR3`, `LADDER`) are unchanged.
- **W3.** §4 and §8 say **no GPU** and explain that `["None"]` is the frozen script's string form of the null
  `gpu_model`.
- **W4.** The exact sentence "Descriptive; unadjusted 95 % intervals; no p-value, Holm or verdict." appears
  immediately after the pooled table (§1, line 39) and again immediately after the per-node table (line 58).
  The per-node table has the pooled row as its last row, with `n = 18` per node stated above it.

## 5. Numbers against the committed JSON

I recomputed all four pooled rows from `report.json`'s `per_node` (each node `n = 18`), using the declared
estimator: estimate = 126-instance mean; `se = sqrt(pooled within-node variance with 119 df / 126)`; t half-width
`1.98009988 × se`.

| Row | Estimate (recomputed) | se (recomputed) | t interval (recomputed) | RECORD |
|---|---:|---:|---|---|
| RS − A0 | −0.209338427541 | 0.225529787604 | [−0.655909933, +0.237233078] | match |
| SMAC3 − A0 | +0.053276780567 | 0.193317225738 | [−0.329510635, +0.436064196] | match |
| RS − A2 | −0.169163387884 | 0.225169750132 | [−0.615021983, +0.276695207] | match |
| SMAC3 − A2 | +0.093451820225 | 0.184846511839 | [−0.272562735, +0.459466376] | match |

The 28 per-node cells in RECORD.md (7 nodes × 4 rows, 3 d.p.) all equal the corresponding `per_node.mean`; the
pooled row (−0.209, +0.053, −0.169, +0.093) also matches. `n_nodes = 7`, `n_instances = 126`, `df = 119` for all
four rows; no row carries `p_two_sided`, `p_holm`, `reject_holm` or `holm_direction`; the family status is
`descriptive (R1-D3-HPO-REF; outside the Holm families; no verdict)`.

`outcome_table.json`: 252 rows; 126 `RS` + 126 `SMAC3`; 36 rows per node (18 + 18); 252 unique campaign ids;
126 unique instances; 0 non-finite float fields; all rows `status: complete`; row order is exactly sorted by
`(arm, node, instance_seed, repetition)`, first `RS/digits_mlp/6201/0`, last `SMAC3/tabular_mlp/6218/0`.

Usage and CPU cross-checks:

- 5,040 worker runs, all 252 campaigns `ended_on: worker_runs`; 2,394 RS proposals (19.0/campaign); 2,520 SMAC3
  proposals (20.0/campaign); 4,914 proposals total; 0 rule skips, 0 duplicates, 0 LLM calls/tokens, 0 proposer
  GPU-seconds.
- `stage.json`: `worker_seconds = 11,322.381141` → **3.1451 worker-CPU-h**; `worker_successes = 5,040`;
  `worker_failures = 0`; `pooled_failure_rate = 0.0`; `manager_calls = 0`; `audits = 252`;
  `existing_audits = 216`; `completed_audits = 36`; `sealed_manifest_entries = 29,937`; `cpu_block = 0-23`;
  `jobs = 8`; `audit_parallelism = 1`.
- `completion.json`: 36 `new_audit_receipts`, all `tabular_mlp`; sum of `seconds = 3,354.448854` →
  **0.9318 audit-CPU-h**; `manifest_reverified_after: true`; preserved attempt-1 pair `2e1305fd…` /
  `f5c158bb…`.
- Attempt-1 stage receipt (read-only on deepthought): `stage-20261210f/run/campaigns.json` has 252 campaigns,
  5,040/5,040 worker successes, `worker_seconds` sum 11,586.538595 → **3.2185 ≈ 3.218 worker-CPU-h**; its
  `STOP.json` is the `KeyError: 'openml_climate'` STOP.
- `usage["HPO-REF"]`: mean Y RS 0.295272, SMAC3 0.557887; `secondary["HPO-REF"]`:
  `campaigns_with_improving_keep` 89/126 and 122/126.

Reproduction: I compared `report.json` with `docs/r1/reports/d3b_final_20261210/analysis.json` and
`docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json` directly. `design`, `readings`,
`families["D.3a"]`, `families["D.3b"]`, `usage["D.3a"]`, `usage["D.3b"]`, `secondary["D.3a"]`,
`secondary["D.3b"]` are exact; `families["D.3a"]` is also exact against the D.3a analysis; the nine
`runs_to_match` arms are exact. The only differences are `inputs` (relative pre-declaration path and the
`hpo_ref_sha256`), `reference_rows` (`not_run` → four computed rows), the new `usage["HPO-REF"]`, the new
`secondary["HPO-REF"]`, and `runs_to_match` gaining `RS`/`SMAC3`. This matches §3 and `reproduction.json`'s
`*_exact: true` fields.

STOP vs completion: `run/STOP.json` (`4062d1c3…`) is the historical attempt-2 stage STOP
(`worker python probe failed`, 252 records); `stage.json` (`5b033fca…`) and `completion.json` (`3ab26844…`) are
the later completion receipts with `status: complete` and 36/36 missing audits done. `RECORD.md` §2 states this
distinction explicitly.

## 6. No verdict, no test/evaluation data

The HPO-REF rows and `reference_rows` carry the descriptive status, with no p-value/Holm/verdict fields; the
record explicitly says the rows are descriptive and carry no verdict, and does not rank RS/SMAC3. The four
intervals all include zero. The added directory contains no test/evaluation table or path, and `RECORD.md` says
"No test or evaluation partition was read for this record."

## Findings

**Blocking**

- **B1 — `completion-cotenancy.log` is required and listed but not committed.** The acceptance card explicitly
  requires `completion-cotenancy.log`, and `SHA256SUMS` lists it as
  `720ac8e27a4737256784a1ce615126a7d7c8e2a4d79d6fce1010e5fc0ec2753c`. The branch tree has only 13 files and
  does not contain it, so `sha256sum -c SHA256SUMS` from a checkout of the branch fails with
  `completion-cotenancy.log: No such file or directory` (exit 1). This contradicts `RECORD.md` §5/§6/§7, which
  say twelve evidence files were assembled and that `sha256sum -c SHA256SUMS` verifies the directory. The file
  exists in the assembler's worktree and hashes correctly; it was excluded by `.gitignore:3:*.log`
  (`git check-ignore -v` confirms) and never force-added. Fix by force-adding the 17,316-byte file to the
  record branch (`git add -f docs/r1/reports/hpo_ref_final_20261211/completion-cotenancy.log`) and committing;
  the manifest already has the correct entry, so no hash regeneration is needed for this fix.

**Minor**

- **M1 — co-tenancy summary range and units do not match the log.** `RECORD.md` §4 says "901–940 processes,
  17.9–24.1 GiB". The log content in the assembler's worktree (the only available copy; see B1) has
  `foreign_processes` 898–940 and `foreign_rss_mib` 17,916.6–24,114.2, i.e. 17.50–23.55 GiB (the 17.9/24.1
  figures are MiB/1000 mislabelled as GiB). Correct the sentence (or state the MIB fields directly) and
  regenerate the `RECORD.md` entry in `SHA256SUMS` if RECORD.md changes.

**Nits**

- None beyond B1's consequences for §5/§6/§7 wording. The `SHA256SUMS` count itself (13 entries = 12 evidence
  files + `RECORD.md`) is correct and the assembler's local tree verifies; the defect is only that one of those
  13 is not in the commit.

**Not findings.** The missing artifact is not a content problem: every present byte matches its deepthought or
`coord/compute` source, both sealed manifests re-verify, and every recomputed number and W1–W4 wording is
correct.

## Remediation and re-review

1. On `compute-20261211-round203` (or a successor), `git add -f` the `completion-cotenancy.log` and commit it;
   do not alter the record branch from this review.
2. Re-run `sha256sum -c SHA256SUMS` from a clean checkout: all 13 entries must be `OK`.
3. Optionally correct M1 in `RECORD.md` and regenerate its `SHA256SUMS` line, then re-run the check.
4. Re-review only the delta: no analysis re-run and no stage-tree change are needed.

FINAL VERDICT (first review, tip `ea4344254`): NOT ACCEPTED

## Re-review after fixes (tip `99b8938e`)

**Reviewed.** `origin/compute-20261211-round203` @ `99b8938ed9473b45abf53f9bc82a10eb9301b84a`
(previous `ea4344254`), two commits on `cddfdf26d`. Read-only re-check from a fresh `git archive` of the new
tip; no record, stage, or branch writes.

- **B1 closed.** `completion-cotenancy.log` is now committed as the exact copied file: 17,316 bytes, sha256
  `720ac8e27a4737256784a1ce615126a7d7c8e2a4d79d6fce1010e5fc0ec2753c`, equal to the deepthought original. A
  clean checkout of the new tip runs `sha256sum -c SHA256SUMS` with **13/13 entries OK, exit 0**. The
  regenerated `SHA256SUMS` has sha256
  `f95c3b4fddffc79dcc708426bcc0aa0a97310b874f64ebe0a830b26203c591eb` and 13 entries.
- **M1 closed.** `RECORD.md` §4 now says 8 workers per capture and foreign occupancy of **898–940 processes**
  and **17,916.6–24,114.2 MiB RSS (17.50–23.55 GiB)**, matching the 72-capture log.
- **Diff scope.** Against `origin/main`, the branch still only adds the **14 files** under
  `docs/r1/reports/hpo_ref_final_20261211/` (13 manifest-listed files including the log, plus `SHA256SUMS`);
  no modification outside the directory, no strays, no duplicates.
- **Every evidence hash still matches.** All 11 deepthought originals re-hashed read-only over ssh equal the
  manifest values; `reproduction.json` still equals
  `origin/coord/compute:reports/20261211-202-reproduction.json` (`619294f3…`, 1,014 bytes). `report.json`
  (`6547c280…`), `stage.json` (`5b033fca…`), `completion.json` (`3ab26844…`) and `outcome_table.json`
  (`cdd4f29f…`) are unchanged.
- **W1–W4 unchanged.** Canonical `(arm, node, seed, repetition)` / not “plan order”; additive
  `usage["HPO-REF"]`, `secondary["HPO-REF"]` and `runs_to_match` `RS`/`SMAC3` listed; “no GPU” for `["None"]`;
  the descriptive/unadjusted/no-p/no-verdict sentence still sits beside both tables with the per-node means
  beside the pooled row.
- **Numbers unchanged.** Recomputed four pooled rows, SEs and t-intervals are identical to the first review
  (e.g. RS − A0 −0.209338428, se 0.225529788, t [−0.655910, +0.237233]); 252 rows / 126 RS + 126 SMAC3 / 36
  per node / 0 non-finite; 5,040 worker runs; 2,394 RS draws; 2,520 SMAC3 asks; 3.1451 h campaign CPU;
  0.9318 h completion CPU; mean Y 0.295 / 0.558; improving keeps 89/126 and 122/126. The old→new diff is only
  `RECORD.md` §4 (M1), the regenerated `SHA256SUMS`, and the added log.

FINAL VERDICT: ACCEPTED
