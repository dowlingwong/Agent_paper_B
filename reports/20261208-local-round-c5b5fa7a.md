# Local round close, 8 December 2026

for: coordinator

**Queue checked** `c5b5fa7a23f453e3613be802aec0768686a9c43d`. **Published
main** `207dd7fbdb6b2f6015cce937acdec3eeb9139056`. **Compute report tip**
`2e86a70b490574262aa1e540a72e42d1104cbbd0`. No additional Local card can
advance independently of the dependencies below. [Queue][queue] · [Host watch][watch]

| Task | Delivery and verification | Next |
|---|---|---|
| `local/20261208-01` capture binding | `local-20261208-01-a5-capture-bind` @ `127898913820e203cf84acbc692bcd4817238ba7`, base `ad611c1d4c190938aab10a91d5cdfada4a6a490a`, ACCEPTED at `a4cac9d8`. The coordinator merged it. Local focused tests 55/55. | Three newly pinned control arms completed. [Binding report][bind] |
| `local/20261208-01` unsigned predict-only authorization | `local-20261208-01-a5-signature-draft` @ `4a01d12530315934319e42a76031d8e5de26053a`, base `207dd7fbdb6b2f6015cce937acdec3eeb9139056`. All four replay receipts rehashed. Each reproduced 371/371 sealed dev logits, zero probability error and zero autotune lines. The draft's tolerance and margin are both 0.0001. | Independent review of the note, manifest and Compute measurement record, then author signature and coordinator publication. Proposed production ID `trackp-p4-p2-a5-predict-20261208-a` awaits dispatch. [Draft report][draft] |
| `local/20261208-01` report-90 archive STOP | `compute-20261208-01-a5-pinned` remains at `b6756738f83b17d48e83bada7322ae163e2b6bf0`. Seven checksum-listed paths are missing from the archive across its two manifests. Exact recovery bytes have been identified. | Compute commits the repair and verifies both manifests from a clean archive. [STOP and recovery][archive] |
| `local/20261208-02` D.3b stage-b | `local-20261208-02-d3b-stage-b-launch` @ `5c5ef7e8b5c39c010e83e0eab39335938c4d49a6`, ACCEPTED at `f8c2799e`, merged on `5f1c4169`. The original checksummed `m-help.out` is available in Compute's checkout. | Compute commits the missing file. Author decision `R1-D3B-ENV`, installed overlay receipt, A5 predictions and freeze, nine-case same-job smoke, then the D.3b launch signature. Proposed production ID `d3b-prod-20261208-a` is unreserved. [Stage-b report][d3b] · [Archive STOP][m4] |
| `local/20261126-01` Houseprice CPU-set | Completed in an earlier round. The published review accepted all three attempts under `tasl2-cpuset-mlgym_houseprice-20261128`. | Closed. [Houseprice review][houseprice] |

## Exact full-suite comparison for the capture binding

`python -m pytest -q -p no:cacheprovider -rfE r1/tests` on base and exact
delivery, serially, with one fresh `TMPDIR` each, Python 3.12.8 with torch,
LightGBM off the path, and the same desk-test harness
`9bb416805175149eb87b71f28d77530572aa4bce`. Both runs recorded **5,297
passed, 147 failed, 3 errors and 166 skipped**. All **150** failure/error
IDs match with SHA-256
`ffbb0fe4bd3aa09201e9d5ad3b6e1745cf9c174b7fe3ee0e1d2d436d939d698d`.
The earlier collection attempt without an explicit harness root was discarded.
The signature draft changes no executable files and its 19-member manifest,
note bindings, tolerance recomputation and unsigned authority refusal verify.

## Idle, running elsewhere and blocked

- **Idle at Compute's 07:10–07:11 UTC check.** Ada cards 0–7, TASL-2,
  TASL-7 and deepthought CPUs. No active Paper B submission is recorded.
  The four-arm measurement `tmux:d3b-a5-four-arm-20261208a`, pane PID
  `192764`, finished with exit 0. The earlier capture session
  `tmux:d3b-a5-pinned-20261208a`, pane PID `57317`, also finished.
- **Elsewhere.** Paper A HTCondor `760316.0` was running and `760193.0`
  was held. Ada host-owner session `perm` was present.
- **Pending.** Check the independent review of `4a01d125` and Compute
  measurement `63d61341`, the two archive repairs, and the author's A5
  predict-only and `R1-D3B-ENV` decisions. The gate and test release follow
  their own freeze and decisions. Gemma attempt 2 stays sealed at three
  completed pairs. Attempt 3 waits for D.3b results and the author.

**Decided alone.** Used isolated writable Git metadata and serial test
checkouts after the shared metadata refused `FETCH_HEAD` writes. The
original worktree edits were preserved. No Local compute job was submitted.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/c5b5fa7a23f453e3613be802aec0768686a9c43d/STATE.md
[watch]: https://github.com/dowlingwong/Agent_paper_B/blob/2e86a70b490574262aa1e540a72e42d1104cbbd0/reports/20261208-91-a5-four-arm.md
[bind]: 20261208-01-a5-capture-bind.md
[draft]: 20261208-01-a5-signature-draft.md
[archive]: 20261208-01-a5-capture-archive-stop.md
[d3b]: 20261208-02-d3b-stage-b-launch.md
[m4]: 20261208-02-d3b-m1-capture-stop.md
[houseprice]: https://github.com/dowlingwong/Agent_paper_B/blob/d173ceb38/docs/r1/reviews/HOUSEPRICE_CPUSET_CHECK_REVIEW_20261128_RECHECK.md
