# Paper C digits E2 paired-fork feasibility launch authorization

```text
stage: paperc_digits_e2_paired_fork
task: local/20261205-04
approved: true
signed_by: author, 6 Dec 2026, in the coordinator session: "签 Paper C 配对分叉启动说明"
attempt_id: 20261205T0000Z-fork01
paper_commit: d5892031942b29b5b36e84011f6f3b2b29152466
harness_commit: a3fedbbd44309b3fdf99d853ad841b9ec2c299e2
spec_path: docs/r1/proposals/PAPERC_DIGITS_E2_FORK_SPEC_20261205.json
spec_sha256: ec2fb159a5ce877e6c3c83be0636d6d65520b3ecb6e88eb2b15177826fe95026
seed_manifest_sha256: 055a64c8f5498fb1298d0ef11809aa9fc947cf3a876754a43648623b455e2d5d
review_path: docs/r1/reviews/PAPERC_DIGITS_E2_FORK_BINDING_REVIEW_20261205.md
review_sha256: a8e9ba63fb64be04e6cb9c1349066dda0ab6f6eb49919927f472f9280c97ee64
preflight_path: docs/r1/reports/paperc_digits_e2_fork_20261205/PREFLIGHT.md
preflight_sha256: 7eba35287bd5d2fc090364fff237e57c80a757e7970a69bff08491f27d6e4031
manager_calls_total: 9600
cpu_executions_total: 4344
```

This launch package implements option A of the [paired-fork decision](../../../paperC/docs/PAPERC_DIGITS_E2_PAIRED_FORK_DECISION_DRAFT_20261205.md)
under R1-PAPERC-E2-FORK-A and the [reviewed stage design](../../../paperC/docs/PAPERC_DIGITS_E2_STAGE_DRAFT_20261201.md).
The [exact spec](../proposals/PAPERC_DIGITS_E2_FORK_SPEC_20261205.json) and
[expanded seed manifest](../../../paperC/seeds/digits_e2_fork_manifest_20261205.json)
bind development feasibility on `digits_mlp` at E2 with `h = 0`. The stage
reports coverage, cost and precision for later design. It does not use a03
or A/A trajectories as fork data or release a Q1, RL go/no-go, or test analysis.

## Reference, selection and forks

Run the 24 guarded fresh starts at seeds 54072 through 54095. Use the
fixed proposer and E2 Bayes keep rule from the A/A reference, including its
one measured start, call-free E2 controller and debited pre-decision
snapshots. The manifest checks the full D.26 trial/revision namespace against
declared D.3 uses, all registered numeric blocks, a03 and the A/A. Prospective
Q1 roots and audit reservations remain unused. Each campaign namespace
variant is determined by collision checks before collection.

Seal the complete reference roster and all eligible trial indices before
dispatching a fork. Select up to 24 distinct eligible roots without
replacement and one eligible trial uniformly per selected root with NumPy
2.4.4 PCG64 and key 60112. Log and replay each exact rational propensity
`min(24,M)/(M*m_i)` and its inverse. Record any shortfall, with no substitution.
A point is eligible only when the guarded configuration comparison has an
applied E2 forecast, a valid, novel candidate and both legal actions. Final
budget decisions remain eligible. Report the logged behavior propensity
separately from the forced interventions.

For each selected point restore both actions from the identical captured
prefix and counters. The forced action adds zero calls and zero candidate
executions. Continue with the N0/default execute-all controller and
`default/v1` raw keep rule. Both arms within each of two replicates share
the manifest's proposer and training streams and retain the reference split.
N0 compares suffix scores with the inherited incumbent on that same split.
Suffix candidates use the replicate training seed. The inherited incumbent
and captured candidate were trained at the reference root seed. The two
replicates use distinct precomputed streams starting at the saved trial and
revision position. Preserve both suffix histories, any cursor divergence
and all zero-suffix pairs.

At each replicate apply the same ten fresh joint validation seeds in manifest
order to both terminal configurations and the captured candidate and incumbent.
Reuse a measurement only for identical config bytes under the same ordered
keys. Require complete identity, seed and propensity joins before computing
`q = Y_keep - Y_discard`, audited candidate-minus-incumbent increment, and
`d` as their difference. Report inverse selection weights, between-root
sample variance of replicate means, mean within-fork replicate variance,
and the within-stratum coverage and termination reasons. Report suffix
failed-invalid rates by category, repeated-bad proposal rates and scope
rejections per branch and node, using suffix trial counts as denominators.
Those diagnostics are descriptive.

