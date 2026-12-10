# Step5 blinded dev score — development readout (20261210b)

**Task.** `compute/20261209-01` — Step5 blinded dev test, `score` once after the accepted `FREEZE.json`.

**Base.** `origin/main` `b6a7e4613e9262f294cac0a39e0d490e1f6ab520`; queue `origin/coord/coordinator` `d80eb26bb` ("Step5 FREEZE accepted, score carded").

**Producer.** Clean detached worktree `/work/dwong/step5_score_20261210a/code` at `7d77b4de3410daa6b5658b3b0f36f4c6783ea5e6`; `git status` empty; `PYTHONPATH` = that tree; interpreter `/ceph/dwong/r1_prepare_20261025/venv/bin/python3` (Python 3.13.15).

**Freeze.** `5cdb43dc53fe7fe81ef0cc666f335e41e2f9d7ba79a6b73871a4610e8221f395`, accepted in review `d4c38f27`; `targets_read: false` at freeze.

**Run.** tmux `step5-score-20261210b` (pane pid 3884172), `2026-12-09T23:41:53Z` → `23:41:57Z`, `SCORE_EXIT=0`; one successful score invocation, with the earlier authority-path failure disclosed below.

**Private score.** Host-only `/work/dwong/step5_20261209/step5-score-private-20261210b.json`; sha256 `db41bfa15f74521434f16792676ab47364bd4b2663909b06b7ace47e23a838ab` (not committed).

**Public score.** `step5-score-public-20261210b.json`; sha256 `7411ced84ba2d349f0815c7deadb7beb040011c4382160190c9ce5fd21fbe9c5`.

**`scored` line.**

```json
{"pair_denominators": {"full_181": {"reference_kev-4b_vs_train_mean": 181, "step5_vs_kev-4b": 174, "step5_vs_train_mean": 174}, "qwen4_124": {"step5_vs_kev-4b": 119, "step5_vs_qwen4": 119, "step5_vs_train_mean": 119}}, "private_sha256": "db41bfa15f74521434f16792676ab47364bd4b2663909b06b7ace47e23a838ab", "public_sha256": "7411ced84ba2d349f0815c7deadb7beb040011c4382160190c9ce5fd21fbe9c5", "qwen4_roster_rows": 124, "reference_check": {"abs_diff": 3.952249859081984e-07, "contrast": "kev-4b minus train_mean", "expected_pooled_rps": 0.002732, "observed_pooled_rps": 0.002731604775014092, "ok": true}, "scored": true, "step5_valid": 174}
```

**Result.** `reference_check.ok: true` (Kev-4B minus train mean pooled RPS `0.002731604775014092` vs expected `0.002732`, abs diff `3.952249859081984e-07`); Step5 valid `174` of `181`; Qwen4 roster `124`; no test or evaluation rows read (`test_or_evaluation_rows_read: 0`).

## RPS readout (public, aggregate only)

Estimate and interval are for the difference (left minus right); the left and right pooled RPS are shown for context.

| Scope / contrast | Metric | Rows | Left RPS | Right RPS | Difference | 95 % CI |
|---|---|---:|---:|---:|---:|---:|
| **full_181** | | | | | | |
| `reference_kev-4b_vs_train_mean` | pooled | 181 | 0.024069 | 0.021338 | 0.002732 | [0.000179, 0.005268] |
| `reference_kev-4b_vs_train_mean` | equal_task | 181 | 0.021645 | 0.019757 | 0.001889 | [-0.000564, 0.004059] |
| `step5_vs_kev-4b` | pooled | 174 | 0.030406 | 0.024497 | 0.005909 | [0.001177, 0.011206] |
| `step5_vs_kev-4b` | equal_task | 174 | 0.028592 | 0.022367 | 0.006225 | [0.002317, 0.011136] |
| `step5_vs_train_mean` | pooled | 174 | 0.030406 | 0.021985 | 0.008421 | [0.004893, 0.012344] |
| `step5_vs_train_mean` | equal_task | 174 | 0.028592 | 0.021032 | 0.007560 | [0.004306, 0.011443] |
| **qwen4_124** | | | | | | |
| `step5_vs_kev-4b` | pooled | 119 | 0.031056 | 0.029071 | 0.001985 | [-0.002562, 0.006857] |
| `step5_vs_kev-4b` | equal_task | 119 | 0.029040 | 0.025451 | 0.003589 | [-0.000444, 0.008859] |
| `step5_vs_qwen4` | pooled | 119 | 0.031056 | 0.028792 | 0.002264 | [0.000622, 0.004055] |
| `step5_vs_qwen4` | equal_task | 119 | 0.029040 | 0.026523 | 0.002516 | [0.000855, 0.004403] |
| `step5_vs_train_mean` | pooled | 119 | 0.031056 | 0.023815 | 0.007241 | [0.004821, 0.009522] |
| `step5_vs_train_mean` | equal_task | 119 | 0.029040 | 0.021870 | 0.007169 | [0.003896, 0.009809] |

