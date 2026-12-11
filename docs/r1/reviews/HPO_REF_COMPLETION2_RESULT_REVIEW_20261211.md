# HPO-REF audit-completion attempt 2 — independent result review (fresh reviewer)

**Verdict: ACCEPTED WITH MINORS.** No blocking finding. The single held
`d3_analysis analyse --hpo-ref` run may proceed after the two minor process/wording
items below are noted (they do not require re-running the completion or changing
the result).

## Reviewed artifacts

| Item | Value |
|---|---|
| Deliverable report | `reports/20261211-200-hpo-completion2-complete.md` |
| Deliverable branch | `origin/compute-20261211-round200` @ `7567bd594aa946efdffdcc34dec7ada13f56349a` |
| Remote evidence | `reports/20261211-200-capture.txt` |
| Deliverable manifest | `reports/SHA256SUMS-200` (2 entries at the 200 tip; both verify) |
| Authority base | `origin/main` @ `cddfdf26dfc74c91da8fa438725ad7bc27c1af3c` |
| Authority note | `docs/r1/authorizations/hpo_ref_20261210d.md`, sha256 `13e3e8ab159087cb1418a6fa11d2fef69c42a7642a077de3a755aa6c27cbc77e` |
| Prior code review | `review-20261211-hpo-completion2-claude` @ `0096147735fd97d43cad1d35c571b8dc5062719b` (conditions D1–D2) |
| Remote scene | `deepthought` (`dwong`), `/work/dwong/hpo_ref_stage_20261210/stage-20261210g` |
| Remote checkout | `/work/dwong/hpo_ref_stage_20261210/code-hpo-completion2-full` @ `39914c8f54992549d3c06a017c118c7c2a8e6782` |

At the start of this review  `origin/coord/compute` was `7567bd594`, as stated in
the report. During the review it advanced to `373bcb281` (compute 201, an unrelated
A4 Sweep-1 report). The reviewed 200 tip `7567bd594` is unchanged and intact; see
minor **m2** for the manifest consequence on the newer branch tip.

## Method

- Fresh worktree `.review-r200` created from `origin/main` `cddfdf26d` on new
  branch `review-20261211-hpo-completion2-result`; no other worktree was used or
  disturbed.
- Read-only SSH to `deepthought` as `dwong`. Read-only commands only:
  `sha256sum`, `sha256sum --quiet -c`, `git rev-parse`, `git status --porcelain`,
  `git sparse-checkout list`, `git config --bool core.sparseCheckout`, `find`, `ls`,
  `stat`, `ps`, `condor_q`, `tail`, and JSON parsing/counting in `python3`.
- No campaign, audit, note, manifest, receipt, scratch tree or other user's process
  was written, moved, deleted or signalled. No analysis was run.
- No individual outcome, label or evaluation value was printed or inspected; only
  counts, validity booleans, schema/stage metadata and hashes are reported below.
- Where the remote host was reachable, the committed capture was independently
  re-derived. Every check below that could be re-run remotely was re-run.

## Success criteria (authority note)

| # | Criterion | Observation | Result |
|---|---|---|---|
| 1 | All 36 audits complete | 252 audit dirs; 36 `tabular_mlp`; 0 empty; 36 completion receipts for 36 unique `tabular_mlp` ids; all 36 receipt `outcome_row_sha256` and `audit_sha256sums_sha256` match the files on disk; `completed_campaign_ids` = receipt set; those 36 ids have 0 entries in the sealed 29,937-entry manifest | PASS |
| 2 | Every primary terminal audit finite | 252 `Y_final.jsonl` rows, `primary: true` for all 252; 0 non-finite numeric fields in `Y_final` (14,400 numeric fields); 0 non-finite in `g7_audit.json` (2,998 fields) and `Y_w.jsonl` (53,872 fields); 0 dirs with non-finite | PASS |
| 3 | 252-row `r1_d3_outcome/v2` table validates | `schema r1_d3_outcome/v2`, `stage HPO-REF`, 252 rows, 252 unique campaign ids, 126 RS / 126 SMAC3, 36 rows in each of the seven nodes, `repetitions 1`, 10 audit seeds per row; table `predeclaration_sha256` = `25960536…`; `noise_source_sha256` = `3d12ce05…`; `sigma_node` = the seven frozen values; 0 non-finite float fields; each row's key fields match its `audit/outcome_row.json` (252/252, 0 mismatch) | PASS |
| 4 | Original `run/SHA256SUMS` still verifies 29,937/29,937 | `wc -l` 29,937; `sha256sum --quiet -c SHA256SUMS` rc 0, no failures; file sha256 `672ad65f…`; unique campaign dirs 252, unique old audit dirs 216, scratch entries 15,073 | PASS |
| 5 | `SHA256SUMS.completion` verifies | `wc -l` 32,280; `sha256sum --quiet -c SHA256SUMS.completion` rc 0, no failures; file sha256 `6029600500002d6a75f656988b572d23b030af16df65fdcd49bbe35cc697bc31` | PASS |
| 6 | `stage.json` reports 216 existing, 36 completed, 0 manager calls | Observed exactly `existing_audits 216`, `completed_audits 36`, `manager_calls 0`; also `campaigns 252`, `audits 252`, `status complete`, `mode audit-completion`, `worker_runs 5040`, `worker_successes 5040`, `worker_failures 0`, `worker_seconds 11322.381141`, `proposals 4914` | PASS |

