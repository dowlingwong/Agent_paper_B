# D.3b finish (G7, single frozen analysis, m2–m5): independent review (Claude, tier E)

Code-Commit: ce68f44628e5d10321200dcc723f490e614d8353
Verdict: ACCEPTED

The acceptance is subject to conditions F1–F3 below.

**Reviewed.** Branch `compute-20261210-d3b-finish` @ `ce68f44628e5d10321200dcc723f490e614d8353`, one commit on the
accepted audit-seal deliverable `e8442778`. The commit adds `docs/r1/reports/d3b_finish_20261210/`:
- `RECORD.md` and `summary.json`;
- `m4_start_config_seed_compare.py` and `k2_supplement.py`;
- 17 captures, whose own `SHA256SUMS` verifies, as does the record-level `SHA256SUMS`.

The Compute report is `reports/20261210-159-d3b-finish-pass.md` on `coord/compute`. I checked against:
- audit code `eb85fff4` (R1-D3B-TERMINAL-AUDIT-B);
- the accepted audit seal `d99f0cee…` (my review `fd17fd5f`);
- the signed D.3b note (`3410b8dd…`) and frozen rev 7.

**Method.** I worked in a scratch clone and read committed bytes only. I read no result value. The captures hold
hashes, counts, contrast names, the binding records and the m4 aggregate. The m4 aggregate has no metric value: its
mismatch and missing lists are empty.

**FINAL_OUT seal accepted: `14d24ef5d08fcdc35bfcf4a0c199c1367b9c032b39f7e095cf79df9aa5124fe1`.** It is
`/work/dwong/d3b_audit_20261210/final-out-d3b-prod-20261208-a/SHA256SUMS` and has 6 entries.

## Checks

### 1. One `finish`, on the accepted audit, from `eb85fff4`, into the m2 FINAL_OUT

- **m2 record.** `m2_final_out.json` (`7469ab83…`) was written at 22:38:31Z, before dispatch. It names the FINAL_OUT,
  admission `73287077…`, audit seal `d99f0cee…` and the m3 receipt. It records `prior_analysis_started: []`,
  `prior_final_out_dirs: []`, `prior_finish_attempts: []` and `unused_at_selection: true`.
- **Single invocation.** `finish.log` shows one invocation: S3 passed at 22:38:55Z, then the launcher's single JSON
  line, then `FINISH_EXIT=0`. The command has `--audit` set to the attempt-b output and `--audit-sha256 d99f0cee…`.
- **Binding to the code commit.** `analysis_started.json` (`b42015fe…`) has exactly the keys `_finish` writes. They
  are the `_authority` binding (`audit_commit eb85fff4…`, `review_sha256 f80c066d…`, `note_sha256 3410b8dd…`,
  `manifest_sha256 e3a6db2b…`) plus `audit_sha256 d99f0cee…`, `d3a_sha256 85c28272…` and `d3b_sha256 81be8b5a…`.
  `audit_commit` comes from `git rev-parse HEAD`, which `evidence_paper_provenance` checked against the reviewed
  commit and a clean `r1/`. `finish` therefore ran from the detached `eb85fff4` checkout. S3, which tests that HEAD,
  passed seconds before.
- **Single-run guard.** `_finish` creates `--out` exclusively. The frozen analysis opens `analysis.json` exclusively.
  The listing of FINAL_OUT holds only the six files `_finish` writes plus `SHA256SUMS`. There is no `STOP.json`.
- **Log noise.** The log line `sha256sum: …/PREFLIGHT.json: No such file` comes from Compute's wrapper hashing a file
  that `finish` never writes (n1).

### 2. Output structure

- **COMPLETE.json.** `COMPLETE.json` (`c9c35c41…`) = `{"campaigns": 252, "run_id": "d3b-prod-20261208-a",
  "status": "complete"}`. This is `_finish`'s exact form.
- **results.json keys.** `results_shape.txt` shows that `results.json` has exactly the keys `aggregation`, `arm_rows`
  and `paired_gain_intervals`.
