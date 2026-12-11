# Independent tier-E review of the D.3c A5 sidecar digests

Task `local/20261210-05`, ordered unit (3). Base
`9f7732dcbe659b7d80c04d8529e5570bb65c70b9` (accepted fixture `b8081b6a`
merged with published main `1353f8fb2`). The original candidate was
`fc57b8e0c6a9140f4a509b133749ee31501da7a9`; after the findings below the
author amended it through `c98e9186`, `d50c94cd`, and final candidate
`d514a6259e3aadc717361bf84b414b29f32decb2`. This verdict applies to that
final tip. The original `fc57b8e0` is not accepted as-is.

FINAL VERDICT: ACCEPTED

There is no open blocking or major issue at `d514a6259`. The matched full
`r1/tests` base/tip run completed with zero new and zero missing
FAILED/ERROR IDs; the only pass-count change is the 25 new tests.

## Findings and disposition

| ID | Severity | Finding | Disposition |
|---|---|---|---|
| M1 | Major | The original `_check_code_pins` accepted an empty or subset `code` map, so deleting code pins disabled code-byte verification. | Fixed in `c98e9186`: exact `REQUIRED_CODE_PATHS` set required. Empty, deleted, escaping, and wrong-hash pins were probed fail-closed. |
| M2 | Major | The original `base_files` check iterated only supplied entries, so deleting a base-file pin passed. | Fixed in `c98e9186`: exact key set must equal the bound pin's `base/*` set. Deleted and extra entries were probed fail-closed. |
| M3 | Major | The original C4 check bound `model_input_bytes` to `model_row` and the cache key to `row`/`prompt`, but did not bind those two representations to each other. A replaced proposal could carry a valid cache key for one prompt while sending another. | Fixed in `c98e9186`: expected model row, model bytes, feature bytes, prompt bytes, and cache key are cross-checked. The final regression mutates the nested model row and recomputes its bytes while leaving the cache key unchanged; it refuses before I/O. |
| m1 | Minor | The original manifest temperature was only checked for finite positivity, not equality with the hash-pinned calibration JSON. Forecast identity was safe because the loader reads the calibration file, but the pin record could be internally inconsistent. | Fixed in `c98e9186`; a valid positive mismatch is now refused. |
| m2 | Minor | `forecast_online` originally accepted a same-digest A6-named prior or a prior whose `expected_digest` had been mutated. Normal `make_prior` use was safe, but fallback audit identity could be wrong. | Fixed in `d50c94cd`: prior name, expected digest, and exposed digest must all match A5/deployment. |
| m3 | Minor | The first manifest-path guard and model-row regression were weaker than the implemented fix: the frozen path helper uses exact-name membership, and the first regression left stale request bytes. | Fixed in `d514a6259`: local filename/immediate-parent guard and a consistent-model-row mutation regression. |

Two non-blocking API observations remain:

- The public boundary intentionally preserves several fail-closed exception
  families: `D3CSidecarError` for D.3c manifest/composition refusals,
  `learned.PinError` for artifact/base verification, and
  `ArmsFreezeError`/`RuntimeError` for guarded paths (with `OSError` still
  possible for ordinary unreadable files). Callers should not assume every
  `bind_d3c_a5` failure is a `D3CSidecarError`.
- The manifest path guard is name-based defense in depth (filename and
  immediate parent), not content authorization or a full ancestor-path
  policy. The default manifest is safe, and the module docstring correctly
  says the pin record is not a signed authorization.

## Scope and immutability

The final base-to-tip diff contains exactly the three requested additions:

- `r1/c3/d3c_sidecar.py`
- `r1/tests/test_d3c_sidecar.py`
- `docs/r1/proposals/d3c_sidecar_20261211/DEPLOYMENT_PINS.json`

`git diff --check` passed. A separate diff over the signed authorization,
arms-frozen, report, and frozen module paths was empty. In particular,
`d3_sidecar.py`, `serve.py`, `d3/learned.py`, and `d3c_features.py` are
byte-unchanged from the base.

| Final reviewed file | SHA-256 |
|---|---|
| `r1/c3/d3c_sidecar.py` | `d1007edcf9839784985be1749f8b7dc6dbd17e786093b61e5cd837c38d30e851` |
| `r1/tests/test_d3c_sidecar.py` | `29f972772633b7fa4922fe2e0f81a1171e1ab89a502fdc91dd92db4d53ccfa17` |
| `docs/r1/proposals/d3c_sidecar_20261211/DEPLOYMENT_PINS.json` | `8f507a54d4b79459236667b65a15db96ba12bbf49705177c508960143f21ffcd` |

## Independent published-pin recomputation

I parsed the published arms-frozen JSON independently, rehashed the local
record, P.4 pin, host config, calibration, registry and code files, and
recomputed both digest layers from the published values:

| Item | Independently confirmed value |
|---|---|
| Arms-frozen record | `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` |
| A5 checkpoint tree | `868413fab4b89da4670ec7f8fd34905324cb811997cf983cb94f58cb4564a4ed` |
| A5 checkpoint manifest | `395c313d0b8198ddd203b93ffb9b20be872b465b13f6de308742ffc98931e779` |
| Adapter | `6783cfd2d77b6d54ff75b12878799ae1d9c7afbffd9452306e3fa0304057b8e8` |
| Heads | `df9271c83c0966e87a28e150c7604a0ab41e7a62e16d12eabdc570661690645f` |
| Calibration | `51dc1879d0458af75c8c0e8e9aa58d4c1e31a33342fc9e68c2f2b5bbeb57f551` |
| P.4 arm pin | `5b2f9da7cafd6d1a2d84185f558d4daef81a72d91d01e28aca05c45aba93a5ee` |
| Host config | `bb0c7251a5d47e04e82e33c738160be317bfbf59984b82a0d611b0798c4fa908` |
| Base-file set | 13 files, exact match to P.4 staging and D.3b deployment records |
| Base digest layer | `eb26b1dfed55f235fb62bc812da952b7b4c132cf72dac52cf2d13253fddc168f` |
| Composite A5 digest | `a27ed3f1cd136a8aaef6104f84d40c39defa7ecee3138b7b3a75a00c14caea0e` |

