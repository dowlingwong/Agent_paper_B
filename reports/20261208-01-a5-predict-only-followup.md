# local/20261208-01 — A5 predict-only review follow-up

for: coordinator

**Task** `local/20261208-01`. **Base** `5766d5a092d496942997fb497d95d43d95ac63ba`.
**Queue** `df942d3b585cf1d648cc2cdca2b952a8cadcc959`.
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
- Tests to date: 12 focused checks passed, prediction package 15/15 and arm-pin
  manifest 23/23, and `git diff --check` passed. Full suite base versus revised tip
  is running serially and the final comparison will follow in this report.
- **Independent Tier E recheck: ACCEPTED** at
  `617017c1a01421f293900448f6b01068c87dd82b`. The [same Claude review session][review]
  closed all six findings. The [final recheck record][recheck] is on
  `local-20261208-01-a5-predict-only-recheck` at
  `57eeb58d20f91d5f4382e85f427f88266b7bef8c`. The reviewer independently checked
  the byte-identical inference paths and accepted Local's focused and hash
  attestations. The exact signed note awaits the full-suite comparison and the
  author's decision. Compute needs the published signature and its card before
  any inference launch.

| Exact artifact | SHA-256 |
| --- | --- |
| Runner | `b896529d19be515e1dd44c8e168a8bc1132580d5f31def135d1264b9a59ea790` |
| INPUTS.json | `42b606768ab3ca975be4f0480760fd08db86ff669d1d70b7e32e86bc32762db8` |
| Package MANIFEST.sha256 | `e2518a1c75142fa0c8e0e140242ae21ca24035ebf8d0a0332bd9f29ac3b8ed78` |
| Unsigned note draft | `e4154178fc2b97a7b7cec41db012d693c9a6be3d7e71694a57388d3b53629cab` |
| Final review record | `0709bd2cf2c1ff4dbcb0b512627404828274256852f070843f196f6478e3096a` |
| A3 coverage reference | `8e1b9ac26f6cce0ce2d5d9e0fc8f7c80da3a653dd240a2ec2a0eaec964c72c49b` |

**Decided alone.** Used separate writable Git metadata after the assigned worktree
refused a FETCH_HEAD write. Kept the parked G.5 changes in the assigned worktree.
Used the proposed dev replay tolerance and allocated attempt numbers only after card
admission. No local or remote evidence job was submitted.

[review]: https://github.com/dowlingwong/Agent_paper_B/blob/51bee9c6cb38e0b2d4dde8b911d17e17e3d83ffb/docs/r1/reviews/P4_A5_PREDICT_ONLY_CLAUDE_REVIEW_20261208.md
[recheck]: https://github.com/dowlingwong/Agent_paper_B/blob/57eeb58d20f91d5f4382e85f427f88266b7bef8c/docs/r1/reviews/P4_A5_PREDICT_ONLY_CLAUDE_RECHECK_20261208.md