- **Arm rows.** There are 4 arm rows, `A0`, `A2`, `A3`, `A5`, matching the note's arm rows.
- **Paired contrasts.** There are 5 paired contrasts: `A3 - A2`, `A5 - A2`, `A3 - A0`, `A5 - A0`, `A5 - A3`. That is
  `CONTRASTS_D3B` in order, the five two-sided Holm contrasts of the note and rev 7 §7.3 with `a6_entered: false`.
- **Aggregation text.** The aggregation text is the code's sentence verbatim.
- **Signed note.** `signed_d3b_note.md` hashes to `3410b8dd…`, the published signed note.

### 3. m3 exact equality

`s3_m3_preflight.log` shows the D.3a-only report from the same checkout and interpreter, with `M3_D3A_FAMILY_EQUAL
True`, 8 contrasts and `D.3b not_run/not_started`. Its output is `69647774…`, which m2 binds as `m3_receipt_sha256`.

The m3 comparison driver itself is not captured (n2). The binding evidence is stronger anyway. `_finish` requires
`report["families"]["D.3a"] == prior["families"]["D.3a"]`, with the published analysis `e4218377…` read through its
signed pin, before it writes `results.json` and `COMPLETE.json`. Exit 0 with `COMPLETE.json` present shows that the
in-`finish` equality held.

### 4. m4 and `run_sha256`

**What the script compares.** `m4_start_config_seed_compare.py` (`40b55f23…`, the same digest as the run on
deepthought) does the following:
- It reads only each staged campaign's `snapshots/final.json` `start_config` and refuses if A3 and A5 disagree.
- It reads the two `cache.jsonl` files.
- For the 126 starts and the declared seeds `6700 + 10·(s − 6201) + k`, it compares the cache `metric` by exact `==`.

So it is a metric-equality check on start configurations only. Result: 1,260/1,260 identical, 0 missing, maximum
absolute difference `0.0`, no cache conflicts.

**Why `run_sha256` differs.** `g6.harness_runner` sets `run_sha256 = _sha256_json(row)`. The row comes from
`r1.c3.audit.run_config`: `seed`, `success`, `failure`, `metric`, `changed_files`, **`wall_seconds`** (measured time)
and **`worker_runtime`** (the worker probe). `wall_seconds` alone makes the digest differ on every re-run. A
whole-row digest that differs while the metric is identical is therefore expected. It does not show an environment
difference that matters.

**The environment itself.** The audit-seal review found the interpreter, versions and package list in the worker
check byte-equal to D.3a's PREFLIGHT. Only the descriptive PATH string differed.

**Author disclosure.** My m4 condition (052aa576 m4, admission C3) requires disclosure of any non-identical metric
value. None exists, so "no author disclosure" is right. Equal start metrics also confirm that the per-run audit cache
(052aa576 m4) did not affect the paired starts.

The handoff template asked for a per-row table with both run hashes. The capture holds only the aggregate (n3). That
is acceptable with zero mismatches.

### 5. Seals and A1 K2

- **Seal digest.** `captures/finish-SHA256SUMS.txt` recomputes to `14d24ef5…`. Its 6 entries match
  `final-out-files.sha256`, `finish-output-sha256.txt` and the host check (6/6 OK).
- **Capture and record seals.** The capture and record seals verify.
- **K2 supplement.** `k2_supplement.py` (`d6ac6013…`) reads failure categories and failure messages only. Its committed
  reproduction (`dfe37687…`) totals 511 + 156 + 6 = 673. That equals the admission's `worker_failures` bound in
  PREFLIGHT.

## Conditions

