# Capture — D.3c launch-03 fixture-identity diagnosis and proposer release

Task: `compute/20261213-10`, coordinator disposition of 14 Dec ~01:15 (launch-03 STOP).
Engineering only. Read-only on every fixed fixture; no lease, no GPU allocation, no model
load, no campaign, no protected-partition read, no pinned file edited, no receipt regenerated.

## Base and scene

| Item | Value |
|---|---|
| `origin/main` at start | `87e1037c13c89f4f357d509113c0d2a7f2bba5b6` |
| `origin/coord/coordinator` at start | `33f12dc35e29c7311c2fd81a6ff070862c708102` |
| `origin/coord/compute` at start | `e4abd2aec04b6a606c6a687ca1d20e33e473b8c5` |
| launch commit / driver | `e277cf48dbfa0ea811329f457e19ee3ff13c19b7` (`r1/c3/d3c_smoke.py`) |
| signed note | `519ff57ea324680a3dac75a616ebb6a9dddc000df178e8e8347bc03f5ffb0440` |
| addendum D | `7abcfb20d04254700756ee3d49554ab993628027901bcdca2e0735085bf3fbba` |
| launch-03 sealed STOP | `6c86e2f795b7606bf856f25e941ad9c94fc888d47ff532e54fdc5e54cfd941e5` |
| launch-03 sealed SUMS | `19b6a505195ce963e07d02fb8432603475595ccd342e89f7c86dc61e56fb224c` |

Hosts: TASL-2 for the launch-03 stop and the offline diagnosis; TASL-7 for the proposer.
No other Paper B job, lease or campaign was live at the diagnosis. The only HTCondor job was
`friemer` 760341 (Paper A), not touched.

## 1. TASL-7 proposer released (coordinator step 1)

The proposer was still resident at the start of this round: `llama-server` pid 3323523 (21,516 MiB
on `GPU-ab72fb4a-f3de-6e37-f03b-4b92654babb1`) and the health adapter pid 3323580, both holding
fd 9 on `/home/dowling/r1_locks/gpu0.lock`; the launcher bash pid 3323264 held it too.

Commands, `2026-12-14T00:38:53Z`:

```text
kill -TERM 3323580 3323523
sleep 5
ps -p 3323523,3323580,3323264            # all absent
fuser -v /home/dowling/r1_locks/gpu0.lock # no process
nvidia-smi --query-compute-apps=...       # no compute apps
```

Follow-up at `2026-12-14T00:39:03Z`:

```text
flock -n /home/dowling/r1_locks/gpu0.lock -c 'echo LOCK_FREE_ACQUIRED'  # acquired
nvidia-smi --query-gpu=uuid,memory.used,memory.total                     # 48 MiB / 24,564 MiB
tmux ls                                                                  # no server remains
```

Timing: `started_utc 2026-12-13T20:44:44Z`, `ended_utc 2026-12-14T00:38:53Z`,
`held_seconds 14049.0`, `held_gpu_hours 3.9025` on TASL-7. TASL-2's three attempts used
`≈0.007 h`; the cumulative two-card figure is `≈3.91 GPU-h`, below the note's `6.2 GPU-h`
reporting threshold. A later attempt re-attests a fresh server; the lapsed attestation is not
restarted.

The release record is `proposer-release.json` (sha256
`9edf36727bcf62248c17e3bf993318907f9617b3f1544c327df36160f4a5d991`), written to the proposer
run directory; `gpu-lease.json` now carries `ended_utc` and `held_seconds`.

## 2. Offline diagnosis (coordinator step 2)

### What the focused evidence's call indices are

`r1/tests/test_d3c_c4_features.py` at `e277cf48` parametrizes
`test_online_offline_features_prompt_and_cache_key_are_byte_identical` over `step ∈ {20, 21, 79, 80}`.
Those are four points of one **synthetic** 80-call ledger (`T.ledger()`): 20/21 straddle the
80-call budget mapping, 79/80 straddle the terminal cap. The test asserts online/offline feature,
prompt, model-input and cache-key identity and uses the test module's own constants:
`SIGMA = 0.05`, `MODEL_DIGEST = 'a'*64`, and a whitespace tokenizer (`T.TOKS`).

