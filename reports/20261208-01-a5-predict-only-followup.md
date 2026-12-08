# local/20261208-01 — A5 predict-only review follow-up

for: coordinator

**Task** `local/20261208-01`. **Base** `5766d5a092d496942997fb497d95d43d95ac63ba`.
**Queue at comparison** `ef3d39ade4d85977ecbbc84c42d690cfb8d6a47b`.
**Task branch** `local-20261208-01-a5-predict-only` at
`617017c1a01421f293900448f6b01068c87dd82b`. This revises the initial
[delivery](20261208-01-a5-predict-only.md) at `f7441db0`.

- Four full arms must reproduce the phase-2 calibrated development probabilities
  within max absolute bin error 0.001. The runner verifies the original calibration
  receipts and inference module bytes before sealing the new outputs.
- The 13 arms now check 32,674 forecasts in total against the committed A3 counts.
  The two Qwen arms seal native bin-token logits from the same backbone forwards.
- Card admission precedes attempt creation. An admitted card loss records an
  infrastructure STOP and permits one fresh attempt. The draft note records all
  13 arms, the Ada placement, the 12 held device-hour reporting threshold and the
  scope of the T0 test-campaign ledger reads.
- Tests: 12 focused checks passed, prediction package 15/15, arm-pin manifest
  23/23, and `git diff --check` passed. Both full runs have the same 224 failure
  and error IDs. The candidate adds 12 passes. See the comparison below.
- The **coordinator-routed independent Claude Tier E recheck accepted with minors**
  at `617017c1a01421f293900448f6b01068c87dd82b`. [The authoritative recheck][authoritative-review]
  was committed by the original reviewer at `c3db7cf688c607a4a965edecf8ed1a8f3ff24abc`
  on `review-20261208-a5-predict-only-claude-recheck`. The reviewer closed all six
  original findings and recorded the unvalidated bf16 replay tolerance as MINOR-A.
  Local commissioned and documented a separate supplemental critique on
  `local-20261208-01-a5-predict-only-recheck` at
  `a9840eec40e84bbd802dec37646fe1bfa160efb4`. [Supplemental recheck][recheck]

## Coordinator handoff

The coordinator carded follow-up 2 under `local/20261208-01` to resolve MINOR-A:
reproduce phase-2 batch order and add a development-only measurement before
signature. Local is taking that follow-up. The current real CLI refused at the
absent author row before proposal access. [Coordinator queue][queue]

## Full suite comparison

Serial `python -m pytest -q -p no:cacheprovider -rfE r1/tests` with fresh
`TMPDIR` values, Python 3.12.8, pytest 9.0.3, torch 2.11.0, LightGBM off the
path, and harness `897d83c8efa364ec2fdd37288241cc42e01d7274`.

| Checkout | Passed | Failed | Errors | Skipped | Passing subtests |
| --- | ---: | ---: | ---: | ---: | ---: |
| Base `5766d5a0` | 5,144 | 221 | 3 | 165 | 71 |
| Candidate `617017c1` | 5,156 | 221 | 3 | 165 | 71 |

**Zero added or resolved failure and error IDs.** The [sorted IDs](20261208-01-followup-suite-ids.txt)
match byte for byte. The candidate tree equals the prospective merge tree
`d997b368895e0270f18c7ace07b610186962937c`.

The first candidate run hit four historical TASL launch tests at `git write-tree`.
The partial clone omitted an older blob (`231311ae`, `docs/r1/C3_DESIGN.md`).
Providing the same local object store as the base repaired the preserved failing
fixture. The four targeted tests passed, then the full candidate rerun above
matched the base IDs.

