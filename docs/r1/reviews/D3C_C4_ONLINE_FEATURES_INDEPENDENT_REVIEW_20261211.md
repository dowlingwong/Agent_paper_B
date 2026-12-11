# Independent tier-E review — D.3c C4 online T1 features

## Target and scope

- Task: `local/20261210-05`, unit **C4 (online T1 featurizer)**.
- C4 branch base: `e2fceb08d605fb26fbab086b166c4923242f11d3`.
- Published main merged into the C4 branch by `36fed00ac`: `1aa8a6a7c05096ba8410159537dc5dfc22b84ace`.
- Exact reviewed candidate tip: `6210b29a261a793b731bc7a079ffd044fedaec33`.
- Review branch: `review-20261211-d3c-c4-featurizer`.
- C4 patch versus merged published main `1aa8a6a7c`: exactly
  `r1/c3/d3c_features.py`, `r1/tests/test_d3c_c4_features.py`, and
  `sweep2/t1_tasl/g5_features.py`.

The raw `e2fceb08..6210b29a2` tree delta also contains the already-reviewed A4
changes brought in by the published-main merge (three A4 documents,
`a4_freeze.py`, `a4_run.py`, and their two tests). Those changes are not authored
by C4. The C4-authored delta against `1aa8a6a7c` is the three-file patch above.
`r1/c3/prior_model.py` and `r1/c3/d3_sidecar.py` are byte-identical to the C4
branch base; `serialize.py`, `serialize_t1.py`, `train/types.py`, and
`g5_assemble.py` are also unchanged from base.

The reviewer did not write or edit candidate code, did not run pytest or any
full suite, and did not open credentials, sealed data, labels, or evaluation
data. Review consisted of static source/diff inspection, scope and frozen-file
checks, `git diff --check`, and assessment of the coordinator-supplied matched
test evidence.

## Authority and scientific scope

The governing C4 requirement is the scoping memo's online T1 featurizer unit:
build the frozen `g5_t1_features/1` fields and `trackp_prompt_t1/1` prompt from
the live ledger prefix at E1 and require identity against offline table bytes.
The accepted D.3c draft supplies the 80-manager-call feature horizon and the
offline/live byte-identity requirement; the accepted smoke specification names
calls 20, 21, 79, and 80 and requires identity of features, excerpt, model input,
and cache key.

The supplied draft's front matter remains `approved: false` / `frozen: false`,
and the coordinator confirms that the mapping still awaits the pre-smoke
approval described by the draft. The final candidate docstrings correctly say
“accepted D.3c draft,” not “signed.” The implementation uses the draft's
mapping directly: `budget_frac_left = 1 - prior_calls / 80` and
`budget_index = current_call_index`. It introduces no new evidence rule.

## Findings and disposition

1. **Blocking: none. Major: none. Minor: none.**
2. **E1 information boundary — accepted.** `build_online_t1` requires the
   finalized prefix to contain exactly steps `0..step-1`. Features and history
   read only that prefix plus the current pre-execution diff, candidate
   provenance, and diff status. `validate_prefix` and `featurize_next` do not
   accept a current or later ledger entry. No current decision, outcome,
   metric, or `best_after` is read on the feature/prompt path.
3. **80-call online/offline identity — accepted.** Features, prompt rendering,
   and cache-key binding all use `D3C_CALL_CAP = 80`. The parametrized identity
   test covers calls 20, 21, 79, and 80 and checks feature values/hash/bytes,
   rendered prompt text, prompt meta, model-request bytes, and cache key. The
   expected strict feature bytes are constructed independently with sorted
   strict JSON and NaN-to-null conversion, matching the amended table format.
4. **History and controlled skips — accepted.** `TABLED` is the frozen G.5
   tabled-decision tuple. Kept/discarded deltas use the same sign and
   `best_before` rule as `g5_assemble.node_rows`; divergent rows use the strict
   `"-Infinity"` sentinel; native not-run rows map to zero delta. Controlled
   `rule_noop` / `rule_duplicate` E1 skips project to `not_run_inert` /
   `not_run_duplicate`, while prior-value skips remain omitted. A synthetic
   two-wave test calls the actual `g5_assemble.node_rows`, normalizes controlled
   skips to G.5 not-run records, and compares actual table history, features,
   strict feature bytes, prompt text/meta, model bytes, and cache key with the
   online result. It includes an omitted prior-value skip.
