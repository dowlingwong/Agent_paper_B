# Review — D.3c launch-03 fixture-identity diagnosis

Reviewer: independent local review, 2026-12-14. Read-only on the deliverable;
no SSH, no network, no credentials, no deliverable file modified.

## Verdict

**ACCEPT WITH MINORS.** No blocking issue.

The central diagnosis is independently confirmed: the focused readiness evidence
is the synthetic online/offline identity case at **call 20** with the test
module's constants, while the launch driver compares it against the fixed E1
record fixture at **call 21** with the runtime constants and the A5 model pin.
The mismatch is a fixture/evidence-binding defect, not an interpreter or
tokenizer difference. The minor findings concern evidence labelling and
unverifiable ancillary claims, not the diagnosis.

## 1. Bundle integrity

`cd evidence && shasum -a 256 -c SHA256SUMS` → all 12 files `OK` (exit 0).

`diag-summary.json`'s `hashes` block also matches the actual SHA-256 of every
file it lists; `diag-summary.json` itself is covered by `SHA256SUMS`
(`a52da04185279f6a1736847005f5abf99815b9e1b576c6f393e6823dd7e6d641`).

No deliverable file was changed. I used only local reads and local Python; the
temporary scratch directory created for the independent recomputation was
removed.

## 2. `diag-summary.json` checks recomputed — all 8 are true

I loaded `diag-trackp.json`, `diag-torch312.json`,
`focused-feature_bytes.json`, `STOP.json` and `diag-summary.json` and
recomputed each equality myself.

| `checks` key | Objects compared | Result |
|---|---|---|
| `focused_top_level_equals_diag_step20` | `focused-feature_bytes.outputs` four digests == `diag-trackp.variant.focused_T_step20` == `diag-summary.diagnostic.focused_T_step20` == `diag-summary.focused_evidence` | true |
| `focused_step20_differs_from_real` | `focused_T_step20` (`3c0a1561…`, `c8b894bc…`, `b35a57b9…`, `691b4e20…`) vs `record_runtime_params` (`e5839b7b…`, `57417df4…`, `029f4bac…`, `c59ee40a…`); all four differ | true |
| `real_stop_equals_diag_record_runtime` | `STOP.real_sidecar_fixture` four digests == `diag-trackp.variant.record_runtime_params` (and == `diag-summary.real_sidecar_fixture`) | true |
| `record_equals_test_ledger_step21_runtime` | `record_runtime_params == test_ledger_step21_runtime_params` exactly (all four) | true |
| `test_step20_runtime_differs_from_real` | `test_ledger_step20_runtime_params` vs `record_runtime_params`; all four differ | true |
| `model_digest_changes_only_cache_key` | `record_runtime_sigma_pool_testmodel` vs `record_runtime_params`: only `cache_key` differs; features/prompt/model-input equal | true |
| `tokenizer_path_does_not_change_digests` | `record_runtime_sigma_TOKS_model` vs `record_runtime_params`: all four equal (including `cache_key`) | true |
| `interpreters_identical_all_variants` | `diag-trackp.variant == diag-torch312.variant`; the literal `"variant"` subtree is byte-identical; only the top-level `"transformers"` line differs (`5.19.0` vs `4.49.0`) | true |

I also checked the field-level isolations stated in the CAPTURE:

- step 20 vs 21 (same runtime constants/A5/pool): all four digests differ.
- test sigma `0.05` vs runtime `0.004375999475774913` (same step/A5/pool): all
  four differ.
- test model digest `'a'*64` vs A5 `a27ed3f1…` (same step/sigma/pool): only
  `cache_key` differs.
- whitespace vs host pool tokenizers (same step/sigma/model): all four equal.

### Independent digest recomputation (not just equality of stored values)

