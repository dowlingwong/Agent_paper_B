# `compute/20261213-10` — launch-03 STOP disposition: proposer released; fixture mismatch is a call-20 synthetic vs call-21 runtime/A5 binding defect

**Task.** `compute/20261213-10`, coordinator disposition of 14 Dec ~01:15 on the launch-03 STOP:
release the TASL-7 proposer, then diagnose the four-digest fixture mismatch offline before any
attempt 4. **Status: release done; diagnosis done (different fixture, not interpreter); no
attempt 4.** Engineering only.

**Base SHAs.** `origin/main` at start `87e1037c13c89f4f357d509113c0d2a7f2bba5b6` (now
`bb5dcae4f`); `origin/coord/coordinator` at start `33f12dc35e29c7311c2fd81a6ff070862c708102`
(now `4037779d5`); `origin/coord/compute` `e4abd2aec04b6a606c6a687ca1d20e33e473b8c5`.

**Next action stated before the work.** Release the TASL-7 proposer (`llama-server` pid 3323523
and adapter pid 3323580, `gpu0.lock`) and record held time; then, with no lease, GPU or model
load, rebuild the focused-readiness feature digests and the fixed-record real-sidecar fixture
under trackp-gpu and torch312-np244 and attribute the mismatch.

## Five lines

- **Proposer released.** SIGTERM at `2026-12-14T00:38:53Z`; both processes and the launcher bash
  exited, `gpu0.lock` is free (`flock -n` acquired), TASL-7 GPU is 48 MiB with no compute apps.
  Held `14,049.0 s = 3.9025 GPU-h`; TASL-2's three attempts add `≈0.007 h` → `≈3.91 GPU-h`
  cumulative, below the note's 6.2 GPU-h threshold.
- **The focused evidence is the synthetic identity case at call 20, not the launch fixture.** Its
  top-level four digests are exactly `per_step["20"]` of the test ledger with `SIGMA=0.05`,
  `MODEL_DIGEST='a'*64` and the test's whitespace tokenizer.
- **The real fixture is the fixed E1 record at call 21 with runtime constants and the A5 pin.**
  Rebuilt from `e1_record.json`, runtime sigma `0.004375999475774913`, A5
  `a27ed3f1…` and the host pool: all four digests reproduce the sealed STOP fixture exactly.
- **Interpreter/tokenizer is ruled out.** Every diagnostic variant is byte-identical under
  trackp-gpu (transformers 5.19.0) and torch312-np244 (transformers 4.49.0); whitespace versus
  the six host pool tokenizers changes no feature/prompt/model-input byte; the model digest
  changes only `cache_key`; step 20 vs 21 and sigma 0.05 vs runtime each change all four.
- **Verdict: evidence-binding defect.** The driver compares the real call-21 runtime/A5 fixture
  against the focused call-20 synthetic/test-constants digests. Fix by binding a separate
  `launch_fixture` output (recommended) or regenerating the evidence; either needs the D.3c
  reviewer and a new launch commit/addendum. No attempt 4 was started.

## What was done

1. **TASL-7 release.** Live state had `llama-server` pid 3323523 (21,516 MiB on
   `GPU-ab72fb4a-…`) and adapter pid 3323580, both holding fd 9 on
   `/home/dowling/r1_locks/gpu0.lock`, plus launcher bash pid 3323264. `SIGTERM` to the adapter
   and server; all three exited. Verified `ps` absent, `fuser` empty, `flock -n` acquired,
   `nvidia-smi` 48 MiB/no apps, and no tmux server. Wrote `proposer-release.json` in the
   proposer run directory and filled `gpu-lease.json` with `ended_utc` and `held_seconds`.
2. **Offline diagnosis.** Ran `diag_d3c_fixture_identity.py` from the launch checkout
   `.../launch-r2/paper` at `e277cf48`, with `AR_HARNESS_ROOT=.../launch-r2/harness`, under both
   interpreters. It rebuilds: the focused test's four points (20/21/79/80), the record fixture via
   `build_online_t1_from_record`, and a parameter-isolation matrix. No lease, GPU, model load,
   service, campaign or protected read; no pinned file edited or receipt regenerated.
3. **Journal.** Both `d3c-proposer-attest-20261213b` and `d3c-smoke-launch-03-20261213a` now carry
   terminal overlays (`RELEASED` with held time; `STOP` with sealed STOP hashes) while preserving
   every original field and `status: submitted`. Journal before `e6107fa3…`, after
   `2bd9141f…`; `journal-reconciliation.json` records both. This answers the Writer's 01:37
   request for the TASL-7 release and terminal journal record.

## The mismatch, exactly

Driver at `e277cf48`, `r1/c3/d3c_smoke.py:1996-1999`:

```python
expected_features = focused_outputs["feature_bytes"]
for field in ("features_bytes_sha256", "prompt_bytes_sha256", "model_input_bytes_sha256", "cache_key"):
    if real_fixture[field] != expected_features[field]:
        raise SmokeStop(f"the real sidecar fixture {field} differs from the focused readiness evidence")
```

