# D.3b stage admission and terminal-audit handoff

For `local/20261209-01` and `compute/20261208-01`. Use the
[signed authorization](../authorizations/d3b_20261208.md), rev 7 §10, and
the [audit runbook](D3B_TERMINAL_AUDIT_20261208.md). The admission receipt
covers one complete production run, `d3b-prod-20261208-a`.

Use the audit checkout named in [PLAN §10](../PLAN.md#10-open-decisions)
under `R1-D3B-TERMINAL-AUDIT-B` for `stage`, `run` and `finish`.
Fetch published main and use a clean detached checkout at
`eb85fff43947efcdb124ac4a19e2b30a8b761ec7` on each audit host. The
[independent B review](../reviews/D3B_TERMINAL_AUDIT_B_REVIEW_20261209.md)
has SHA-256 `f80c066df2f6721389b12ed1a4f705ec46f9ac66fb420decfb40ab02dac47bad`.
Use that exact commit as `AUDIT_CODE` in the audit runbook commands. The
B review carries forward operator conditions m2–m6 from the
[original review](../reviews/D3B_TERMINAL_AUDIT_REVIEW_20261208.md).

## Assemble and review after chunk 14 seals

1. Reconcile the existing Ada session and journal `d3b-prod-20261208-a-a05`.
   Confirm all 14 original chunk seals and the accepted exits. Tags 01–07
   are from attempt 03, tag 08 is from attempt 04, and tags 09–14 are
   from attempt 05. Use the reviewed a05 `expected_seals.json`
   (`a065e22f494d9498c4dfde7724a1528d551785193700066d16f1fb6593fa5b3c`)
   for the first eight. For the last six reconcile the final `chunk_roots.json`,
   each `status/<tag>-status.json`, and the classifier capture. Verify
   `sha256sum --check --strict SHA256SUMS` at each root without rewriting
   the seal. Preserve the chunk exits, the `run_done` line and `DONE`
   marker, and the terminal driver evidence. Have the reviewer verify
   the exit and its evidence before setting `driver_exit`.
2. Construct a completion receipt from Compute's accounting projections
   and the stage journal. The top-level fields are:

   | Field | Source or required value |
   | --- | --- |
   | `schema` | `r1_d3b_production_completion/v1` |
   | `run_id` | `d3b-prod-20261208-a` |
   | `paper_commit` | `ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3` |
   | `journal_id` | `d3b-prod-20261208-a-a05` |
   | `driver_exit` | Verified integer `0` |
   | `other_section_10_checks` | `PASS` after reconciling all other signed campaign conditions, including A5 fallback, caps and shared-card disposition |
   | `chunk_roots_sha256` | Hash of the final attempt-05 `chunk_roots.json` |
   | `chunks` | Exactly tags `01`–`14`, each with the fields below |

   Each chunk must carry the original `seal_sha256`, integer
   `chunk_exit`, and `evidence_sha256` of its preserved classification
   capture. Supply integer counts `successes`, `invalid_config`
   (tagged as such), `other_worker_failures` (charged failures excluding
   `runtime_error` and `invalid_config`), and
   `proposal_precondition_failed` (pre-execution only). List every
   `runtime_errors` incident with `trial_id`, `exception_class` and
   `diagnosis`. A mis-tagged YAML truncated mapping must be recorded as
   `yaml.parser.ParserError` / `truncated_mapping_value`. The other
   signed admission is `TypeError` /
   `max_depth_null_benchmark.py:164`. Preserve the source diagnostic for
   each match. Reconcile all observed incidents against their captures,
   including those reported on tags 03, 06, 07, 08, 10 and 12.
   Include failed charged verifies and the incurred worker runs of
   invalid proposals in the denominator. The pre-execution failures
   appear only as a separate count. The builder checks charged-run
   parity against the sealed chunk summaries and refuses a pooled rate
   above 18.53% or any runtime-error class outside its signed diagnosis.
3. In the reviewed receipt-builder checkout, on Ada, with the
   completion receipt hash agreed with the independent reviewer, run:

   ```bash
   PRODUCTION_ROOT=/data1/zli538/paperb_d3b_prod_20261208
   EXPECTED_SEALS=/data1/zli538/paperb_d3b_attempt05_prep_20261209/scripts/expected_seals.json
   "$STAGE_PYTHON" -B -m r1.c3.d3.d3b_admission_receipt \
     --production-root "$PRODUCTION_ROOT" --expected-seals "$EXPECTED_SEALS" \
     --completion "$COMPLETION" --completion-sha256 "$COMPLETION_SHA" \
     --out "$ADMISSION" > "$DISCLOSURE"
   ```

   Use a new directory outside the production tree for `ADMISSION` and
   `DISCLOSURE`. Archive the builder tip, inputs and digests, exact
   command, exit, admission digest and per-incident disclosure. The
   admission JSON has the exact signed audit schema. Its completion
   digest binds the classifier and exit evidence by reference.
4. The independent reviewer verifies the completion attestation,
   classification and all hashes against original records, including
   the other §10 checks, and records the accepted admission digest
   before any stage command. A missing record keeps staging pending.
   A §10 violation goes to the coordinator as a STOP with no outcome
   table. The admission builder reads the original seals and chunk
   summaries only. Record each original `SHA256SUMS` digest, including
   the bytes of its `./` prefixes. Binding B reads those original seals
   directly.

## Review conditions m2–m6

- **m2 · Once-only output.** Have the coordinator record one durable,
  unused `FINAL_OUT` on deepthought in the card and the Compute journal.
  Reconcile the run ID, that path, and the stage/audit/analysis journal
  immediately before `finish`. Once `analysis_started.json` exists,
  preserve the attempt and seek disposition on any failure. A new
  output path is not a retry mechanism.
- **m3 · D.3a reproduction.** Use the exact deepthought interpreter,
  environment and audit checkout specified for `finish`. In a new
  scratch directory run the following. Archive the command, both pin
  checks, interpreter and dependency versions, and the equality result.
  Proceed to `finish` only after exact equality.

  ```bash
  set -e
  D3A_TABLE=docs/r1/reports/d3a_g7_20261201/r1_d3_outcome_v2.json
  D3A_PRIOR=docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
  PREDECL=docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md
  D3A_REPRO="$REPRO_SCRATCH/d3a-only.json"
  printf '%s  %s\n' \
    85c282728706fcab9450b517b56dc0faff077001d3a3507080253cef7fe656b0 "$D3A_TABLE" \
    e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3 "$D3A_PRIOR" \
    | sha256sum --check --strict
  "$AUDIT_PYTHON" -B -m r1.c3.d3_analysis analyse --d3a "$D3A_TABLE" \
    --d3b-not-run not_started --predeclaration "$PREDECL" --out "$D3A_REPRO"
  "$AUDIT_PYTHON" -B - "$D3A_PRIOR" "$D3A_REPRO" <<'PYTHON'
  import json
  from pathlib import Path
  import sys

  prior, actual = (json.loads(Path(arg).read_bytes())["families"]["D.3a"] for arg in sys.argv[1:])
  if actual != prior:
      raise SystemExit("D.3a family differs from its published analysis")
  print("D.3a family matches its published analysis exactly")
  PYTHON
  ```

- **m4 · Start-seed replication.** After the terminal audit and review of
  both source seals, complete the table below for all 126 paired starts.
  Take the D.3a start hashes from the pinned A2 rows and confirm the A3
  and A5 start hashes agree. Join each audit's sealed `cache.jsonl` on
  `(node, config_sha256, seed)` for the ten declared audit seeds
  `6700 + 10 * (instance_seed - 6201) + k`, `k = 1..10`.
  Check the raw `metric` fields for exact numeric equality and include
  both run hashes as provenance. Record an unavailable measurement when
  the signed unchanged-incumbent rule skipped it. Count equal, unequal
  and unavailable seed pairs separately. Disclose each unequal value to
  the author before the final handoff.
- **m5 · Completion attestation.** Capture the independent review digest
  and the accepted completion and admission digests in the audit gate
  handoff. Preserve all original chunk seals.
- **m6 · Ada staging preflight.** In the clean detached B checkout, use
  `STAGE_PYTHON` with NumPy, SciPy and Pydantic installed in its
  environment. Unset `PYTHONPATH` and set `AR_HARNESS_ROOT` to the clean
  harness checkout at `9bb416805175149eb87b71f28d77530572aa4bce`.
  Verify imports and the authority gate in the exact staging environment
  before running `stage`. Archive the interpreter, module origins and
  binding returned by the preflight.

  ```bash
  unset PYTHONPATH
  export AR_HARNESS_ROOT PYTHONDONTWRITEBYTECODE=1
  "$STAGE_PYTHON" -B - <<'PYTHON'
  import sys

  import numpy
  import pydantic
  import scipy
  from r1.c3.d3 import d3b_audit

  _, _, _, binding = d3b_audit._authority(d3b_audit.REPO)
  print(sys.executable)
  for module in (numpy, scipy, pydantic):
      print(module.__name__, module.__version__, module.__file__)
  print(binding)
  PYTHON
  ```

| Node | Instance seed | Start config SHA-256 | Audit seed | D.3a metric and run SHA-256 | D.3b metric and run SHA-256 | Equal / unequal / unavailable |
| --- | --- | --- | --- | --- | --- | --- |

## Empty results table

Fill after the accepted one-time analysis. Use `results.json.arm_rows`
and `results.json.paired_gain_intervals`. Each arm has 126 campaigns
(7 nodes × 18 instances). Arm point estimates use
`mean_audited_final_gain_sigma`. Intervals apply to paired differences
across the same 126 instances. Copy `estimate`, `ci95_t`,
`ci95_bootstrap`, `p_holm`, `reject_holm` and `holm_direction` from
the frozen contrast records. Arm counts and service times are totals.
The production Kev GPU time uses the observed measurement only, with
its scope and method, or `unmeasured`. Use `n/a` for inapplicable
cells.

| Arm or paired contrast | Mean gain or paired difference (σ-node) | Paired 95% t / bootstrap intervals | Holm result | Charged worker runs | LLM calls | Prompt tokens | Completion tokens | Rule skips | Value skips | Keeps | Distinct executed configs | Kev GPU seconds | Kev service elapsed seconds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0 | | n/a | n/a | | | | | | | | | n/a | n/a |
| A2 | | n/a | n/a | | | | | | | | | n/a | n/a |
| A3 | | n/a | n/a | | | | | | | | | n/a | n/a |
| A5 | | n/a | n/a | | | | | | | | | | |
| A3 − A2 | | | | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| A5 − A2 | | | | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| A3 − A0 | | | | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| A5 − A0 | | | | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| A5 − A3 | | | | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |

Map the arm accounting columns in order to `worker_runs`, `llm_calls`,
`llm_tokens_prompt`, `llm_tokens_completion`, `rule_skips`,
`value_skips`, `keeps`, `distinct_configs_executed`,
`kev_sidecar_gpu_seconds` and `kev_sidecar_service_seconds`.
Report infrastructure losses and retries from the Compute journal.