Using the reviewed source at `e277cf48` (the local `review-12-checkout` files
hash-match the e277cf48 blobs: `r1/c3/d3c_features.py`
`4a296bf35c1985021e1c9ca9a5043c75ad54cfc918b6be6cf5c2811862be729e`,
`r1/tests/test_d3c_c4_features.py`
`6e0483cb4188173048be699f163ca1ebb5caf298728857ff782f7b33f72e8bdf`,
`r1/c3/d3c_smoke.py`
`d44cb10f11953c87c22d85747f6cb5ab3e1015dac29d8cf059fd46c3d046d0f4`;
fixture `f9948ba0…` and constants `6cb2199b…` also hash-match the runtime-03
pins), I rebuilt the fixture objects and recomputed the digests from scratch
under a third interpreter (Python 3.14.5, NumPy 2.4.6; the diag used 3.12.16 /
2.4.4). `scipy` is imported by `r1/c3/labels.py` but is not installed locally;
I used a review-only stub whose members raise on use. The stub was never
called on this path, and all runs succeeded.

Results (exact matches to the diag values):

| Build | cache_key | features | prompt | model_input |
|---|---|---|---|---|
| focused step 20, test constants | `3c0a1561…` | `c8b894bc…` | `b35a57b9…` | `691b4e20…` |
| record/runtime, A5 | `e5839b7b…` | `57417df4…` | `029f4bac…` | `c59ee40a…` |
| test ledger step 21, runtime params, A5 | `e5839b7b…` | `57417df4…` | `029f4bac…` | `c59ee40a…` |

I reproduced the entire `focused-feature_bytes.outputs` object (top level plus
`per_step` 20/21/79/80) and all **11** `diag-trackp.variant` entries exactly.
The six BPE pool tokenizers were not loaded locally (no `transformers` and no
network); for the pool-tokenizer variants I used the test's whitespace
tokenizer and relied on the diag's demonstrated tokenizer-independence. The
prompt has `history_dropped: 0` and is far below the 896-token budget (363
whitespace tokens for step 20, 370 for step 21), so no tokenizer can change the
prompt/model-input bytes by trimming on this fixture. The diag's two runs
provide the direct six-tokenizer evidence.

## 3. Focused evidence selection is call 20

The generator at `.compute-supervisor/d3c_focused_evidence.py`:

```python
    first = per_step["20"]
    out = dict(first)
    out["call_indices"] = [20, 21, 79, 80]
    out["tokenizer_scope"] = "host"
    out["per_step"] = per_step
```

`focused-feature_bytes.outputs.per_step` matches
`diag-trackp.variant.focused_T_step20/21/79/80` for all four points, and the
top-level four digests equal `per_step["20"]`. I also reproduced the four
`per_step` values from the test's own `T.online(...)` path (online/offline
features matched at all four steps), so the generator's selection is confirmed,
not merely inferred from the stored JSON.

## 4. Driver comparison and focused schema

The exact comparison in `r1/c3/d3c_smoke.py` at e277cf48 is:

```python
1996            expected_features = focused_outputs["feature_bytes"]
1997            for field in ("features_bytes_sha256", "prompt_bytes_sha256", "model_input_bytes_sha256", "cache_key"):
1998                if real_fixture[field] != expected_features[field]:
1999                    raise SmokeStop(f"the real sidecar fixture {field} differs from the focused readiness evidence")
```

The focused `feature_bytes` schema check is:

```python
581        elif key == "feature_bytes":
582            for field in ("features_bytes_sha256", "prompt_bytes_sha256", "model_input_bytes_sha256", "cache_key"):
583                if not HEX.fullmatch(str(outputs.get(field, ""))):
584                    raise SmokeStop("the focused feature-byte evidence lacks a digest")
585            if outputs.get("call_indices") != [20, 21, 79, 80] or outputs.get("tokenizer_scope") != "host":
586                raise SmokeStop("the focused feature-byte evidence lacks the 80-call host-tokenizer checks")
```

The schema only hex-validates the four **top-level** digests; it requires
`call_indices == [20, 21, 79, 80]` and `tokenizer_scope == "host"`. It never
validates `per_step` and never binds the top-level digests to a particular
call or fixture. That is the exact gap: the driver cannot tell that the
top-level values are call-20 synthetic-test constants rather than the real
fixture's call-21 runtime/A5 values.