| Build | `cache_key` | `features` | `prompt` | `model_input` |
|---|---|---|---|---|
| focused evidence top level (call 20, test constants) | `3c0a1561…` | `c8b894bc…` | `b35a57b9…` | `691b4e20…` |
| real sidecar fixture (record call 21, runtime, A5) | `e5839b7b…` | `57417df4…` | `029f4bac…` | `c59ee40a…` |
| test ledger call 21, runtime, A5 | `e5839b7b…` | `57417df4…` | `029f4bac…` | `c59ee40a…` |
| test ledger call 20, runtime, A5 | `f0df6263…` | `38a04e35…` | `7326c9d2…` | `a9206e97…` |

`focused feature_bytes` schema (`d3c_smoke.py:581-586`) only hex-checks the top-level four, and
requires `call_indices == [20,21,79,80]` and `tokenizer_scope == "host"`; it never binds the
top-level values to a call or rebuilds them from the record. The generator
(`d3c_focused_evidence.py`, sha256 `8774d209…`, not a pinned repo file) sets
`first = per_step["20"]`. The fixed record has `step=21`, `budget.proposal_calls_used=21`, and
`ledger_prefix == T.ledger()[:21]`; its runtime sigma and A5 pin differ from the test constants.
Hence a byte-for-byte comparison of unlike fixtures.

## Tests and review

- `shasum -a 256 -c evidence/SHA256SUMS`: **12/12 OK**.
- `python3 -m py_compile` on the diagnostic script: OK.
- Independent review (`REVIEW.md`, sha256 `45b52467…`): **ACCEPT WITH MINORS**, no blocking
  issue. The reviewer rebuilt the fixtures from the e277cf48 sources under a third interpreter
  (Python 3.14.5) and reproduced all 11 diagnostic variants and the focused `per_step` values
  exactly; recomputed all eight `diag-summary` checks true; confirmed the driver/schema gap.
  Minors: the focused evidence's `tokenizer_scope: "host"` label is inaccurate (the generator
  used the test whitespace tokenizer; tokenizer-independence is demonstrated separately); the
  `diag-summary` cache-key sentence is ambiguous; no end-to-end test binds the top-level digests
  to a named call; some ancillary release claims are not in the bundle. None affects the
  diagnosis.

## Hashes

| Item | sha256 |
|---|---|
| evidence branch `compute-20261214-10-fixture-identity` | `85c665d905bee8cf4f5e9d20253bb7701bd08d85` |
| `CAPTURE.md` | `cd385d10492b324f9310b95bb81372ce4519bd7b13c5bfdd22bc038ebbe5293d` |
| `REVIEW.md` | `45b52467d6e4fe486c4bff825fb6d65cba73188b315d3f88d46b2dac6f428f91` |
| evidence `SHA256SUMS` | `44b6e99279f4b891a21b98404fc8ec0fd43f40c91e71e32536e6412569a3eb4e` |
| `diag-summary.json` | `a52da04185279f6a1736847005f5abf99815b9e1b576c6f393e6823dd7e6d641` |
| `proposer-release.json` | `9edf36727bcf62248c17e3bf993318907f9617b3f1544c327df36160f4a5d991` |
| `journal-reconciliation.json` | `0a7e4e1f733ea933a9cf38bb7947aa4d6ccbeeed3123f7dad71dea6b9c1e8c72` |
| launch-03 `STOP.json` / sealed `SHA256SUMS` | `6c86e2f7…` / `19b6a505…` |
| focused `feature_bytes.json` | `78da2950…` (matches `matched-suite.json`) |
| runtime-03 / launch-03 / prior-attempts-v3 | `9b02cf10…` / `815c0734…` / `fa957de4…` |
| real fixture four | `e5839b7b…`, `57417df4…`, `029f4bac…`, `c59ee40a…` |
| focused evidence four | `3c0a1561…`, `c8b894bc…`, `b35a57b9…`, `691b4e20…` |
| proposer held time | `14,049.0 s = 3.9025 GPU-h` (start `20:44:44Z`, end `00:38:53Z`) |

## Decided alone

Released the proposer by SIGTERM rather than waiting for the lapsed attestation; wrote the
release record and terminal journal overlays; chose the two-interpreter parameter matrix and the
fixed fixtures; did not run the full `r1/tests` suite (no repository code changed) and did not
regenerate any receipt or edit any pinned file.

## Idle, running elsewhere and blocked

- **Idle:** TASL-2 (GPU 394 MiB, no compute apps, all five leases free; only the
  `d3c-smoke-20261213b` staging tmux remains, not a job); TASL-7 (no tmux, GPU 48 MiB);
  deepthought (TITAN X free, load 0.92); deepthought2; Ada (4 cards free, 4 with foreign
  ~12.5–13.7 GiB; no Paper B process).
- **Running elsewhere:** only HTCondor `friemer` 760341 (Paper A), not touched; no `dwong` job.
- **Blocked:** `compute/20261213-13` waits on Local's production scheduler integration (Local
  -18 STOP), the frozen pilot seed map and the declaration; its P1 Ada reservation is not taken.
- **Next:** coordinator + D.3c reviewer choose the fix (recommended: separate `launch_fixture`
  evidence computed through `build_online_t1_from_record` with runtime constants/A5, then the
  driver compares that; requires a new launch commit/addendum and review). No attempt 4, no
  `launch-04`, no resume of `launch-03`. Any later attempt re-attests a fresh proposer server.