## Decision readout (public allowlist)

| Scope / contrast | Rows | Pooled net utility | 95 % CI | xor actual-keep support | derived support | Run flips | Keep flips (both run) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `full_181/reference_kev-4b_vs_train_mean` | 181 | suppressed | — | — | — | 23 | 24 |
| `full_181/step5_vs_kev-4b` | 174 | 0.016543 | [-0.048212, 0.094060] | 21 | 24 | 74 | 6 |
| `full_181/step5_vs_train_mean` | 174 | -0.019004 | [-0.047815, 0.006010] | 35 | 24 | 76 | 16 |
| `qwen4_124/step5_vs_kev-4b` | 119 | suppressed | — | — | — | 49 | 3 |
| `qwen4_124/step5_vs_qwen4` | 119 | suppressed | — | — | — | 45 | 3 |
| `qwen4_124/step5_vs_train_mean` | 119 | suppressed | — | — | — | 50 | 13 |

## Coverage

| Arm | Valid | Invalid / missing | By task |
|---|---:|---|---|
| `kev-4b` | 181 | `{"missing": 0}` | `{"digits_mlp": 19, "openml_breast_w": 16, "openml_climate": 29, "openml_credit_approval": 29, "openml_ionosphere": 23, "openml_sonar": 27, "tabular_mlp": 38}` |
| `qwen4` | 124 | `{"invalid_output": 56, "missing": 0, "truncated": 1}` | `{"digits_mlp": 13, "openml_breast_w": 7, "openml_climate": 16, "openml_credit_approval": 21, "openml_ionosphere": 15, "openml_sonar": 21, "tabular_mlp": 31}` |
| `step5` | 174 | `{"invalid_output": 7, "missing": 0}` | `{"digits_mlp": 15, "openml_breast_w": 16, "openml_climate": 28, "openml_credit_approval": 29, "openml_ionosphere": 23, "openml_sonar": 25, "tabular_mlp": 38}` |
| `train_mean` | 181 | `{}` | `{"digits_mlp": 19, "openml_breast_w": 16, "openml_climate": 29, "openml_credit_approval": 29, "openml_ionosphere": 23, "openml_sonar": 27, "tabular_mlp": 38}` |

## Checks and disclosures

- The saved public summary passes `_assert_publication_guard`; it is aggregate only (`privacy: aggregate only; no proposal IDs, search-start IDs, prompts, predictions or label vectors`).
- Inputs: roster `dd10715a…`, dev inputs `6e9f4355…`, dev IDs `105473b7…`, Qwen4-124 IDs `993b17e5…`, prompt serialization `f8958d67…`, predictions `04b7a5dc…`, failures `fe4b3d4a…`. `code_hashes()` equals the freeze `code` block.
- Cost of the production infer/freeze remains CNY `1.340184` of the CNY 30 cap; `score` made no paid request. Dev tokens `138,947` prompt / `18,197` completion / `157,144` total; smoke `305` / `74` / `379`.
- **C2:** whether `completion_tokens` includes reasoning tokens is **unknown through the relay**; the freeze records no reasoning-token split.
- **Attempt `a` (disclosed):** attempt a loaded and hash-verified the roster train/dev target files, then stopped at the D8 check in `release.open_partition` before opening the Sweep 2 label partition; nothing was computed, displayed or written. A full clean worktree at the same `7d77b4de` was created for attempt `b`; `D8_CONFIRMATION_OK` and `CODE_HASHES_EQUAL True` were checked before the successful run. Attempt `a` produced no score and is not a second read. Its stderr is committed as `score-20261210a.stderr.txt` (sha256 `085e0e787e2f0a2f10f338077f2824afb6c8ff9f32513b5a4da30b84103da666`).
- No row-level values, prompts, proposal IDs or label vectors are in this record.

## Review and next

**Review status:** pending an independent review of this score record; no verdict is claimed here. The accepted freeze review is `d4c38f27` (`ACCEPTED WITH CONDITIONS @ 3447f499`).
**Next:** coordinator routes the score record for review; the public JSON is the only score artefact for relay. Do not rerun `score` and do not change prompt/model/decoding/roster/predictions after scores are visible (protocol §5).

