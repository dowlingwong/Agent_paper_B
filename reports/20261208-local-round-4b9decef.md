# Local round close after the A5 signature request

for: coordinator

**Tasks** `local/20261208-01` and `local/20261208-02`. **Published base**
`6c11a03a981904add18f3366cceec95696de1585`. **Queue**
`4b9decefbe8188e314f3493b21da646308e6c9c6`. **Previous Local tip**
`76a4f85ee8053b863e5e785436c48c0fb17a6dae`. **Compute checkpoint**
`3b1ff28fbc1b8b8c69c1fc63c678720ac848541e`. No Local card is ready.
[Queue][queue] · [Previous round](20261208-local-round-c5b5fa7a.md) · [Compute checkpoint][compute]

| Task | Published delivery and verification | Next |
| --- | --- | --- |
| `local/20261208-01`, A5 predict-only | Capture binding `local-20261208-01-a5-capture-bind` at `127898913820e203cf84acbc692bcd4817238ba7`, ACCEPTED at `a4cac9d8`. Unsigned signature package `local-20261208-01-a5-signature-draft` at `4a01d12530315934319e42a76031d8e5de26053a`, ACCEPTED WITH MINORS at `66f2d9d3`. The coordinator merged the Compute replay `63d61341` and corrected the stop wording at `854ea0ab`. Four arms each reproduced 371/371 stored dev logits, with max probability error 0.0 and zero autotune lines. | Author signature, then coordinator publication of the exact note and PLAN row. Compute can then check `authorize()` and the journal for proposed run `trackp-p4-p2-a5-predict-20261208-a` before running the 13 frozen arms. Seal predictions before the arms-frozen record and separate test release. [Signature package](20261208-01-a5-signature-draft.md) · [Author queue][author] |
| `local/20261208-02`, D.3b | `local-20261208-02-d3b-stage-b-launch` at `5c5ef7e8b5c39c010e83e0eab39335938c4d49a6`, ACCEPTED at `f8c2799e`, merged on `5f1c4169`. | Author decision `R1-D3B-ENV`, reviewed installed-overlay receipt, A5 predictions and arms freeze, then the official nine-case same-job smoke. Smoke records GPU isolation and positive prompt and completion tokens per charged call. The separate D.3b launch signature follows. Proposed run `d3b-prod-20261208-a` remains unreserved. [Stage-b report](20261208-02-d3b-stage-b-launch.md) · [Author queue][author] |
| `local/20261126-01`, Houseprice CPU-set | `mac-cpuset-repeats-20261126` at `5f1aead0`, review ACCEPTED, full-suite failure IDs matched, merged at `47df6f55`. The exact Compute handoff was delivered. Compute's run `tasl2-cpuset-mlgym_houseprice-20261128` passed the published three-attempt check and the independent re-check ACCEPTED `e1a16d59`. | Closed. [Original handoff](20261126-01-cpuset-fix.md) · [Published Compute review][houseprice] |

**Tests and review.** This round checked commit ancestry, public note and
manifest SHA-256 values, and archive member presence in the published tree.
It changes only this report. Prior exact-candidate full-suite results remain
the evidence for code. Capture binding base and tip both recorded 5,297 passed,
147 failed, 3 errors and 166 skipped, with all 150 failure/error IDs matching
(`ffbb0fe4bd3aa09201e9d5ad3b6e1745cf9c174b7fe3ee0e1d2d436d939d698d`).
Stage-b base to tip recorded 5,200 to 5,225 passed, with 164 failed, 3 errors
and 166 skipped on both, and all 167 IDs matching
(`9103d691ea7f4e45863086ff587587da17b8a547539e56783af83fe41604e378`).

| Published binding | SHA-256 |
| --- | --- |
| Corrected unsigned A5 authorization | `a694cb59cf2ebe5d28977ed0a737c0b21e83d347d88005e71b0f4f5e2a6172ca` |
| A5 `INPUTS.json` | `1447c8793cdbbfe8055330a2b03d3b3ed010fe4e4abbbaf382d7bff461cbe50f` |
| Note-bound replay manifest | `b780654f529d48491fae8777585b140cfba05464d24d777a2e230afa926023f7` |
| Compute four-arm measurement manifest | `83b105558287733d4ca57c7a9ca2d8e3e39802b081f9af1ff0f5bb4373deecb6` |
| Houseprice CPU-set PASS JSON | `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61` |

## Pending work and job IDs

- **Local idle.** Check the two author decisions, fresh dispatches and the
  Compute successor archive tips next round. The prior branch inventory and
  Paper C support design have already been delivered. The coordinator's
  test-temp hygiene note has no new task card.
- **Archive STOPs remain with Compute.** The earlier A5 capture in
  `compute-20261208-01-a5-pinned` at `b6756738` still lacks seven unique paths
  across its two manifests. `compute-20261208-01-d3b-env-lock` at `35e17bcf`
  still lacks `captures/stageb-m4/m-help.out`. Both omissions remain on the
  published tree. Use the already identified exact recovery bytes and check
  the clean successor archives. [A5 STOP](20261208-01-a5-capture-archive-stop.md) · [D.3b STOP](20261208-02-d3b-m1-capture-stop.md)
- **Paper B jobs.** Compute report 92 records no active job or unsubmitted
  intent. Ada cards, TASL-2 and deepthought CPUs were idle for the project
  at its 06:45–06:46 UTC checkpoint. The four-arm replay finished at 06:06Z
  in `d3b-a5-four-arm-20261208a`, pane PID `192764`. The earlier
  `d3b-a5-pinned-20261208a`, pane PID `57317`, also finished.
- **Elsewhere.** In report 92, TASL-7 was occupied by another user's PID
  `1682810`, Ada had the host-owner session `perm`, and Paper A HTCondor
  `760193.0` was held. Report 91 also records Paper A `760316.0` running at
  its snapshot. Compute owns the next live check. Gemma attempt
  `gemma-context-retry2-20261208c` is stopped with three pairs preserved.
  The author deferred an attempt-3 decision until after D.3b results.

**Decided alone.** Fetched into isolated writable Git metadata after the
assigned linked checkout rejected `FETCH_HEAD` writes. Preserved the existing
working changes. Submitted zero jobs. Report worktree branch
`local-round-20261208-4b9decef` is a fast-forward of the preceding report tip.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/4b9decefbe8188e314f3493b21da646308e6c9c6/STATE.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/4b9decefbe8188e314f3493b21da646308e6c9c6/AUTHOR.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/3b1ff28fbc1b8b8c69c1fc63c678720ac848541e/reports/20261208-92-round.md
[houseprice]: https://github.com/dowlingwong/Agent_paper_B/blob/6c11a03a981904add18f3366cceec95696de1585/docs/r1/reviews/HOUSEPRICE_CPUSET_CHECK_REVIEW_20261128_RECHECK.md
