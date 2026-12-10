# Independent tier-E re-review — A4 runner n1 measurement step

## Target and scope

- Candidate branch: `local-20261210-01-a4-runner-final`
- Exact reviewed tip: `0c945b3a2d73e02381900cda3b90648885104472`
- Base: `origin/main` `136976010589d2005829c740a9dbfc9149bbd21e`
- Review branch: `review-20261210-01-a4-runner-final-n1`
- Scope: coordinator n1 (`measure`) and the prior accepted runner/checker contract.

The reviewer read the updated task card, the complete post-`c33271d9a` delta, the authorization draft and dry-run handoff. No pytest or other test suite was run by the reviewer. Root supplied the focused result at this exact tip: **81 passed, 7 skipped**; the matched full-suite result is reported separately.

## Findings and disposition

- **n1 closed.** `_GPUMemorySampler` samples per-PID used memory on the leased GPU during model load and three fixed synthetic prompts at the signed cap. `_measurement_identity` verifies full argv, model/server/template digests, `/props`, `/v1/models`, RTX 6000 Ada identity, server `CUDA_VISIBLE_DEVICES`, exactly one all-card PID row on the leased UUID, and listener PID. The emitted `r1_c3_a4_preflight_measurement/v1` receipt is validated with the measured `max(34 GiB, peak + 4 GiB)` floor, and the handoff text matches.
- **Prior blockers remain closed.** Full model/host/port argv binding, artifact-pin verification in replay/score/checker, and review-only supersession commits are unchanged.
- **S3/signatures remain intact.** Runner `release.py` is `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993`; the signed amendment is unchanged at `139339a65afb5b760ee32e4f8bfaf8ede5a5a79fa101d7123cd7ef47839617f9`; the authorization draft remains `approved: false`.
- **Minor, non-blocking:** `FakeCommands` retains a dead `ps` branch referencing the removed `rss_kib` attribute. No current test path reaches it; it is disclosed and left unchanged to preserve the reviewed tip.

No remaining blocking or major findings. This accepts the runner/checker code only, not the A4 run authorization or any test/evaluation release.

```json
{
 "schema": "r1_c3_independent_review_binding/v1",
 "verdict": "ACCEPTED",
 "code_commit": "0c945b3a2d73e02381900cda3b90648885104472",
 "code_sha256": "9187fdb7e4f3e3ca6da39d28a82dfa2bf1fa01ee45b9975d53d37b49bd3606f6"
}
```

FINAL VERDICT: ACCEPTED @ 0c945b3a2d73e02381900cda3b90648885104472
