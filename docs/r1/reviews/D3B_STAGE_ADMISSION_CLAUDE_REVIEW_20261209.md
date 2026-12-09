# D.3b stage-admission receipt builder and operator handoff: independent review (Claude, tier E)

Code-Commit: 2fd7bb2bcd2b024b77d5abf94db0468ee94b53e9
Verdict: ACCEPTED

The acceptance holds only with conditions C1–C6 below.

**Reviewed.** Branch `local-20261209-01-d3b-admission-audit-b` @ `2fd7bb2bcd2b024b77d5abf94db0468ee94b53e9`. It is two
commits on published main `b6a7e461`, which carries R1-D3B-TERMINAL-AUDIT-B (audit commit `eb85fff4`). The card is
`tasks/local/20261209-01-d3b-stage-admission.md` on `coord/coordinator`. The handoff is
`reports/20261209-01-d3b-stage-admission.md` on `coord/local`. The diff adds three files:

| File | SHA-256 |
| --- | --- |
| `r1/c3/d3/d3b_admission_receipt.py` | `3dbc23094b1f9180a0c5b3fcfbf80479a8396bb51cc189a130e41eb050352b91` |
| `r1/tests/test_d3b_admission_receipt.py` | `6660c44d0c1e3183c5a78fa887ccdef03c28346ab87914c548433c901c7eb63d` |
| `docs/r1/runbooks/D3B_STAGE_ADMISSION_20261209.md` | `3b8c40edc7ac3f48fe60d211696624ddf7e62e9bd1145fee6c6341ffcd6ce862` |

**Method.** I worked in a scratch clone on committed bytes only. No production data exists here, and I opened no
sealed payloads. I compared the builder against the audit code at `eb85fff4`, which is bound on main. I also compared
it against the production chunk writer at `ee80538c` (`campaign_chunk.run_chunk`) and against the a05 wrapper
`c486f284` on `compute-20261209-d3b-attempt05-launch`.

## Checks

### 1. Schema, roots and seals

**Schema.** The output keys are exactly the ones that `d3b_audit._read_admission` and `_admission` read at `eb85fff4`:

```
schema r1_d3b_audit_admission/v1, run_id, paper_commit ee80538c…, note_sha256 3410b8dd…,
manifest_sha256 e3a6db2b…, section_10_verdict PASS, driver_exit 0 (int), completion_receipt_sha256,
chunks{<ARM>__<node>__r0: seal_sha256, charged_runs, worker_failures}
```

The note and manifest constants equal the digests that `_authority` derives from published main. The 14 chunk names
match the signed roster order. Tag 01 is A3/digits_mlp, tag 02 is A5/digits_mlp, and so on (checked against
`chunk_roster.20261208.json`). The test feeds a built receipt through the real `_read_admission`.

**Roots.**
- The attempt mapping is fixed: tags 01–07 come from a03, tag 08 from a04, and tags 09–14 from a05.
- Each chunk path is `<production>/<attempt>/chunks/<tag>-<arm>-<node>`. This is the wrapper's `OUT` and `CAND`, and
  `record_chunk_root` writes it as `run_root` in the a05 `chunk_roots.json`.
- `chunk_roots.json` is pinned by the completion receipt.
- Tags 01–08 must equal the allowlist `a065e22f…`. Its pinned content is `schema r1_d3b_expected_seals/v2`, with seals
  for tags 01–08 only.
- The builder reads `DONE` (`DONE\n`) and `RUN_ID` exactly as the a05 wrapper writes them.

**Seals.**
- Each row's `seal_sha256` is the SHA-256 of the raw original `SHA256SUMS` bytes, `./` prefixes included, through
  `read_pinned(path, "SHA256SUMS", seal_sha)`. These are the same bytes that `_chunk` hashes at `eb85fff4`.
- `seal_entries` strips exactly one leading `./`. It refuses `././`, `..`, absolute paths and post-strip duplicates, the
  same rule as audit B.