`_fixed_online_fixture` (lines 1840–1853) builds the real fixture with
`build_online_t1_from_record(record, instance_seed=N.SMOKE_INSTANCE_SEEDS[0],
node=N.SMOKE_NODE, spec_suite="mlgym",
sigma_node=constants.noise[N.SMOKE_NODE]["sigma_node"],
model_digest=deployment.digest, tokenizers=serialize.pool_tokenizers(...))`,
i.e. the fixed E1 record at step 21, runtime sigma, A5 digest and the host
tokenizer pool.

## 5. Record facts

`e1_record.json`:

- `step == 21`; `budget.proposal_calls_used == 21`; `budget` is
  `{llm_call_cap: 80, proposal_calls_used: 21, proposal_cap: 80}`.
- `ledger_prefix` length 21. I independently reconstructed `ledger()` from the
  e277cf48 test source and verified `record["ledger_prefix"] == ledger()[:21]`
  is true, including the step-20 controlled skip as the last prefix entry.
- `proposal.diff == T.DIFF`; `best == prefix[-1]["best_after"]`;
  `node == {name: "mlgym_fmnist", metric_direction: "maximize"}`.
- The runtime sigma is `0.004375999475774913` (from
  `a1_a2_constants.json` `nodes.mlgym_fmnist.sigma_node`), vs test `SIGMA =
  0.05`.
- The A5 model digest is
  `a27ed3f1cd136a8aaef6104f84d40c39defa7ecee3138b7b3a75a00c14caea0e`, vs
  test `MODEL_DIGEST = "a"*64`.
- The evidence `e1_record.json` hash (`f9948ba0…`) equals
  `runtime-03.json.fixture_e1_record_sha256` and the e277cf48 fixture blob;
  the constants hash (`6cb2199b…`) equals the runtime-03/STOP `a2_constants`
  pin. The diagnostic therefore used the pinned fixture and constants.
- `record_runtime_params == test_ledger_step21_runtime_params` exactly (all
  four fields); both were also independently recomputed exact.

## 6. Interpreter and tokenizer isolation

- `diag-trackp.json` and `diag-torch312.json` have identical Python
  (3.12.16), NumPy (2.4.4) and paper commit (`e277cf48…`), and differ only in
  top-level `transformers` (`5.19.0` vs `4.49.0`). The entire `variant`
  subtree is byte-identical (I compared the literal text, not just parsed
  dicts).
- Tokenizer path: `record_runtime_sigma_TOKS_model` vs
  `record_runtime_params` — all four digests identical.
- Model digest: changes `cache_key` only.
- Step 20 vs 21: changes all four.
- Test sigma vs runtime sigma: changes all four.

## 7. Proposer release arithmetic

`proposer-release.json`:

- `started_utc = 2026-12-13T20:44:44Z`
- `ended_utc = 2026-12-14T00:38:53Z`
- computed difference = 14,049.0 s, exactly `held_seconds`.
- 14,049.0 / 3600 = 3.9025, exactly `held_gpu_hours`.

The release record's SHA-256 (`9edf3672…`) matches the CAPTURE and
`diag-summary.hashes`.

## 8. Journal reconciliation

`journal-reconciliation.json`:

- Both records (`d3c-proposer-attest-20261213b`,
  `d3c-smoke-launch-03-20261213a`) are exactly equal, object for object, to
  the corresponding entries in the live `.compute-supervisor/round.json`.
- They carry explicit terminal state: `RELEASED` (proposer) and `STOP`
  (launch), with `stopped_utc` and `terminal_recorded_utc`.
- All original fields are preserved: `host`, `key`, `kind`, `remote_id`,
  `status`, `task`, `time`. `status` remains `"submitted"` because the
  reconciliation adds a `terminal` overlay rather than rewriting the original
  submission status; this is the journal's actual convention (the live
  `round.json` has the same shape) and is not a lost field.
- `round == 51d82dce3a204e18abf54c94deb00e7f` matches the live journal.
- `after_sha256 == 2bd9141fee78f97c992c33350832ab28905c96fa131b5b36e17b984e7c4af6bb`,
  which is exactly `sha256(round.json)` (serialized `indent=1` + newline).
- The proposer's terminal `evidence` cites `proposer-release.json` with hash
  `9edf3672…` (matches); the launch's cites `STOP.json` with hash `6c86e2f7…`
  (matches) and the sealed `SHA256SUMS` `19b6a505…` (not in the bundle).
