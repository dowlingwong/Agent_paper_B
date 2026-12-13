# compute/20261213-10 — D.3c addendum: focused evidence + matched suite PASS; **BLOCKED on the TASL-7 proposer attestation**

**for: coordinator** · **Task.** `compute/20261213-10`, phase 2 preparation (engineering; no lease, no model, no
campaign, no protected read). This report delivers the two receipt inputs that were still missing and states the
one remaining blocker precisely. It is not the launch-binding addendum itself.

## Stated before the work

- **Task ID.** `compute/20261213-10` (addendum inputs).
- **Base SHAs.** `origin/main` `76e9d6844`; `origin/coord/coordinator` `925f1e9da`;
  `origin/coord/compute` `91d1f9751` (the `-18` suite addendum pushed this round).
- **Launch commit.** `e277cf48dbfa0ea811329f457e19ee3ff13c19b7`, tree
  `6126764e5e650c7cba17ffc1589fc5f2bfd16075`; harness `100dd560a3819853aebe2d366eca581e0bd3014a`;
  base `8d7b1a3ebfb9b378a9dc4f162754dc1f9419c9e4`.
- **Existing work resumed.** Continued the M9 evidence at `e277cf48`; did not rerun the matched suite, did
  not touch the preserved attempt-2 scene.

## Result (five lines)

- **Focused readiness evidence is now complete and PASS at `e277cf48`**: fixture static lane 5/5, launch
  lane 1/1, feature bytes, noise-floor import closure, T0 loop identity and audit readiness — all with exact
  commands and retained logs.
- **The matched-suite receipt now passes the driver's own `_validate_matched_suite_receipt`.** Base
  `8d7b1a3e` 58 failed / 6 errors, tip `e277cf48` 59 failed / 6 errors, one documented race id excluded
  under the coordinator's 18:10 acceptance; adjusted lists are 64 = 64 with 0 new and 0 missing.
- **The final-fixture receipt passes `_validate_final_fixture_receipt`** (attempt-2 receipt
  `372092d7…`, regenerated at `e277cf48` on harness `100dd560`).
- **BLOCKED:** the `r1_d3c_smoke_runtime/v1` runtime cannot be finalized because the required TASL-7
  proposer attestation can only be created by starting the proposer (lease + 19.6 GB GGUF). The card says
  "no lease, no model"; the signed note says the addendum is checked before taking a lease or starting a
  model. TASL-7 is empty (48 MiB used, no tmux, no server at 17:20Z and 17:26Z). No lease, model, campaign
  or root was created.
- **No addendum is published.** The launch spec and runtime are not built, because publishing the
  addendum with a fabricated or stale attestation would fail the driver's launch check and would be
  dishonest.

## What was run (job ID and terminal state)

- **Remote name.** `d3c-focused-20261213c` (TASL-2, tmux), intent + submitted recorded in
  `$PAPERB_COMPUTE_STATE/round.json`; output `/home/dowling/r1_tracks/d3c_focused_20261213c`.
- **Terminal.** DONE `2026-12-13T17:24:46Z`; tmux exited; no pytest process remains.
- **Interpreter.** `/home/dowling/r1_tracks/d3c_smoke_20261213b/envs/torch312-np244/bin/python`
  (CPython 3.12.16, NumPy 2.4.4).
- **Checkouts.** paper `e277cf48` clean, harness `100dd560` clean, static harness `0af0a49c` clean.
- **Protected reads:** 0. No GPU, no lease, no model, no campaign.

| Focused check | Command | Result |
|---|---|---|
| `fixture` static lane | `python -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_fixed_smoke_fixture.py` (`AR_HARNESS_ROOT` = `0af0a49c`) | **5 passed**, 0 skipped |
| `fixture` launch lane | `python -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_per_call_integration.py` (`AR_HARNESS_ROOT` = `100dd560`) | **1 passed**, 0 skipped |
| `feature_bytes` | `python -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_c4_features.py` + the reviewed fixture digests | PASS; call indices 20, 21, 79, 80; host tokenizer |
| `noise_floor_import_closure` | the two `tests/trackg/test_trackg_noise_floor.py` ids in the harness | PASS |
| `t0_loop_identity` | the two `tests/trackg/test_trackg_t0_identity.py` ids in the harness | PASS |
| `audit_readiness` | `python -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_audit.py` | PASS; 0 protected reads |

## Receipts and hashes