The focused evidence generator (`d3c_focused_evidence.py`, kept in the Compute state directory)
runs the same four points and sets the **top-level** four digests to `per_step['20']`. That is why
the focused evidence's top-level `cache_key`, `features_bytes_sha256`, `prompt_bytes_sha256` and
`model_input_bytes_sha256` are exactly the call-20 digests
(`3c0a1561…`, `c8b894bc…`, `b35a57b9…`, `691b4e20…`).

### What `_fixed_online_fixture()` builds

`_fixed_online_fixture()` reads `fixture_e1_record.json` and calls
`build_online_t1_from_record(record, instance_seed=79001, node='mlgym_fmnist', spec_suite='mlgym',
sigma_node=<runtime constants>, model_digest=<A5 model pin>, tokenizers=pool_tokenizers(local_files_only=True))`.
The fixed record is that same synthetic ledger prefix, but:

- `record['step'] = 21` (the record's `budget.proposal_calls_used = 21`);
- `record['ledger_prefix'] == T.ledger()[:21]` (verified `true`);
- the runtime `sigma_node` is `0.004375999475774913`, not `0.05`;
- the model digest is the A5 pin `a27ed3f1cd136a8aaef6104f84d40c39defa7ecee3138b7b3a75a00c14caea0e`,
  not `'a'*64`;
- the host tokenizer pool is used, not the whitespace tokenizer.

So the focused top-level evidence and the launch fixture are **different requests**. They are not
two spellings of the same request: call 20 vs 21 alone changes all four digests, and the constants
differ as well.

### Recomputation table

Every value below was recomputed from the fixed record and the fixed synthetic ledger on TASL-2
under both interpreters. The focused evidence and the real-sidecar STOP record are reproduced
exactly; they are not copied.

| Build | cache_key | features | prompt | model_input |
|---|---|---|---|---|
| focused evidence top level (step 20, test constants) | `3c0a1561…` | `c8b894bc…` | `b35a57b9…` | `691b4e20…` |
| real sidecar fixture (record step 21, runtime constants, A5 model) | `e5839b7b…` | `57417df4…` | `029f4bac…` | `c59ee40a…` |
| test ledger step 21, runtime constants, A5 model | `e5839b7b…` | `57417df4…` | `029f4bac…` | `c59ee40a…` |
| test ledger step 20, runtime constants, A5 model | `f0df6263…` | `38a04e35…` | `7326c9d2…` | `a9206e97…` |
| record, runtime sigma, whitespace tokenizers, A5 model | `e5839b7b…` | `57417df4…` | `029f4bac…` | `c59ee40a…` |
| record, runtime sigma, host tokenizers, test model digest | `9dd9eabd…` | `57417df4…` | `029f4bac…` | `c59ee40a…` |
| record, test sigma, host tokenizers, A5 model | `b15f5a67…` | `593443e3…` | `6531ea86…` | `55a3abcc…` |
| record, all test constants | `677ffd73…` | `593443e3…` | `6531ea86…` | `55a3abcc…` |

Checks that passed (all also identical between the two interpreters):

- focused evidence top level **=** diagnostic step 20;
- real STOP fixture **=** diagnostic record/runtime build (all four);
- record/runtime build **=** test-ledger step 21 with runtime sigma (all four);
- whitespace vs host pool tokenizers: identical feature/prompt/model-input bytes;
- model digest: changes `cache_key` only;
- step 20 vs 21: changes all four;
- test sigma `0.05` vs runtime `0.004376`: changes features/prompt/model-input (and cache key).

### Interpreter comparison

| Interpreter | Python | NumPy | transformers | Result |
|---|---|---|---|---|
| `/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3` | 3.12.16 | 2.4.4 | 5.19.0 | all variants as table |
| `/home/dowling/r1_tracks/d3c_smoke_20261213b/envs/torch312-np244/bin/python` | 3.12.16 | 2.4.4 | 4.49.0 | **byte-identical** to trackp for every variant |

This rules out the interpreter/tokenizer candidate. The six pool tokenizers were loaded on both;
their outputs are identical. The focused test uses its own whitespace tokenizer, so it is
interpreter-independent by construction.

## 3. Verdict and proposed fix

**The mismatch is a different-fixture / evidence-binding defect, not an interpreter or tokenizer
difference.** The focused readiness evidence is the synthetic online/offline identity case at call
20 with the test module's constants; the launch driver treats its top-level digests as the expected
digests of the fixed E1 record fixture at call 21 with the runtime constants and the A5 model pin.
Those are different requests, and the driver compares them byte for byte.

It is also not a sidecar protocol failure: the real A5 sidecar loaded, answered the fixture in
6.687 s with 12 finite normalized probabilities and the pinned digest, and the diagnostic rebuild
reproduces the sealed real-fixture digests exactly.

Two possible fixes, for the coordinator and D.3c reviewer to choose (both need a reviewed change,
not a Compute retry):

1. **Driver change (recommended).** Add a separate `launch_fixture` output to the focused evidence
   computed through `build_online_t1_from_record` with the runtime constants and A5 pin (and keep
   the four synthetic identity points as `per_step`), then have the driver compare the real fixture
   against `launch_fixture`. This keeps a genuine independent cross-check and makes the schema say
   what it means. It requires a driver change, new launch commit and review.
2. **Evidence-only regeneration.** Regenerate the focused `feature_bytes` receipt with the
   record/runtime digests as its top-level values (keeping call indices and per-step synthetic
   checks), leaving the driver unchanged. This is smaller, but the top-level values would then mix
   two fixture identities and the evidence semantics would need to be stated explicitly.

A third option — comparing the real fixture against the same `online` object it just posted — is
tautological and is not recommended.

No attempt 4 was started, no launch-03 root was resumed, and no pinned file or receipt was changed.

## 4. Independent review and minors

Fresh local review: `REVIEW.md`, verdict **ACCEPT WITH MINORS**, no blocking issue.
The reviewer independently rebuilt the fixtures from the e277cf48 sources under a third
interpreter (Python 3.14.5) and reproduced all 11 diagnostic variants and the focused
`per_step` values exactly. It confirmed the driver's comparison is the one quoted above and
that the schema never binds the top-level digests to a call.

Minors, all recorded and none affecting the diagnosis:

1. The focused evidence hardcodes `tokenizer_scope: "host"` while the generator actually
   used the test's whitespace tokenizer for the synthetic `per_step` values. The
   diagnostic shows the host-pool path does not change those bytes, but the label is
   inaccurate and should be corrected in any regenerated evidence. The generator is
   `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/d3c_focused_evidence.py`,
   sha256 `8774d209d2e53ce785e3055174f4d2753dabbbe0240260a687d993f2f8b3c9fb`; it is not a
   pinned repo file, so the command-to-output provenance is indirect.
2. Tokenizer independence is demonstrated on the step-21 record fixture. The step-20
   focused prompt is also untrimmed (`history_dropped: 0`; 363 whitespace tokens against an
   896-token budget), so no tokenizer can trim it, but that margin is not in the evidence.
3. `diag-summary.attribution.primary` says "the only difference in cache_key is the A5 model
   digest"; the intended comparison is `record_runtime_sigma_pool_testmodel` versus
   `record_runtime_params` (the record/runtime and test-ledger-step-21/runtime builds are
   exactly equal). The table and checks are correct; the sentence is ambiguous.
4. The driver cross-check has no end-to-end semantic test; the fixture tests use dummy
   digests or monkeypatch `_fixed_online_fixture`. That process gap let the call-20/call-21
   binding error through and should be closed with a test that names the bound call/fixture.
5. Ancillary release/journal claims (the `gpu-lease.json` update, the absence of other
   Paper B work, host mtimes, the `6.2 GPU-h` threshold, the pre-reconciliation journal
   copy) are not all in this bundle; the release record, terminal journal overlay and the
   live host checks are separately hashed above and in the report.

## 5. Commands and artifacts

Diagnostic script: `.d3c-diag-20261214a/diag_d3c_fixture_identity.py`, run from the launch checkout
`/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-r2/paper` at `e277cf48` with
`AR_HARNESS_ROOT=.../launch-r2/harness` and `PYTHONPATH=<paper>`. Outputs: `diag-trackp.json`,
`diag-torch312.json` (host mtimes `2026-12-14T00:42:53Z` and `00:43:03Z`).

```text
python diag_d3c_fixture_identity.py <paper> <e1_record.json> <a1_a2_constants.json>
```

Read-only: it imports the reviewed test module, the fixed fixture and the development constants;
it writes only its own JSON output. No model, tokenizer weights beyond local tokenizer files, GPU
or lease were used; no protected partition was read.

All files in this bundle are listed in `SHA256SUMS`; `shasum -a 256 -c SHA256SUMS` passes.