### Sealed scene

- `run/STOP.json` sha256 `4062d1c3c3c6b283a78c827e5baffd20ca3d75c8003fda65e0c80936cdacb226`.
- Attempt-1 receipts moved outside `run/` to
  `stage-20261210g/completion-attempt-20261210a/`, exactly two regular files:
  `COMPLETION-STOP.json` `2e1305fd08537e6dc2649a1514e30163465ad4512456d3d0b735d718972cf6bf`
  and `SHA256SUMS.completion` `f5c158bb0cdb671c0e553b6c922d88a8fe3c83f632dccde8aadec18460bc5edc`.
  No third file; no `COMPLETION-STOP.json` inside the preserved dir or inside `run/`.
- The preserved `SHA256SUMS.completion` is a frozen attempt-1 receipt whose entries
  were relative to `run/`; it is not a standalone post-attempt-2 manifest and is not
  expected to verify from its new directory. Its own bytes hash to `f5c158bb…`, which
  is the binding the note and PLAN row require. The two receipt file hashes are the
  preserved-pair check, and they match.
- `run/` now contains the expected additions (36 new audit dirs, `completion.json`,
  `stage.json`, `outcome_table.json`, completion cache, completion scratch,
  completion co-tenancy log, `SHA256SUMS.completion`, preserved empty-audit probe);
  the original sealed manifest still verifies exactly, which proves no sealed
  campaign or old audit file was rewritten.

### Outputs

| Item | Observed sha256 |
|---|---|
| `completion.json` | `3ab2684460074436db63f5b23ff8e329f140afb9e37f49c4da24c494e958c0ed` (status `complete`, `manifest_reverified_after: true`) |
| `stage.json` | `5b033fcae58e53e35a72f68af09139554c9a62eaa359bd87d317722c05df3cf6` |
| `outcome_table.json` | `cdd4f29fa3920dc66a1f603e42284b1ca934eb433504031db99f72def0d6e4bc` |
| `SHA256SUMS.completion` | `6029600500002d6a75f656988b572d23b030af16df65fdcd49bbe35cc697bc31` |
| Completion cache `audit-cache-completion.jsonl` | `99d28bb62feab7699def5885a123d1bd6f84cbc0f931b7de4b60506ef6c1e358` |
| `completion-cotenancy.log` | `720ac8e27a4737256784a1ce615126a7d7c8e2a4d79d6fce1010e5fc0ec2753c` |

`completion.json` has 36 `new_audit_receipts`; sum of `seconds` = `3354.448854`
(3,354.449 s = 0.9318 audit-CPU-h), min `1.364`, max `317.718`; first
`HPO-REF__RS__tabular_mlp__s6201__r0`, last `HPO-REF__SMAC3__tabular_mlp__s6218__r0`.
`completion.json` does not itself carry `manager_calls`; `stage.json` does (0), as the
note's success criterion requires. The `stage.json` sealed campaign totals remain
5,040/5,040 successes and 11,322.381141 worker-seconds (3.1451 worker-CPU-h).

### Table order