5. **Fail-closed status and D9 checks — accepted.** A candidate with missing or
   unknown current status is refused. Applied, inert, duplicate, and refused
   statuses are checked against the D9 code-state fields; duplicate requires
   `active_seen_before = 1` and `active_equals_incumbent = 0`, so a duplicate of
   the incumbent cannot bypass the offline D9 rule. Baseline, prior executed,
   prior not-run, and controlled-skip candidate rows require non-empty text
   normalized/raw states and finite raw-state features. Effective tabled rows
   must have a candidate and must satisfy the node_rows D9 relations. Prior
   `diff_application` objects require a known status and object provenance,
   including when run records are present. Prefix validation runs before the
   no-candidate return, so malformed prior records cannot hide behind a current
   refusal.
6. **Frozen sidecar contract — accepted.** `_sidecar_request_bytes` reproduces
   the frozen `d3_sidecar._body` serializer, including sorted keys,
   `default=str`, optional `edit`, and the T1 `prompt` object. The test compares
   the local serializer directly with the frozen helper. `prior_model.py` and
   `d3_sidecar.py` remain byte-identical to base.
7. **Tests — accepted.** The C4 tests are synthetic and use fake ledgers,
   tokenizers, states, metrics, and values; no test opens real evidence.
   Coverage includes the declared horizon calls, no-current/no-later outcome
   invariance, actual node_rows parity, controlled skips, malformed prefixes,
   missing/non-text states, D9 flag mismatches, duplicate-of-incumbent cases,
   malformed application/provenance records, serializer bytes, and cache-key
   sensitivity. No existing test assertion was weakened; the only test-file
   change is the new C4 test module.
8. **Review-iteration findings — closed.** Earlier tips in this review were
   rejected for fail-open `diff_status=None`, incomplete prior raw-state
   validation, a circular offline history oracle, missing independent strict
   feature-byte evidence, duplicate-of-incumbent D9 mismatch, and malformed
   prior application/provenance handling. All are corrected in the exact tip
   reviewed here and have refusal or identity regressions.

This verdict accepts the C4 code delta only. It does not authorize a D.3c run,
smoke execution, evidence release, or signature of the pre-declaration.

## Test evidence

The reviewer did not execute these tests. Counts and log digests below are the
coordinator-supplied matched results for the exact reviewed tip.

| Evidence | Result |
| --- | --- |
| Focused C4 | **18 passed** |
| Related set, base | **57 passed, 1 skipped, 9 failed** |
| Related set, tip | **75 passed, 1 skipped, 9 failed** |
| Related FAILED IDs | Same **9** IDs; **0 new**, **0 missing** |
| Full base suite | **172 failed, 5320 passed, 182 skipped, 2 warnings, 27 errors** in **778.32 s** |
| Full tip suite | **172 failed, 5340 passed, 182 skipped, 2 warnings, 27 errors** in **768.56 s** |
| Full FAILED/ERROR IDs | **199 base**, **199 tip**; **0 new**, **0 missing** |

The full tip has 20 more passes than the raw base. Because the full tip tree
also contains the merged published-main A4 changes, that raw pass delta is not
attributed solely to C4; the focused/related comparison isolates the C4 test
increase.

| Coordinator-supplied artifact | SHA-256 |
| --- | --- |
| Base full-suite log | `4a1c7e9815fe939eeac7bcadbb6c71e2d87991f277a5ca035929c31acbe67698` |
| Tip full-suite log | `1fae8c54e8d0c599ba7aab516eebb1fedf42a8fc2d3dae62c732468d14925b4f` |
| FAILED/ERROR comparison JSON | `6c0b48e7a6e34af7e58bf75e0cd25b726ea7a8597d5632929d2a005cb87f9dc3` |

## Required hashes

### Commits and patch