## Charges and STOPs

| Ceiling | Manager calls | CPU executions |
|---|---:|---:|
| 24 references, including measured starts | 1,920 | 504 |
| At most 24 forks, two actions and two replicates, with all audits | 7,680 | 3,840 |
| Aggregate | 9,600 | 4,344 |

The per-root envelope is 80 manager calls and 20 candidate executions.
Restores inherit the remaining amounts. The runner reserves the charge
durably before dispatch, including each revision and parse failure. The
proposer route uses one transport attempt per charged call. There are no
charged retries or resumed attempts in this package. Budget exhaustion is
termination. Any other interruption, unmatched peer, unrecoverable audit,
nonzero missing pair count or branch truncation imbalance in an occupied
stratum suspends pooled contrasts. Preserve the partial attempts, charges,
selection and failure identity under the final seal. The author decides
the disposition of an evidence STOP.

## Accepted preflight and resource admission

Compute's inert attempt-2 on `deepthought2` returned exit 0 and
`dispatch: false`. It made one ready admission read, spent zero manager
calls and zero CPU executions, and left the three attempt roots unused.
The [published preflight](../reports/paperc_digits_e2_fork_20261205/PREFLIGHT.md)
and [independent host review](../reviews/PAPERC_DIGITS_E2_FORK_PREFLIGHT_REVIEW_20261206.md)
record the result at `7c5f408c12b54f393fc693e3ecbea416b222d053`. The review
accepted Compute tip `fcdb2a85fb2bf97069b3f56c2fa2cc8c2f26c2d7` with minors.

The committed captures establish the L40S card 0 lease, CPU affinity 0–62,
load 7.95 at ready, closed port, free lease and zero card-0 GPU memory after
cleanup. The receipt's counts of 128 logical CPUs and 1,006 GiB RAM, the
reported `/ceph` and `/tmp` free space, and the quoted HTCondor queue state
lack committed captures. Both cleanup captures read `SESSION_PRESENT`
during driver cleanup, contrary to the receipt's tmux wording. The reviewed
receipt is bound byte for byte. Compute's subsequent round reported both
preflight sessions ended. Attempt `20261205T0000Z-fork01` remains reserved
and unused in that report.

At the hard ceilings of 9,600 manager calls and 4,344 CPU executions, the
planning assumptions of 7 s per call and 30 s per CPU execution imply
18.7 hours of serial proposer calls and 36.2 CPU-core-hours. With one CPU
worker and the server leased throughout, plan for one L40S on `deepthought2`
to be held for about **55 hours (2.3 days) before overhead** at those
assumptions. Paper C yields to Paper B. Compute checks the submission
journal, jobs and attempt paths again and obtains fresh ready admission
before production. On Paper B demand, the watched window closes or Compute
requests yield with SIGTERM. The runner stops at its next admission check
and preserves the charged partial attempt under its STOP procedure.

## Publication and dispatch

This note requires independent tier-E acceptance and a separate author
signature. The coordinator fills only `approved` and `signed_by` and
publishes the signed bytes with PLAN §10 row `R1-PAPERC-E2-FORK-LAUNCH`.
The row binds the signed note, exact spec, executable binding review and
preflight SHA-256 digests. The coordinator verifies the published binding
with `authorize()`. The row also records reference roots 54072–54095,
replicate training seeds 56000–56047, joint audit seeds 10560000–10560479,
design keys 60112 and 60113, and D.26 repetition labels 120226 and 120227.

Compute owns the live production window and receives its own launch card
after publication. Use the clean checkout at the pinned executable commit,
the clean pinned harness, the exact spec outside the paper checkout and the
same worker/proposer runtime and affinity as the reviewed preflight. Fetch
published `origin/main` and verify the external spec hash before the bound
runner checks. The commands below assume the reviewed runtime and a fresh
lease and watcher on `deepthought2`. The preflight is inert. Production
requires both the published signature and fresh admission.

```sh
export PYTHONPATH=paperC/src:.
python3 -B -m paperc.e2_fork_run --preflight "${SPEC_FILE:?}" || exit 1
python3 -B -m paperc.e2_fork_run --execute "${SPEC_FILE:?}"
```

The bound spec gives the output, scratch, sealed and admission paths. Every
dispatch rechecks the ready window. Changed identity, revocation or an
ambiguous charged call ends the attempt. The preparation row authorizes
this package for review and signature.