- `charged_runs` is the sealed chunk-level `summary.json` total. That file is the `r1_d3_chunk_summary/v1` written by
  `run_chunk`. Its `campaigns_detail` rows are the campaign records, which hold identity, counts, `ended_on` and
  snapshot hashes, and no metric. Each total is checked against the 18 per-campaign `worker_runs`.
- `worker_runs` is `w_final` (`recorder.count`). That equals the terminal snapshot `w` that the audit's `_admission`
  sums, so the two must agree, and staging refuses if they do not.

### 2. §10 verdict

**Partition and pooled check.**
- Each chunk's counts must partition its charged runs exactly: `successes + invalid_config + other_worker_failures +
  len(runtime_errors) == charged`.
- `worker_failures = charged − successes` counts every charged failure. That includes failed verifies, invalid
  configurations, the other failures and admitted runtime errors.
- `proposal_precondition_failed` is a separate count and is outside the charged denominator.
- The pooled check is the integer test `10000·failed ≤ 1853·charged`, the same test the audit applies. The test pins
  933/5040 as passing and 934/5040 as refused.

**Runtime errors.**
- Any runtime error other than the two signed rev 7 §10 classes refuses the build. Those classes are
  `yaml.parser.ParserError` / `truncated_mapping_value` and `TypeError` / `max_depth_null_benchmark.py:164`.
- Each incident's trial ID must name one of the chunk's 18 instances and a trial between 1 and 80, with no repeats.
- Each admitted incident is disclosed one by one with `counted_as: invalid_config`.

The builder does not derive the classification itself. It comes from the hash-bound completion projection (C1).

### 3. No outcome, metric or label values

The builder reads the original seals, `chunk.json`, the chunk `summary.json`, `chunk_roots.json`, `DONE`, `RUN_ID`, the
allowlist and the completion projection. It emits only counts, digests, trial IDs, exception classes and diagnoses.
No audit, metric or label value is read or written.

The handoff's m4 step does read audit metrics, for the start configurations only. C3 fixes when that happens.

### 4. Handoff

- **m2.** Concrete. One durable `FINAL_OUT` is recorded in the card and the journal and reconciled right before
  `finish`. A new path is not a retry.
- **m3.** Concrete and runnable. It pin-checks the D.3a table and analysis, then runs the D.3a-only frozen analysis
  (`--d3b-not-run not_started`) in the exact `finish` interpreter. It requires the published `families["D.3a"]` to be
  exactly equal before `finish`. It reads published D.3a inputs only.
- **m4.** The table and join are concrete. They join on `(node, config_sha256, seed)`, compare the raw metric exactly,
  record both run hashes, and treat a start skipped by the unchanged-incumbent rule as unavailable. It must run
  **after** `finish` (C3).
- **m5.** Concrete. It captures the review, completion and admission digests and preserves the original seals.
- **m6.** Concrete. It runs in the detached `eb85fff4` checkout with `PYTHONPATH` unset and `AR_HARNESS_ROOT` set to
  `9bb41680…`. It imports numpy, scipy, pydantic and `d3b_audit`, runs `_authority` and archives the binding before
  `stage`.
- **Stage, run, finish.** The handoff names `eb85fff4` as `AUDIT_CODE` for all three, as published main requires.

### 5. Tests

- `test_d3b_admission_receipt.py` plus `test_d3b_audit.py`: 31 passed.
- I ran the full `r1/tests` suite at this tip and on main `b6a7e461` with Python 3.11 and harness `9bb41680`. Two
  torch-only modules fail to collect on this host, so I ignored them in both runs. The result is in "Full suite" below.
- The production paths I read cover the chunk-summary keys, the `run_root` format, and the `DONE` and `RUN_ID` bytes
  the builder depends on. All three match the builder. A mismatch would refuse the build and could not admit a wrong
  receipt.

## Conditions (to meet before the admission digest is accepted or staging starts)

- **C1. Classification is attested by the reviewer, not checked by the builder.** The builder enforces the partition
  and the admitted classes, but it trusts the counts it is given. For each of the 14 chunks, the independent admission
  reviewer must check `successes`, `invalid_config`, `other_worker_failures`, `proposal_precondition_failed` and the
  full `runtime_errors` list against the sealed run records. The check goes by exception class and location, not the
  worker's tag. It must confirm that no runtime error sits inside `other_worker_failures`. It must also hash each
  classification capture against its `evidence_sha256`. This covers every incident: those reported on tags 03, 06, 07,
  08, 10 and 12, and any on tags 13–14. Keep the memory rule: rc 0 alone is not a PASS, so check worker success counts.
- **C2. `other_section_10_checks: PASS` is an attestation.** The reviewer verifies each item from the records:
  - thinking ≤ 1 %, parse failures ≤ 20 % and A5 fallback ≤ 1 % (staging re-checks the fallback and per-call tokens);
  - caps and the 600 s worker budget;
  - pins and the GPU class;
  - the shared-card disposition under R1-D3B-SHARED-ADMISSION;
  - any SidecarLost or infrastructure retries.

  The reviewer also verifies `driver_exit` from the `run_done` line, the `DONE` marker and the chunk exits.
- **C3. m4 runs only after `finish` has sealed.** It reads audit metric values for the start configurations, so it must
  run after the single G7/analysis step (or after the disposition of a `finish` STOP). This keeps the rule that no
  audit outcome is read before G7. The m4 output is a disclosure, not a gate.
- **C4. `CAMPAIGNS` projection.** For each of the 14 `run_root`s in `chunk_roots.json`, make a byte-preserving copy
  (`cp -a` or `rsync -a`, not symlinks, which `stage` refuses) named `<ARM>__<node>__r0`. Then run
  `sha256sum --check --strict SHA256SUMS` inside each copy. Confirm that each copy's `SHA256SUMS` digest equals the
  admission row before `stage`. Keep the admission file outside `CAMPAIGNS`.
- **C5. Builder provenance.** Run the builder from this commit, or from a main commit whose builder file has SHA-256
  `3dbc2309…`. Record that commit and the file digest with the archived command.
- **C6. Order.** The steps run in this order:
  1. All 14 seals land.
  2. Build the completion projection.
  3. Run the builder.
  4. The independent admission review covers C1, C2 and C5, and the coordinator posts the admission digest.
  5. Build the C4 projection.
  6. m6 preflight.
  7. `stage`.
  8. Transfer, then `run` on deepthought.
  9. Review the audit seal.
  10. m2 (record `FINAL_OUT`).
  11. m3.
  12. `finish`.
  13. m4.
  14. Final handoff (m5).

## Findings

**BLOCKING.** None.

**MAJOR.** None.

**MINOR.** C1–C4 above. C1 and C2 are attestations by design and must be explicit in the admission review. C3 and C4
are missing from the runbook text, or ambiguous there.

**NIT.**
- **n1.** The chunk path is fixed at `chunks/<tag>-<arm>-<node>`. A whole-chunk infrastructure retry inside a05 (fresh
  path) would need a reviewed builder change. The builder refuses in that case.
- **n2.** `tag not in allowlist or …` would also accept an allowlist missing tags 01–08. The pinned `a065e22f…` content
  covers 01–08, so this is safe as pinned.
- **n3.** If the production root resolves through a symlink, `run_root` equality fails. The builder refuses in that
  case.

## Full suite

Two collection errors are ignored in both runs (`test_trackp_p4_runner.py`, `test_trackp_sft_select_stop.py`; torch
absent). I compared the failure IDs between this tip and main `b6a7e461`:

| Revision | Failed | Passed | Skipped | Errors |
| --- | ---: | ---: | ---: | ---: |
| Tip `2fd7bb2b` | 137 | 5,098 | 176 | 25 |
| Main `b6a7e461` | 138 | 5,083 | 176 | 25 |

The failure and error IDs are identical except for one: main also failed
`r1/tests/test_t1_tasl_g1b.py::test_node_job_end_to_end`. That test passed three times in isolation on each revision.
It is a flake from running the two suites concurrently, and this change does not touch it. The difference of 15 passes
is the 14 new builder tests plus that flake.

FINAL VERDICT: ACCEPTED WITH CONDITIONS C1–C6 @ 2fd7bb2bcd2b024b77d5abf94db0468ee94b53e9
