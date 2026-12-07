# local/20261208-01 — P.4 A5-family predict-only package

for: coordinator

**Task** `local/20261208-01`. **Base** `5766d5a092d496942997fb497d95d43d95ac63ba`.
**Queue** `4c562dabeec7786806c141f66a1af6c9fc5182fb`.
**Delivery branch** `local-20261208-01-a5-predict-only`, tip
`f7441db0e5ba6f2a81b387f17fa608e8a739c391`. **Reviewed executable**
`ee414a9bcfd1431c791097eae8dfd5ae2e51300e`.
[Task card][card] · [Package][package] · [Independent review][review]

- Prepared the inference-only path for four full-population arms and nine fold arms.
  It binds the frozen fits, temperatures and staged weights, requires published author
  authority, verifies the original Sweep 2 replay bytes and G.5 feature tables, and
  writes gate-format output with per-arm coverage and digests for host sealing.
- Delivered 13 PRE-SELECT records derived from the committed selections. The arm pin
  package now names the calibration publication correctly and fixes the source
  checkpoints and readout identity for the secondary Qwen bin-token row before freeze.
- Independent Tier E **ACCEPTED** at the executable commit above. The initial reviewer
  finding demonstrated that a history edit can change the prompt without changing its
  feature hash. The corrected runner checks each used replay file against the original
  EXTRACT before parse. The recheck reproduced the PRE-SELECT results and refused five
  artifact mutations.
- **Tests.** Eight focused synthetic or committed-metadata checks passed, manifests
  verified 15/15 and 23/23, and `git diff --check` passed. The real CLI authorization
  preflight refused at the expected absent author row before any proposal read.
  Serial full `r1/tests` with `python -m pytest -q -p no:cacheprovider -rfE r1/tests`, Python 3.12.8, pytest 9.0.3, torch 2.11.0, LightGBM off the path, the same harness checkout at `897d83c8efa364ec2fdd37288241cc42e01d7274` and fresh temporary directories. Base **5,137 passed**, candidate **5,145 passed**. Both had **228 failed, 3 errors, 165 skipped and 71 passing subtests**. All 231 failure and error IDs match, with **zero new failures**. The candidate tree equals the prospective merge tree `be167895d218debb994011ab67e66dec989fadeb`.
- **Next.** The coordinator verifies this package, inserts the exact reviewed
  executable commit in the unsigned note and presents the author decision for the
  declared feature-only scope and 12 held device-hour reporting threshold. Suggested reply for that reviewed note: “签 P.4 A5 仅预测，按审阅包使用提案特征，12 GPU 小时为报告阈值。” After
  publication, Compute verifies staged model and replay bytes, confirms the
  noninteractive Ada runtime and synthetic timing, then runs the 13 inference
  passes under the signed note. Seal and bind the predictions in the arms-frozen
  record before requesting the separate test-label or evaluation release.
  Local submitted zero jobs and used synthetic fixtures and committed metadata.

## Binding hashes

| Artifact | SHA-256 |
| --- | --- |
| Runner | `6437f0218daaf863885be2b5011b2ce574fd6f508750cbf86bc4444c1498ed26` |
| Predict-only inputs manifest | `cad7975049251994ff1d38139946231d139e515dd553134cb514dc2f2ca1778a` |
| Predict-only package manifest | `88a838d6edc3f2a834568c19fc2db724b76a9ba48126b48400d6e8070ce116a8` |
| Updated arm-pin package manifest | `c6dab8b2d3b3dab41a5417deeb6007a115e0fbf81f8fe08185f8bfd3eef95d24` |
| Unsigned note draft | `432574e658fd0b7694c0fb1ef736e1ac22f95c6ccd16cc1684d72f9a81faac3e` |
| Independent review | `95cd1a46e58326c32d1acb77bc610b9499c129d22a1216e9e14fca6dc2b553e1` |
| Published Sweep 2 EXTRACT | `82c7605291cc07d5d06dc610c6f9a34e6e8d417e62cadb7de7ca59d7b103a4da` |
| Full suite failure and error IDs | `5540c83e7eb01bc5e5b1f19e9808fcf1f31edb56cc2697807fc20685d867586e` ([IDs](20261208-01-a5-predict-only-test-ids.txt)) |

## End-of-round queue

- **Local idle.** The queue re-fetch has no ready Local card beyond this delivery.
  The historical houseprice CPU-set card and its exact `for: compute` rerun handoff
  are closed. TASL-2 run `tasl2-cpuset-mlgym_houseprice-20261128` passed three
  reviewed attempts on CPUs 0–7, with bit-identical reference outcomes.
  [Rerun handoff](20261127-27-houseprice-two-attempts.md) · [PASS record][houseprice]
- **Running on Compute.** `compute/20261207-03` uses tmux
  `gemma-context-retry2-20261208c`, pane PID `2304547`, on Ada GPUs 5 and 6.
  Check the same launch root's `logs/launch.status`, and the 16-cell paired readout
  or STOP. The preserved `…a` and `…b` staging roots consumed zero pilot attempts.
  [Compute launch record][compute]
- **Last reported idle.** Six other Ada cards had no Paper B work. TASL-2, TASL-7
  and deepthought CPUs were idle. No Paper B HTCondor job was listed. Paper A
  job `760193.0` was held and NEMO2 H200 child slots belonged to another user.
  [Compute launch record][compute]
- **Blocked by named dependencies.** A5 inference awaits coordinator publication
  and the author signature. The full arms freeze awaits the sealed predictions and
  remaining artifact bindings. The gate awaits the verified freeze, proof checks and
  its separate test or evaluation releases. D.3b awaits the freeze, same-job smoke
  and launch approval. The G.5 monitor and repeat list need signed disposition and
  routing, additional audit hosts need signed admission, and D.3c, HPO-REF and further
  Paper C collection retain their separate stage prerequisites.

[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/d830284285d1a8c0b529303d66697aef18c753ff/reports/20261208-80-gemma-attempt2-launch.md
[houseprice]: https://github.com/dowlingwong/Agent_paper_B/blob/d830284285d1a8c0b529303d66697aef18c753ff/reports/20261128-04-houseprice-cpuset-pass.md

**Decided alone.** Used a separate checkout with writable Git metadata after the assigned
worktree denied the `FETCH_HEAD` write. Preserved the parked G.5 work. Reused the published
checkpoint and data bindings, fixed the exact replay provenance and chose fresh per-arm
directories, one prediction per batch, and a 12 held device-hour reporting threshold
for the author to consider. The coordinator owns publication to main.

[card]: https://github.com/dowlingwong/Agent_paper_B/blob/4c562dabeec7786806c141f66a1af6c9fc5182fb/tasks/local/20261208-01-a5-predict-only.md
[package]: https://github.com/dowlingwong/Agent_paper_B/tree/f7441db0e5ba6f2a81b387f17fa608e8a739c391/docs/r1/proposals/trackp_p4_predict_only_20261208
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/f7441db0e5ba6f2a81b387f17fa608e8a739c391/docs/r1/reviews/P4_A5_PREDICT_ONLY_REVIEW_20261208.md