The frozen builder `r1/c3/d3_hpo_ref.py::build_table` sorts rows by
`(arm, node, instance_seed, repetition)`. The sealed table is exactly that sorted
order (252/252) and exactly the plan grid sorted by that key. The raw `plan.json`
`grid` array itself is in a different order: 216 of 252 positions differ from the
table. This is **not** a data or validation defect — the table is the deterministic
artifact the frozen builder emits and it passed the pinned validation — but the
phrase "in plan order" in report 200 and the PLAN row is imprecise; see **m1**.

### Bindings and D1/D2

- Remote note `.../notes/hpo_ref_20261210d.md` sha256 `13e3e8ab159087cb1418a6fa11d2fef69c42a7642a077de3a755aa6c27cbc77e`.
- `plan.json`: file sha256 `f78d6ffb28848cf76e087c55bddb94becf41b014b70dfa40be5e39978612acec`;
  embedded canonical `plan_sha256` `7d831adc567c1ecbe2e2b8d0b24ab3f084c567516174404e757d45df9f76c51e`,
  recomputed from the plan body after removing the self-hash and matches the
  embedded value and the note. Plan `code_commit` `f2e134ce…`, `code_dirty false`.
- `preflight.json` sha256 `f3bc87c1f2276b3d4ece6bb4487e13b63f2e07f79266b3e6eba38fd609474738`;
  its `plan_sha256` equals the canonical plan hash.
- Checkout `HEAD 39914c8f54992549d3c06a017c118c7c2a8e6782`; `git status --porcelain`
  0 lines; `git sparse-checkout list` rc 128 "this worktree is not sparse";
  `core.sparseCheckout` unset.
- `r1/c3/d3/hpo_stage.py` `5711c268a3363fceea2d7d4db9669eebdba48036cb495df6b994fb93d5e22973`;
  `r1/c3/audit.py` `efab80b206ad34329d6160f07d2a51df7beb880686e2794cbee2a3d53209e286`;
  `r1/c3/d3_analysis.py` `e10118d32203b77e35399c72ddd63f442dd3fb137b2f6f72830ffd69576c42bb`;
  D28 summary `3d12ce058c584d862b683bf9e0c79b8c1f7609343c7b62b839c00c4a83c34310`;
  G2 constants `4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93`.
- **D1.** `run_completion2_20261211b.sh` runs
  `check-completion --stage-dir "$STAGE" --preserved-attempt "$PRES" --note "$NOTE"`
  with `PRES` exactly the note's `completion_preserved_attempt_dir`. The check receipt
  (and log) record `note_sha256 13e3e8ab…` and
  `scene.preserved_attempt = {dir: …/completion-attempt-20261210a,
  stop_sha256: 2e1305fd…, manifest_sha256: f5c158bb…}`; `CHECK_RC 0`. The receipt
  itself records the note hash and the preserved-dir object, not the literal CLI
  flags; the script and log record the flags. D1 is evidenced.
- **D2.** The log records `STATUS_LINES 0` and then the empty `git status --porcelain`
  output before the lease; `HEAD 39914c8f…`; the lease was acquired at
  `00:33:07Z`. D2 is evidenced.
- Log/journal: `CHECK_START 00:32:08Z`, `CHECK_RC 0`, `CHECK_END 00:32:40Z`,
  `COMPLETE_START 00:32:40Z`, `RC 0`, `END 01:30:29Z`; completion receipt
  `finished_utc 2026-12-11T01:29:55+00:00`. The owner file
  `cpus-0-23.lock` records pid `1101418`, which is dead; no held lease.
  `tmux ls` reports no server; `condor_q -submitter dwong` reports 0 jobs.

### Report accuracy

All hashes, counts, branch/queue SHAs and the analysis-input hashes in the report
match the artifacts:

- Queue `origin/coord/coordinator` = `60de0069ddde367605ae5f7b499896c111edf721`;
  report parent `origin/coord/compute` `4ad4ee216ee1fd42ff9e8c8fc63705abaa15480d`
  is an ancestor of the 200 tip; report branch tip `7567bd594`.
- `reports/SHA256SUMS-200` at the 200 tip: report `643f82e8…`, capture `156b1428…`;
  both recompute exactly.
- Held-analysis inputs on `origin/main` match the report: D.3a table `85c28272…`,
  D.3b table `81be8b5a…`, D.3b note `3410b8dd…`, rev-7 pre-declaration `25960536…`.
- Prior code review commit `009614773` exists and its review file hashes
  `9191d047fd627a3bb670f20314f6b54048bd4828082930f5f1e436571999124e`.