- `before_sha256` (`e6107fa3…`) cannot be reconstructed from the bundle
  because no copy of the pre-reconciliation journal is included. It is an
  unverified anchor, not a demonstrated error.

## 9. CAPTURE verdict, overclaims and missing caveats

The CAPTURE's verdict follows from the evidence: the mismatch is a
different-fixture / evidence-binding defect, not an interpreter or tokenizer
difference. The sidecar itself answered correctly (`STOP.real_sidecar_fixture`
pass true, `latency_s ≈ 6.6874`, pinned A5 digest), and the diagnostic rebuild
reproduces the sealed real-fixture digests exactly.

Minor issues, none of which changes the verdict:

1. **`tokenizer_scope: "host"` is not backed by the focused generator.** The
   generator calls `T.online(...)`, which passes `T.TOKS` — the test's
   `"whitespace"` tokenizer — yet it hardcodes `"tokenizer_scope": "host"`,
   and the shell generation script asserts that literal. The CAPTURE correctly
   says the focused test uses a whitespace tokenizer, but it does not flag that
   the evidence file's `"host"` label is therefore inaccurate. The diagnostic
   separately shows the host-pool path does not change the bytes, so this is
   not the cause of the launch STOP; it is an evidence-semantics defect that
   should be corrected or explicitly caveated if the evidence is regenerated.
   Relatedly, the evidence's `command` is the pytest invocation, while the
   `outputs` block is emitted by the separate, unpinned
   `d3c_focused_evidence.py`; the bundle does not include a hash of that
   generator, so the command-to-output provenance is indirect.
2. **Tokenizer-independence is demonstrated on the step-21 record fixture.**
   The step-20 focused prompt is also untrimmed (`history_dropped: 0`, 363
   whitespace tokens against a 896-token budget), so it is structurally safe,
   but the evidence does not record that margin. Wording the check as
   "record-fixture whitespace vs pool" would be more precise.
3. **`diag-summary.attribution.primary` wording.** "the only difference in
   cache_key is the A5 model digest" is ambiguous: `record_runtime_params` and
   `test_ledger_step21_runtime_params` are exactly equal, not different. The
   intended comparison is `record_runtime_sigma_pool_testmodel` vs
   `record_runtime_params`. The `checks` and table are correct; the sentence
   should be reworded.
4. **The driver cross-check has no end-to-end semantic test.** The D.3c test
   fixture uses dummy digests, and
   `test_real_sidecar_fixture_contract_and_counter_reset` monkeypatches
   `_fixed_online_fixture`, so the mismatch path (focused top-level vs real
   fixture) is not exercised with a coherent fixture. This is a process gap
   that let the call-20/call-21 binding error through; it is not a
   contradiction of the diagnosis.
5. **Ancillary claims not verifiable from this bundle.** The CAPTURE's
   statements about `gpu-lease.json` now carrying `ended_utc`/`held_seconds`,
   the absence of other live Paper B work, the `≈0.007 h` TASL-2 usage, the
   `6.2 GPU-h` threshold, host mtimes, and the sealed note/addendum/SUMS files
   are not represented by included artifacts. They are separate from the
   fixture-identity diagnosis and do not affect it.

## 10. Required changes

None blocking. Recommended, in priority order:

1. In any corrected/regenerated focused evidence, make `tokenizer_scope`
   truthful: either actually run the host pool for the top-level claim, or
   label the whitespace computation and record the tokenizer scope explicitly.
2. Reword the `diag-summary.attribution.primary` sentence about the A5
   cache-key comparison.
3. Add a driver-level test that binds the top-level focused digests to a named
   call/fixture, so a call-20-vs-call-21 regression fails before a launch.
4. If the release/journal claims are to be audited from the bundle, include
   the pre-reconciliation journal copy and the current `gpu-lease.json`.

## Bottom line

**ACCEPT WITH MINORS.** The core findings — focused top-level = call 20 test
constants; STOP real fixture = call 21 runtime/A5; the driver compares them;
the two interpreters and the tokenizer path are byte-identical; the record's
step/budget/prefix/sigma/model facts; the release arithmetic; and the
terminal journal overlay — all check out independently. No blocking issue.