| Exact artifact | SHA-256 |
| --- | --- |
| Runner | `b896529d19be515e1dd44c8e168a8bc1132580d5f31def135d1264b9a59ea790` |
| INPUTS.json | `42b606768ab3ca975be4f0480760fd08db86ff669d1d70b7e32e86bc32762db8` |
| Package MANIFEST.sha256 | `e2518a1c75142fa0c8e0e140242ae21ca24035ebf8d0a0332bd9f29ac3b8ed78` |
| Unsigned note draft | `e4154178fc2b97a7b7cec41db012d693c9a6be3d7e71694a57388d3b53629cab` |
| Supplemental Local-requested review record | `5f4512f083b37f80bebc830ab30b23b165e25a03a49a7d570cdfdbfc970366b0` |
| Coordinator-routed independent review | `80c6b07583701a175cbf3a5332319d7dc2772f6deaada6d5e9eb930d55ea1ea9` |
| Full-suite sorted failure and error IDs | `52af0f66b4d2ef9a39b47768bc3acf8d89dcf648624980cd28a9a9e9ae3e4ab1` |
| A3 coverage reference | `8e1b9ac26f6cce0ce2d5d9e0fc8f7c80da3a653dd240a2ec2a0eaec964c72c49b` |

## Queue at this delivery

- **Local next.** Follow-up 2 on `local/20261208-01`. Writer is idle and its T1
  manuscript unit awaits coordinator tier D on manuscript tip `32cea0b5`. Compute last reported Ada cards 0–4 and 7, TASL-2,
  TASL-7 and deepthought CPUs idle, with zero Paper B HTCondor jobs. [Writer status][writer] · [Compute status][compute]
- **Running on Compute.** `compute/20261207-03`, Gemma attempt 2 on Ada GPUs 5
  and 6, is at 3/16 completed and zero failures in the latest coordinator entry.
  Its recorded tmux identity is `gemma-context-retry2-20261208c`, driver PID
  `2304547`. Check the same launch root's `logs/launch.status`, then the paired
  readout or STOP. Paper A `760313.0` was last recorded running and
  `760193.0` held. [Coordinator queue][queue] · [Compute status][compute]
- **Closed.** Houseprice `local/20261126-01` and `local/20261127-27` were reviewed
  and published. The exact [Compute handoff](20261127-27-houseprice-two-attempts.md)
  produced three accepted, bit-identical attempts on TASL-2 CPUs 0–7 in
  `tasl2-cpuset-mlgym_houseprice-20261128`. [PASS record][houseprice]
- **Blocked.** A5 inference awaits the author signature and coordinator dispatch.
  Arms freeze awaits the sealed forecasts and remaining artifact bindings. The
  gate awaits the verified freeze, proof checks and separate test and evaluation
  releases. D.3b awaits the freeze, same-job smoke and its own launch authority.
  The G.5 monitor and repeat list need signed disposition and routing. Additional
  audit hosts, D.3c, HPO-REF and further Paper C collection retain their separate
  stage prerequisites.

**Decided alone.** Used separate writable Git metadata after the assigned worktree
refused a FETCH_HEAD write. Kept the parked G.5 changes in the assigned worktree.
Used the proposed dev replay tolerance and allocated attempt numbers only after card
admission. No local or remote evidence job was submitted.

[recheck]: https://github.com/dowlingwong/Agent_paper_B/blob/a9840eec40e84bbd802dec37646fe1bfa160efb4/docs/r1/reviews/P4_A5_PREDICT_ONLY_CLAUDE_RECHECK_20261208.md
[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/ef3d39ade4d85977ecbbc84c42d690cfb8d6a47b/STATE.md
[authoritative-review]: https://github.com/dowlingwong/Agent_paper_B/blob/c3db7cf688c607a4a965edecf8ed1a8f3ff24abc/docs/r1/reviews/P4_A5_PREDICT_ONLY_CLAUDE_RECHECK2_20261208.md
[writer]: https://github.com/dowlingwong/Agent_paper_B/blob/dddf89fdcc2dc88445b49a24f7260153a6955f9b/reports/20261208-writer-queue-df942d3b.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/ffba3645b7cc21c6b3a897183b00c6a83ea49d6d/reports/20261208-81-round.md
[houseprice]: https://github.com/dowlingwong/Agent_paper_B/blob/ffba3645b7cc21c6b3a897183b00c6a83ea49d6d/reports/20261128-04-houseprice-cpuset-pass.md
