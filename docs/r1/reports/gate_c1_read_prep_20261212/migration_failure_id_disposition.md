# Migration-log failure-ID disposition

The preserved migration run compared a valid base checkout with the broken
`.scratch/gate-read-fixes-20261212` worktree. Its tip log reported 27 additional FAILED IDs. Each detailed
failure block below contains a Git failure against that broken worktree (`rev-parse`, `fetch`, `show` or
`status` exit 128, or a fixture clone reporting `fatal: not a git repository`). They are therefore
migration artefacts, not regressions. The fresh matched suites in valid checkouts are the acceptance evidence.

| Migration-only FAILED ID | Disposition |
|---|---|
| `r1/tests/test_c3_arms_constants.py::test_cli_refusals` | Git-pointer artefact: fixture/clone path reaches `git rev-parse HEAD` in the broken worktree. |
| `r1/tests/test_c3_arms_constants.py::test_cli_writes_a_file_whose_vectors_equal_fit_a2_bitwise` | Git-pointer artefact: fixture setup reaches `git rev-parse HEAD` in the broken worktree. |
| `r1/tests/test_c3_arms_freeze.py::test_cli_refuses_a_pass_without_the_file_checks` | Git-pointer artefact: `git rev-parse --verify HEAD` exits 128. |
| `r1/tests/test_c3_arms_freeze.py::test_identity_accepts_the_v2_v3_pattern_and_refuses_anything_else` | Git-pointer artefact: fixture setup reaches `git rev-parse --verify HEAD` and exits 128. |
| `r1/tests/test_c3_arms_freeze.py::test_postfreeze_amendments_cite_the_plan_row` | Git-pointer artefact: `git rev-parse --verify HEAD` exits 128. |
| `r1/tests/test_c3_arms_freeze.py::test_postfreeze_d3_constants_file` | Git-pointer artefact: `git rev-parse --verify HEAD` exits 128. |
| `r1/tests/test_c3_arms_freeze.py::test_postfreeze_fields_writer_and_the_constants_file_check` | Git-pointer artefact: `git rev-parse --verify HEAD` exits 128. |
| `r1/tests/test_c3_arms_freeze.py::test_postfreeze_rule_arms_structure` | Git-pointer artefact: `git rev-parse --verify HEAD` exits 128. |
| `r1/tests/test_c3_arms_freeze.py::test_postfreeze_t0_only_record_and_arms_unchanged` | Git-pointer artefact: `git rev-parse --verify HEAD` exits 128. |
| `r1/tests/test_c3_arms_freeze.py::test_record_checker_accepts_a_complete_record_and_round_trips` | Git-pointer artefact: `git rev-parse --verify HEAD` exits 128. |
| `r1/tests/test_c3_arms_freeze.py::test_record_checker_binds_a3_inputs_to_the_record_tables` | Git-pointer artefact: `git rev-parse --verify HEAD` exits 128. |
| `r1/tests/test_c3_arms_freeze.py::test_record_checker_binds_a3_settings_and_the_sealed_pin` | Git-pointer artefact: `git rev-parse --verify HEAD` exits 128. |
| `r1/tests/test_c3_arms_freeze.py::test_record_checker_needs_d7_signed_when_t1_is_in_the_read` | Git-pointer artefact: `git rev-parse --verify HEAD` exits 128. |
| `r1/tests/test_c3_arms_freeze.py::test_record_checker_refuses_self_identity_and_unpinned_arms_tables` | Git-pointer artefact: `git rev-parse --verify HEAD` exits 128. |
| `r1/tests/test_c3_arms_freeze.py::test_record_checker_refuses_wrong_bindings` | Git-pointer artefact: `git rev-parse --verify HEAD` exits 128. |
| `r1/tests/test_c3_arms_freeze.py::test_record_checker_rehashes_artefacts_and_checks_commits` | Git-pointer artefact: `git rev-parse --verify HEAD` exits 128. |
| `r1/tests/test_c3_arms_freeze.py::test_record_checker_rehashes_receipts_under_release_roots` | Git-pointer artefact: `git rev-parse --verify HEAD` exits 128. |
| `r1/tests/test_c3_arms_freeze.py::test_record_checker_t1_instances_and_g1b_against_the_repo` | Git-pointer artefact: `git rev-parse --verify HEAD` exits 128. |
| `r1/tests/test_c3_audit_dryrun.py::test_dryrun_on_the_frozen_corpus_partitions_the_whole_population` | Git-pointer artefact: `git rev-parse --show-object-format` exits 128. |
| `r1/tests/test_c3_audit_dryrun.py::test_dryrun_table_records_the_sweep_index_path_and_sha` | Git-pointer artefact: `git rev-parse --show-object-format` exits 128. |
| `r1/tests/test_c3_env_replay.py::test_cli_dry_run` | Git-pointer artefact: `fatal: not a git repository: (null)`. |
| `r1/tests/test_c3_env_replay.py::test_dry_run_on_the_frozen_corpus_selects_the_declared_16_cases` | Git-pointer artefact: `git status --porcelain` exits 128. |
| `r1/tests/test_c3_evidence_guards.py::test_evidence_plan_covers_all_and_rejects_stale_table` | Git-pointer artefact: `git rev-parse --verify HEAD` exits 128. |
| `r1/tests/test_c3_evidence_guards.py::test_replay_detects_deleted_rows_despite_self_signed_table` | Git-pointer artefact: fixture setup reaches `git rev-parse --verify HEAD` and exits 128. |
| `r1/tests/test_c3_release_prerequisites.py::test_actual_signed_c1_row_and_committed_receipt_shape` | Git-pointer artefact: `git rev-parse refs/remotes/origin/c1-chain-checkout-20261210` exits 128. |
| `r1/tests/test_d3_gate_output.py::test_capture_checks_releases_before_opening_the_input` | Git-pointer artefact: the recovered wrapper's `git fetch origin` exits 128 in the broken worktree. |
| `r1/tests/test_d3_gate_output.py::test_release_record_accepts_real_t0_v1_t1_v2_rows` | Git-pointer artefact: `git rev-parse --verify HEAD` exits 128. |
