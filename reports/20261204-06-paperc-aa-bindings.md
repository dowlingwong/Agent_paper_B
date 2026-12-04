# local/20261204-02 — Paper C digits A/A adapter and exact unsigned bindings

**for: coordinator**

- **Task and base.** `local/20261204-02` at published `055d2601e0945ed3bc337d32212c4d6821045825`, coordinator queue `9ba7dd8546ec5637ffbbb32803c85be900113648`. Supersedes the preparation STOP in `local/20261203-04` for fresh references only. The a01–a03 relevance attempts are separate and unmodified.
- **Delivery.** `local-20261204-02-paperc-aa-bindings` @ `abf2b8de21bd829d605d45ba468dd016621ed55b`. Code `075af61f0e2732e4773144df5d065dcfc0a4177f`, spec and tested candidate tree `7840e31c04afe31b303316618bff585fef008558`. Fixed 12 reference roots, at most 12 continuations, 960 calls/252 CPU executions for reference and 960/240 for continuation, deferred on insufficient references. The live E2 capture, already-charged first action, and D26/prompt, binary64 metric, budget and terminal parity checks run with the pinned harness. Attempt `20261204T0000Z-aa01` is reserved in the proposal and unsubmitted. [Branch](https://github.com/dowlingwong/Agent_paper_B/tree/abf2b8de21bd829d605d45ba468dd016621ed55b)
- **Tests.** Full `r1/tests` at base and candidate each returned 5,078 passed, 209 failed, 3 errors, 164 skipped and 71 subtests passed. All 212 failure/error IDs matched. Zero new failures. Pinned a3fedbbd E2 fixtures 94 passed, one skipped (optional OpenAI dependency unavailable). Additional inert probes verified preflight no-write/no-dispatch, occupied path refusal, fidelity versus resource STOP dispositions and partial charge sealing. Exact unsigned spec binding and `git diff --check` passed. Full-suite runs used the same CPython 3.12.8 environment without LightGBM, separate fresh TMPDIRs, one after the other.
- **Review.** Independent tier E **ACCEPTED** at `7840e31c` for the desk implementation and inert preflight route. The recheck closed the initial four blockers. The first reported step for a cross-stream mismatch can be a later observation than the underlying divergence. This acceptance does not cover the host preflight result or a signed launch. [Review](https://github.com/dowlingwong/Agent_paper_B/blob/abf2b8de21bd829d605d45ba468dd016621ed55b/docs/r1/reviews/PAPERC_DIGITS_E2_AA_BINDINGS_REVIEW_20261204.md)
- **Next.** Coordinator cards Compute for the Paper B-safe window and the bound inert preflight. Use the clean code checkout, with the exact spec bytes copied out from the later spec commit. After accepted preflight, Local renders the exact launch note for the author's signature and the coordinator publishes the launch row. No collection or remote submission occurred.

```bash
PYTHONPATH="$PAPER:$PAPER/paperC/src" "$PY" -B -m paperc.e2_aa_run \
  --paper "$PAPER" --preflight "$AA_SPEC"
```

`PAPER` is the clean detached code checkout at `075af61f0e2732e4773144df5d065dcfc0a4177f`. `AA_SPEC` is the external path of `docs/r1/proposals/PAPERC_DIGITS_E2_AA_SPEC_DRAFT_20261204.json` from `7840e31c04afe31b303316618bff585fef008558`. Compute checks the resource window and admissible host identity first. The inert preflight creates no attempt roots and dispatches no work.

| Binding | SHA-256 |
| --- | --- |
| Unsigned spec | `b6985e0db0810c2d53983956ebd48c4feebcd8665a351cdd483d23437b6dd687` |
| Seed manifest | `1a1ba7d4002fbbd78a1c34b5a099c1b620e1167b61350e219a2a7278a883ba69` |
| Ordered D26 key vector | `0be88c7e86075fba47efba84edc1f6a6e9f4de4d50970e65d5f9d9db77759026` |
| Snapshot adapter | `4b418c9cb547ed436d3c7084fafa53ec9e16e8f3daa639bc8c60d8efd4ccf375` |
| Bound runner | `40e8f2afede888687b2d32effd8e6e684bf00926ba881297ad1badc37ba3d401` |
| Independent review trail | `d4d4f74c6e089d049714825ef273e72bba88033314eda921b449c7034a23b622` |
| Local full-suite base log | `1154bd42d2c5580ecb4ca37ad52a5987335d4fcd497982ef2b36d45e7f276feb` |
| Local full-suite candidate log | `b3c8ac67e14e4f426cd198f1cd539b58824d402b49105ff4437503ba79216484` |

**Decided alone.** Used isolated Git metadata and kept all 16 pre-existing worktree changes. Reused the published a03 durable route and charge guards, with separate journals and a fresh root namespace. Used NumPy 2.4.4 in an isolated Mac test target for deterministic draws without changing the existing environment.

## Round close

- Local queue `9ba7dd8546ec5637ffbbb32803c85be900113648` and Compute checkpoint `e0c8d841378aad8ebc61f9b89f4a8ea4b9a42e42` contained no other runnable Local card or inbound handoff. No active Paper B/C compute job was listed. D.3a audit watcher PID `2462496` on deepthought was idle with its GO file absent. A03 (`20261201T1430Z-a03`, journal key `e2-a03-runner-20261203`) completed and remains sealed.
- Paper B T1 is waiting on independent C15 coverage acceptance at corrected execution tip `4b0994d6da5129e97bdeb6b055e84572fad48003`, the frozen tails bytes, the scoped sealed-reader disposition and signed `R1-T1-LABELS-UNSEAL`. The reviewed release receipt unlocks P.4 phase 2 and A3/A5. D.3b still needs arms freeze and its same-job smoke. D.3c and HPO-REF have their own launch prerequisites. Rows-(g) repeat-list implementation awaits author disposition.
- Houseprice is closed. `local/20261126-01` and `local/20261127-27` were published, and Compute consumed the exact handoff. `tasl2-cpuset-mlgym_houseprice-20261128` passed on three separate sealed CPU 0–7 attempts under the reviewed timing and determinism checks. [Exact handoff](20261127-27-houseprice-two-attempts.md)

- Compute report 37 supersedes the earlier C15 coverage review target in the Local T1 handoff. The new tip adds the two logs already listed in the unchanged manifest. Local independently verified both SHA-256 manifests from an archive of the corrected tip. [Compute report 37](https://github.com/dowlingwong/Agent_paper_B/blob/e0c8d841378aad8ebc61f9b89f4a8ea4b9a42e42/reports/20261204-37-round.md)