- Base: `e2fceb08d605fb26fbab086b166c4923242f11d3`
- Merged published main: `1aa8a6a7c05096ba8410159537dc5dfc22b84ace`
- Exact reviewed tip: `6210b29a261a793b731bc7a079ffd044fedaec33`
- C4 patch (`git diff --binary 1aa8a6a7c..6210b29a2`) SHA-256:
  `aef1cbb3eee96f1f463c100e5840f176bebe174e46dff511c63613548845ef7e`

### Candidate and frozen files at the reviewed tip

| Path | SHA-256 |
| --- | --- |
| `r1/c3/d3c_features.py` | `4a296bf35c1985021e1c9ca9a5043c75ad54cfc918b6be6cf5c2811862be729e` |
| `r1/tests/test_d3c_c4_features.py` | `3fdbba0b7499ffc498769d4a8ca500904f283db5368191e69148579a301660d6` |
| `sweep2/t1_tasl/g5_features.py` | `2f0b609ba677f9c5a916126469f12a693773257baf8415d2ff5d3387dd97f35b` |
| `r1/c3/prior_model.py` (frozen; unchanged from base) | `4418c08343f573262c052876af62c23a4fdb6d1638e93ae33fd0435d07c01fc9` |
| `r1/c3/d3_sidecar.py` (frozen; unchanged from base) | `dd35e2e687927d36253635bdfb17f0fc028c96ab7caacb78d48d2eb256ce813e` |

Frozen Git blob IDs, identical at base and tip:

- `r1/c3/prior_model.py`: `34c429c28e7ca1a0786ff2db3d54b9ba94997cbc`
- `r1/c3/d3_sidecar.py`: `113638f075303ee5b7398405fb9164ff40b1f8b0`

## Structured binding

```json
{
  "schema": "r1_d3c_c4_independent_review_binding/v1",
  "verdict": "ACCEPTED",
  "task": "local/20261210-05",
  "unit": "C4",
  "code_commit": "6210b29a261a793b731bc7a079ffd044fedaec33",
  "base_commit": "e2fceb08d605fb26fbab086b166c4923242f11d3",
  "merged_published_main": "1aa8a6a7c05096ba8410159537dc5dfc22b84ace",
  "review_branch": "review-20261211-d3c-c4-featurizer",
  "c4_patch_sha256": "aef1cbb3eee96f1f463c100e5840f176bebe174e46dff511c63613548845ef7e",
  "files": {
    "r1/c3/d3c_features.py": "4a296bf35c1985021e1c9ca9a5043c75ad54cfc918b6be6cf5c2811862be729e",
    "r1/tests/test_d3c_c4_features.py": "3fdbba0b7499ffc498769d4a8ca500904f283db5368191e69148579a301660d6",
    "sweep2/t1_tasl/g5_features.py": "2f0b609ba677f9c5a916126469f12a693773257baf8415d2ff5d3387dd97f35b",
    "r1/c3/prior_model.py": "4418c08343f573262c052876af62c23a4fdb6d1638e93ae33fd0435d07c01fc9",
    "r1/c3/d3_sidecar.py": "dd35e2e687927d36253635bdfb17f0fc028c96ab7caacb78d48d2eb256ce813e"
  },
  "test_evidence": {
    "focused_c4": "18 passed",
    "related_base": "57 passed, 1 skipped, 9 failed",
    "related_tip": "75 passed, 1 skipped, 9 failed",
    "related_failed_ids": {"base": 9, "tip": 9, "new": 0, "missing": 0},
    "full_base": "172 failed, 5320 passed, 182 skipped, 2 warnings, 27 errors",
    "full_tip": "172 failed, 5340 passed, 182 skipped, 2 warnings, 27 errors",
    "full_failure_error_ids": {"base": 199, "tip": 199, "new": 0, "missing": 0},
    "base_full_log_sha256": "4a1c7e9815fe939eeac7bcadbb6c71e2d87991f277a5ca035929c31acbe67698",
    "tip_full_log_sha256": "1fae8c54e8d0c599ba7aab516eebb1fedf42a8fc2d3dae62c732468d14925b4f",
    "comparison_sha256": "6c0b48e7a6e34af7e58bf75e0cd25b726ea7a8597d5632929d2a005cb87f9dc3"
  }
}
```

FINAL VERDICT: ACCEPTED