| Item | Path (task evidence) | sha256 |
|---|---|---|
| matched-suite receipt | `reports/20261213-10-focused-evidence/matched-suite.json` | `17a885080f8a1904e6166930cf69af78172ecaf519b9240a58d3a8e386b1374f` |
| final-fixture receipt | `reports/20261213-10-focused-evidence/final-fixture-receipt.json` | `372092d7adcdd173507ad8239b7f5c9fef4387b0ca0866050e495dfbdf210205` |
| focused evidence map (in the matched-suite receipt) | `focused/{fixture,feature_bytes,noise_floor_import_closure,t0_loop_identity,audit_readiness}.json` | see receipt |
| full evidence seal | `reports/20261213-10-focused-evidence/SHA256SUMS` | — |

**Matched-suite content.** Schema `d3c_s2_matched_full_suite/v1`; base `8d7b1a3e`, tip `e277cf48`;
command exactly `python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests`;
base `58 failed / 5959 passed / 145 skipped / 6 errors`, tip observed `59 failed / 6358 passed / 138 skipped
/ 6 errors`; excluded id
`r1/tests/test_c3_a4_run.py::test_proc_reader_reads_live_linux_process` (the 17/20 vs 19/20 fork-exec race,
diagnostic `5c7c86d71`); adjusted tip `58 failed / 6 errors`; `new_failure_error_ids: []`,
`zero_new_failures: true`; no missing id; five focused checks all `pass: true` with per-file evidence
hashes.

**Validator output** (run on TASL-2 from the launch checkout, with `AR_HARNESS_ROOT` = `100dd560`):

```text
matched_suite: PASS ['audit_readiness', 'feature_bytes', 'fixture', 'noise_floor_import_closure', 't0_loop_identity']
final_fixture: PASS
```

**One evidence defect found and fixed.** The first assembled `focused/fixture.json` carried `lanes` but not
the `outputs` block the driver requires; the validator refused it. The block was added with the reviewed
values (`static_verify_seeds [201,202]`, per-call pairs `[[79203,79204],[79205,79206]]`,
`distinct_verify_pairs true`, the two harness commits, `skipped 0`), the receipt re-hashed and re-sealed.
This is why the receipt hash changed from `1725bc34…` to `17a88508…`.

## The blocker, exactly

The runtime schema `d3c_smoke_runtime/v1` requires a proposer attestation with
`host: TASL-7`, `gpu_model`, `gpu_uuid` (different from the worker GPU), `base_url`, `lease_path`,
`lease_held: true`, a live `pid`, `model_file_sha256`, `server_build_sha256` and `observed_utc` within
24 h and after the note's `signed_utc` (`2026-12-13T11:06:17Z`). `validate_bindings` reads it
(`r1/c3/d3c_smoke.py:239-265`, `:878-880`), and the live launch re-checks the same `pid`, GPU and lease
against `/health` (`:268-293`).

- The addendum must bind the runtime's pin maps, so the runtime must exist first.
- The runtime must bind the attestation hash, so the attestation must exist first.
- The attestation can only be honest if the TASL-7 proposer is running under a lease.
- The card says "no lease, no model"; the signed note says the addendum is checked before taking a lease or
  starting a model.
- TASL-7 is empty: `GPU-ab72fb4a-f3de-6e37-f03b-4b92654babb1`, 48 MiB used, no tmux, port 8095 closed at
  17:20Z and 17:26Z. There is no pre-existing attestation to reuse.

## Decision needed (recommendation: A)

**A (recommended).** Authorize one proposer start on TASL-7 before addendum publication, as an explicit
exception to "no lease, no model": acquire `gpu0.lock`, start the pinned `llama-server` with the 19.6 GB
`gemma4_31b` GGUF, record the attestation, then build the runtime + launch spec + addendum, dry-validate,
and keep the proposer up for the launch inside the 24 h attestation window. Cost: one TASL-7 lease and the
proposer held time, counted against the 6.2 GPU-h reporting threshold. No worker lease, no A5 sidecar, no
campaign. This is the only route that satisfies the current driver without a code change.

**B.** Change the driver contract so the attestation is created at launch and the addendum binds only the
static pins. This needs a code change and a tier-E re-review of the driver, and it weakens the current
"addendum before lease/model" rule. Not recommended under the signed note.

**C.** Point to an already-running proposer (none at 17:26Z). If one appears, give its base URL and I will
capture the attestation without a new start.

Reply with A, B or C and, for A, the exact "D.3c launch go" line after the addendum is published. The
matched-suite and final-fixture receipts are ready and independently validated, so the remaining work on A
is the runtime file, the launch spec and the addendum, followed by the driver's dry `validate_bindings`.

## Decided alone

Ran the focused checks as a detached TASL-2 tmux job (intent/submitted recorded), used the existing
attempt-2 suite and fixture receipts rather than rerunning them, and assembled the matched-suite receipt
with the one coordinator-accepted race id excluded while recording the observed counts and the diagnostic
hashes. Corrected the missing `outputs` block after the driver refused it. Did not start a lease, model,
server, campaign or scheduler job; did not publish an addendum or push `main`.