- **F1. Read-only deepthought checks, then write-protect.** Run this once before any relay or copy:

  ```bash
  R=/work/dwong/d3b_audit_20261210; F=$R/final-out-d3b-prod-20261208-a
  test "$(sha256sum "$F/SHA256SUMS" | cut -d' ' -f1)" = 14d24ef5d08fcdc35bfcf4a0c199c1367b9c032b39f7e095cf79df9aa5124fe1
  (cd "$F" && sha256sum --check --strict --quiet SHA256SUMS) && test ! -e "$F/STOP.json"
  diff <(cd "$F" && find . -type f ! -path ./SHA256SUMS | sed 's|^\./||' | sort) <(sed 's/^[0-9a-f]\{64\}  //' "$F/SHA256SUMS" | sort)
  test "$(find "$F" -type l | wc -l)" = 0
  test "$(find /work/dwong -name analysis_started.json -path '*d3b*' 2>/dev/null | wc -l)" = 1
  test "$(find "$R" -maxdepth 1 -name 'final-out-*' | wc -l)" = 1
  ! pgrep -u "$USER" -f 'r1.c3.d3.d3b_audit'
  chmod -R a-w "$F" "$R/out-d3b-terminal-audit-20261210-b" "$R/staged-d3b-audit-20261210-a" "$R/out-d3b-terminal-audit-20261210-a"
  ```

- **F2. m4 provenance.** Commit the m4 launcher `m4-20261210c/run.sh` (`f3d3e4d4…`). Record the D.3a audit output
  path and the sha256 of its `cache.jsonl`, which must equal the published D.3a value `4b68950c…`
  (`d3a_terminal_audit_20261201/RECORD.md`). Record the D.3b `cache.jsonl` (`74adc476…`, sealed in `d99f0cee`). This
  is provenance only and does not change the verdict.
- **F3. Publication.** When the coordinator relays results, copy the six FINAL_OUT files and `SHA256SUMS` into
  `docs/r1/reports/` as the D.3a precedent did. Verify them against `14d24ef5…` in the repository, and fill the
  author's table from them only. Fill it from `results.json` alone, with no re-computation.

## Mapping to the author's table (field names only)

The arm rows are `results.json.arm_rows[]`, keyed by `arm` ∈ {`A0`, `A2`, `A3`, `A5`}, each with `campaigns` = 126.
A0 and A2 come from the sealed D.3a table; A3 and A5 come from the new D.3b table.

| Author's column | Field |
| --- | --- |
| Final gain | `mean_audited_final_gain_sigma` (σ_node). Arm rows carry no interval (rev 7 §7.3) |
| Interval | `paired_gain_intervals[]`: `contrast`, `estimate`, `ci95_t`, `ci95_bootstrap`, `p_two_sided`, `p_holm`, `reject_holm`, `holm_direction` (plus `se`, `n_instances`, `per_node`) |
| Training runs | `worker_runs` (charged worker runs, including verifies) |
| LLM calls | `llm_calls` |
| Prompt tokens | `llm_tokens_prompt` |
| Completion tokens | `llm_tokens_completion` |
| Skipped runs | `rule_skips` and `value_skips` (two separate columns, as the note specifies) |
| Keeps | `keeps` |
| Distinct configurations | `distinct_configs_executed` |
| Kev sidecar GPU time | `kev_sidecar_gpu_seconds` (`unmeasured` for A5, `n/a` for the others) |
| Kev sidecar service time | `kev_sidecar_service_seconds` (sidecar `compute_s`, A5 only; `n/a` for the others) |

Infrastructure retries are reported separately. The sources are `r1_d3_outcome_v2.json` rows `infra_attempts`,
`analysis.json` `usage.<stage>.<arm>.infra_attempts_above_one`, and the Compute journal.

## Findings

**BLOCKING.** None.

**MAJOR.** None.

**MINOR.** F2 (m4 provenance capture).

**NIT.**
- **n1.** The finish wrapper hashed a nonexistent `PREFLIGHT.json` in FINAL_OUT. This is log noise only.
- **n2.** The m3 comparison driver is not captured. The in-`finish` equality check is the binding evidence.
- **n3.** m4 committed the aggregate, not the per-row hash table. A missing pair would have been labelled
  `DISCLOSURE` rather than `unavailable`. Neither matters with 0 mismatches and 0 missing.

FINAL VERDICT: ACCEPTED (FINAL_OUT seal 14d24ef5d08fcdc35bfcf4a0c199c1367b9c032b39f7e095cf79df9aa5124fe1; conditions F1–F3) @ ce68f44628e5d10321200dcc723f490e614d8353
