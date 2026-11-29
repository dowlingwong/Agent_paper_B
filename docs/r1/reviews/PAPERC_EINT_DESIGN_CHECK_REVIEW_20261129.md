# Independent tier-E review of the E-INT design check

**Verdict: ACCEPTED.** Task `local/20261129-16`. Reviewed candidate
`8f55005bc71051d1f84b3a06df9705047e95ff59` against published base
`76f7d6055d4486c508dd6fe1e8d8dd135d088bef`. Independent Codex reviewer
`eint_review`. Scope is the desk analysis, measurement brief, and unsigned draft.

- The scoring code sums FP32 next-token cross-entropy with padding masked and divides by
  the same 65,536 development validation targets. It reports nats per target. I checked
  the three endpoint receipts and their spec hashes and update ledgers. The two one-update
  results match at 159.71804189682007. The 128-update baseline is 20.38709370791912. The
  matched seed, model weights, binds, optimizer, data order and validation rule support the
  139.33094818890095-nat endpoint decrease. The ledgers show target counts only and support
  no claim about the intermediate trajectory. The uniform reference is ln(8192) = 9.0109
  nats. The proposed tied-output explanation is appropriately presented as a hypothesis.
- The published final receipts support the within-seed ranges and identical reserved
  peaks of 3,296,722,944 bytes for B and A+B at context 2048. The cap selection rule
  uses integer 64 MiB increments and enforces margin from both bounding peaks. The
  fallback example is 3,489,660,928 bytes (3,328 MiB), with the prior B peak at 94.47%
  of that example cap. The published peak supplies an illustration. Live measurements
  and the capped confirmations determine whether a setting meets the criterion. The
  proposed context values fit the model's 2,048-entry position table, and each
  8,192-target update needs at least four rows at every proposed context.
- The 16 two-update trials and up to four confirmations are bounded desk-to-Compute
  handoff work under the signed design-check row. The staging receipt, same-card
  comparison, lease, observed peak and measurement hashes can be checked independently.
  The new 12-attempt census has its own unsigned provisional note and stays behind the
  measurement receipt, the reviewed code/spec binding, and the author's separate approval.

`git diff --check` passed. This candidate adds two Markdown files. No CUDA job, model
execution, full code suite or sealed partition was needed for this review.