All five code pins match the final files. The production health capture at
`docs/r1/reports/d3b_prod_launch_20261208/captures/attempt-02/logs/02-health.json`
has the same composite digest and version
`A5/c3_sidecar/v1/Qwen/Qwen3.5-4B-Base@1001bb4d826a52d1f399e183466143f4da7b741b`.

The multi-GB base/checkpoint bytes are not present in this review worktree.
Their tree/file values were cross-checked against the published arms record,
P.4 pin, D.3b deployment record and staging receipts; the composite itself was
independently recomputed from those pinned values. At bind time the reviewed
`learned.bind_a5` path rehashes the actual supplied bytes.

## Fail-closed mutation checks

Independent synthetic probes against the final binding logic refused:

- positive temperature mismatch, deleted/extra base-file pins;
- empty/deleted code-pin sets and a wrong code hash;
- changed adapter, heads, checkpoint manifest, calibration, P.4 pin, host
  config, base tokenizer, and arms-frozen record bytes;
- an extra base file and an extra checkpoint file.

Artifact-byte failures surfaced as `PinError`; manifest/pin-record failures
surfaced as `D3CSidecarError`. No probe reached service construction.

## C4 request, cache, version and digest identity

Independent C4 construction at the four required calls produced byte-for-byte
identity with `D3SidecarPrior._body` and the expected cache key:

| Call | Request bytes | Request SHA-256 |
|---|---:|---|
| 20 | 2383 | `691b4e200a92938cf77b646cf2f64c8e5537ca570677fb7e066f6cc2787b01f0` |
| 21 | 2425 | `55a3abbcc1ca5e1de93236ee0853bb094d475daee19c74cb3d4a86611e20de80` |
| 79 | 4389 | `26dbed9cca37db08565061466743c87580d846ef39146919bd721388ad55b1cc` |
| 80 | 4422 | `467c9c26542115e842b9fe1e5a6d4fcd5f55d9c2d98f054590811512bcde12df` |

The focused suite captures the exact `POST /forecast` body at each call and
monkeypatches T0 `serialize_view` to raise if invoked. No T0 serializer is
called by the adapter or `D3SidecarPrior.forecast`.

Adversarial final-tip probes also refused a consistently replaced model row
and request-byte field with an unchanged cache key, inconsistent feature or
prompt bytes, an A6 prior with the same digest, and a mutated prior
`expected_digest`, all before network I/O. Successful forecasts must carry
the deployment digest, zero LLM calls, and the exact service version;
fallback forecasts retain the reviewed D.3 client version/fallback rule.

## Health and failure behavior

The final health path was independently exercised against malformed JSON,
HTTP 503, a closed connection, wrong digest, wrong version, non-ready status,
and a non-loopback URL. Results were fail-closed: malformed/non-200/lost and
not-ready responses raise `SidecarLost`; wrong digest raises
`SidecarPinMismatch`; wrong version raises `D3CSidecarError`.

Forecast behavior delegates to the unchanged reviewed D.3 client: malformed
JSON/probabilities fall back exactly once with `prior_unavailable`; a lost
connection raises `SidecarLost` without fallback; a well-formed wrong digest
raises `SidecarPinMismatch` without fallback. The focused suite checks the
forecast/fallback counters and single-request behavior.

## Calibration and bin order

The manifest temperature `1.0392511862253513` equals the hash-pinned
calibration JSON. `FrozenA5Loader` reads that file and applies
`apply_temperature` once to the 12 logits; the adapter performs no second
scaling. On asymmetric logits, an independent softmax calculation differed
by at most `3.47e-18`, while reversing bin order changed probabilities by
`0.9680115463`. The result has 12 finite non-negative entries summing to one.

## Data boundary and test evidence

Direct adapter reads are limited to the guarded manifest, the hash-checked
arms record/calibration, and exact pinned code files. Artifact/base/host
reads remain in `learned.bind_a5` with its sealed/input-path refusals. The
adapter starts no host job, chooses no TASL placement, authorizes no smoke or
evidence, and contains no label/evaluation-value access.

Final focused run at `d514a6259`, with a fresh `TMPDIR`, no cacheprovider,
one-thread limits, Anaconda Python, and
`AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/d3c-harness-20261211`:

```text
25 passed in 6.30s
```

The parent completed the matched full `r1/tests` base/tip run at exact
candidate `d514a6259` with accepted harness `0af0a49c`, a fresh `TMPDIR`,
serial execution, no cacheprovider, and one-thread limits:

| Run | Failed | Passed | Skipped | Errors | FAILED/ERROR IDs |
|---|---:|---:|---:|---:|---:|
| Base `9f7732dc` | 173 | 5348 | 183 | 27 | 200 |
| Tip `d514a6259` | 173 | 5373 | 183 | 27 | 200 |

The exact ID comparison found **0 new and 0 missing** failures/errors. The
`+25` passes are precisely the new focused tests. The pre-existing failures,
including the fixed-smoke tree-hash mismatch reported on the base worktree,
are unchanged and are not regressions from this delta. The matched-suite
condition is cleared.
