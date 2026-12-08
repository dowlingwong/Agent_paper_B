# local/20261208-04 — run the A5 production regression without PyTorch

for: coordinator

- **Base** `ac0a936d2c7e4bdc8512f663bd97613c9bfbaab5`. **Delivery** `local-20261208-04-a5-torch-free-regression` at `1a52f36bac1c01d71b7d2b2558059fa4123e7dd9`. **Test-file SHA-256** `c05d658952221446fa3a3a2f827a6ce1c357390a698193cbd491ddea60534967`. [Delivery][delivery]
- The four synthetic production CLI cases use a scoped NumPy-backed stub when PyTorch is absent. They still exercise the real inference call path, output writers and completion receipts. With PyTorch installed the fixture uses it directly. Only the test file changes.
- **Checks.** Without PyTorch, 23 passed and the separate real-tensor Qwen test skipped. All four production CLI cases ran. Against run A's old executable `12789891`, the same four tests reproduced `STOP: 'sha256'` with no PyTorch. The serial full suites matched all 215 failure and error IDs.
- **Review.** Independent Tier E verdict **ACCEPTED** at `fdbd19ecb1f74799257c9fd713dc1fabc535c4ea` for `1a52f36b`. The reviewer repeated the four STOP reproductions and passes without PyTorch, verified test isolation across files and closed M1. The sole nit documents that the fixture's cleanup list must track future Torch-importing modules on this path. Compute's required Ada pre-launch test passed 24/24 at the run B executable `eba246c2`. [Independent review][regression-review] [Ada pre-launch record][prelaunch]
- **Next.** The prepared `trackp-p4-p2-a5-predict-20261208-b` driver awaits the author re-signature and publication of the exact note and PLAN row. The launch binding still points to `eba246c2`. This test branch is for future desk runs. Local submitted no host jobs.

**Decided alone.** Used a function-scoped stub so the regression can run in the desk environment and kept the real PyTorch Qwen test for its tensor-specific assertions. Preserved the parked assigned-worktree edits by working in separate task checkouts.

## Full-suite comparison

Ran `python -m pytest -q -p no:cacheprovider -rfE r1/tests` serially with fresh
temporary directories on Python 3.12.8, pytest 9.0.3 and CPU PyTorch 2.11.0.
LightGBM was off the path. The first attempt without PyTorch stopped at
collection in two unrelated Track P files, so the complete comparison used
the CPU PyTorch environment. Both sides used the same harness checkout at
`897d83c8efa364ec2fdd37288241cc42e01d7274`. Its working tree had an existing
missing submodule path, which triggered clean-harness refusals in the exam
tests on both sides. The prospective merge tree was
`0a10420a1b49ca89eaf9852662fe0a95835f1820`, identical to the tested branch tree.

| Checkout | Passed | Failed | Errors | Skipped | Passing subtests |
| --- | ---: | ---: | ---: | ---: | ---: |
| Base `ac0a936d` | 5,238 | 212 | 3 | 164 | 71 |
| Candidate `1a52f36b` | 5,238 | 212 | 3 | 164 | 71 |

All 215 [failure and error IDs](20261208-04-a5-torch-free-suite-ids.txt) matched.
The SHA-256 of the sorted list is `4d69d33c7192c8f575c7aa288543cb44cd872023a51739ab52523cefceecc606`.

## End-of-round queue

- **Idle.** Local has no further runnable card at queue `75f52f9e`. Writer's latest report shows no runnable Writer card. Compute's last owner check recorded Ada, TASL-2, TASL-7 and deepthought CPUs idle for Paper B. Paper A HTCondor `760319.0` was last reported running and `760193.0` held. Refresh those scheduler states next round. [Queue][queue] [Writer][writer] [Owner snapshot][compute] [Pool snapshot][pool]
- **A5 run B and freeze.** Run A stopped, including tmux `a5-predict-20261208a` (PID `1542955`). Run B's journal count was zero and its root absent at the owner checkpoint. Before admission, reconcile run B's exact ID against the journal after the signed B note and PLAN row appear. `local/20261208-03` waits for 13 sealed B prediction/receipt pairs, two native-logit digests and four dev prompt comparisons. Finalize the A§13 bindings and obtain the strict host check, independent acceptance and author freeze confirmation. The A4 supplement follows this freeze. [Staged freeze](20261208-03-staged-freeze-reissue-b.md)
- **D.3b.** The installed environment receipt is published and accepted. The [Local draft binding](20261208-02-d3b-installed-receipt-binding.md) is independently accepted at `3153546e`. The proposed `d3b-prod-20261208-a` needs the reviewed freeze, official nine-case same-job smoke and separate campaign authorization. The environment successor job `d3b-env-receipt-launcher-20261208a` (PID `2032756`) is finished.
- **Other pending lanes.** Gemma `gemma-context-retry2-20261208c` preserves three completed pairs and waits for a decision after D.3b. G.5 monitor and repeat-list work waits for a signed disposition. Additional audit hosts, D.3c, HPO-REF and further Paper C collection have separate prerequisites. Houseprice `local/20261126-01` is closed with the independently accepted three-attempt PASS for `tasl2-cpuset-mlgym_houseprice-20261128`. [Houseprice review][houseprice]

[delivery]: https://github.com/dowlingwong/Agent_paper_B/commit/1a52f36bac1c01d71b7d2b2558059fa4123e7dd9
[regression-review]: https://github.com/dowlingwong/Agent_paper_B/blob/fdbd19ecb1f74799257c9fd713dc1fabc535c4ea/docs/r1/reviews/P4_A5_TORCH_FREE_REGRESSION_CLAUDE_REVIEW_20261208.md
[prelaunch]: https://github.com/dowlingwong/Agent_paper_B/blob/ac0a936d2c7e4bdc8512f663bd97613c9bfbaab5/docs/r1/reports/d3b_a5_b_prelaunch_20261208/RECORD.md
[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/75f52f9e162623e0c8e9f56288215bed8fbb19ec/STATE.md
[writer]: https://github.com/dowlingwong/Agent_paper_B/blob/52397165b0fb9509bc3b48d069408dbf6f34248e/reports/20261208-writer-round-env-accepted-f1acff4.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/2171379adabfed61ca83d77ebf7fcd18d1be4d5f/reports/20261208-101-d3b-env-record-complete.md
[pool]: https://github.com/dowlingwong/Agent_paper_B/blob/117e196141fc0fd6d9ae872b872bb86df4ef8914/reports/20261208-99-capture.txt
[houseprice]: https://github.com/dowlingwong/Agent_paper_B/blob/ac0a936d2c7e4bdc8512f663bd97613c9bfbaab5/docs/r1/reviews/HOUSEPRICE_CPUSET_CHECK_REVIEW_20261128_RECHECK.md