- The report's `origin/main` base, note hash, paper commit, launcher/audit/analysis
  hashes, D28/G2 hashes, sealed manifest/STOP hashes, attempt-1 pair, completion
  and stage hashes, outcome-table and completion-manifest hashes, audit CPU seconds,
  worker totals, 29,937/29,937 and 32,280/32,280 all match.
- No unsupported numeric/hash/branch claim was found. The only imprecision found is
  the "plan order" wording (**m1**) and the moving `coord/compute` tip (**m2**).

### Analysis not run

- No `d3_analysis`/`analyse` process is running; `pgrep` returns none; no `tmux`
  server; no analysis output exists.
- An empty directory `/work/dwong/hpo_ref_stage_20261210/analysis-20261211a/` was
  created at `2026-12-11T01:37:15Z` (shortly after the 200 report was pushed) and
  contains 0 entries. This is consistent with an output path being prepared, not with
  the analysis having run. It is not a result defect, but the eventual `--out` must be
  a fresh **file** path (the analysis uses `open(..., "x")` exclusive-create); if the
  empty directory is intended as the output location, pass a new file inside it.
  See **m3**.
- The report's next step is the single frozen command from the full checkout of
  `39914c8f5` at `r1/c3/d3_analysis.py` `e10118d3…`:
  `python -m r1.c3.d3_analysis analyse --d3a … --d3b … --d3b-note … --hpo-ref
  /work/dwong/hpo_ref_stage_20261210/stage-20261210g/run/outcome_table.json
  --predeclaration … --out <fresh>`.
  The command, its inputs and its script hash match authority note b §"Analysis (M3)"
  and the report.

## Findings

**Blocking (B): none.**

**Minors / observations**

- **m1 — "plan order" wording.** The table is in the frozen builder's canonical
  order `(arm, node, instance_seed, repetition)` (and equals the plan grid sorted by
  that key). The raw `plan.json` `grid` array order differs at 216/252 positions.
  The table is valid and deterministic; recommend saying "canonical plan-grid order"
  or "builder sort order" rather than "in plan order" in future reports. No data
  change required.
- **m2 — `coord/compute` advanced during review.** `origin/coord/compute` moved from
  `7567bd594` to `373bcb281` (compute 201) while this review was running. Commit
  `373bcb281` appends report-201 hashes to `reports/SHA256SUMS-200`, so that file on
  the newer branch tip now has 4 entries. The reviewed 200 tip `7567bd594` still has
  the correct 2-entry manifest and both entries verify. Consumers should use the
  per-round manifest at the 200 tip; this does not invalidate report 200.
- **m3 — pre-created empty analysis directory.** `analysis-20261211a/` exists empty
  (created `01:37:15Z`); no analysis output or process. Ensure the held analysis writes
  a fresh file with exclusive create and does not treat the pre-existing directory as
  a fresh file. This is operational only.
- **Observation (not a finding):** the attempt-1 preserved `SHA256SUMS.completion` is
  a receipt, not a standalone post-attempt-2 manifest; its entries are relative to
  `run/` and it is not expected to `sha256sum -c` from the preserved directory. Its
  own hash (`f5c158bb…`) and the STOP hash (`2e1305fd…`) match the binding.

## Verdict and disposition

**ACCEPTED WITH MINORS.** The authority note's six success criteria are met; the
sealed scene, 216 old audits, 252 campaigns and 36 new `tabular_mlp` audits are
consistent and hashed; the 252-row table is valid and in the frozen builder's
canonical plan-derived order; all bindings and D1–D2 are evidenced; the report is
accurate on every checked number/hash/branch; the analysis has not run.

**May the single HPO-REF analysis now run? Yes** — one `d3_analysis analyse --hpo-ref`
from the full `39914c8f5` checkout at `e10118d3…`, reading
`stage-20261210g/run/outcome_table.json` and writing a fresh exclusive-create output
file. The completion must not be re-run, and the 200-tip manifest should be used for
the record.

---

*Review branch:* `review-20261211-hpo-completion2-result`, based on `origin/main`
`cddfdf26dfc74c91da8fa438725ad7bc27c1af3c`. *Reviewer:* fresh, independent; no prior
involvement in Paper B HPO-REF work; read-only on the repository and `deepthought`.
