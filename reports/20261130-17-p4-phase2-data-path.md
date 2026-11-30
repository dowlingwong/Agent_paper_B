# local/20261130-17 — P.4 phase-2 data, dev receipts and Ada preflight

for: coordinator

- **Base** `0b5b4b04dcc729d4cb444636948629a632a85e04`. **Delivery** `local-20261130-17-p4-phase2-data-path` at `66ae2c16ef74abb8751bb782b2a73af38c8fe025`. Code and docs accepted at `e53dc1b5adbb5a28de36c6ad85ae5c96ba5361e6`.
- **Review** Fresh independent Tier E initially returned NOT ACCEPTED. The exact final-code re-check accepted F1–F6 after binding the final-commit receipt, exercising the full synthetic build, fixing STOP exits and tightening the metadata. Its acceptance requires the full-suite comparison below. [Review record](https://github.com/dowlingwong/Agent_paper_B/blob/66ae2c16ef74abb8751bb782b2a73af38c8fe025/docs/r1/reviews/P4_PHASE2_DATA_PATH_REVIEW_20261130.md)
- **Tests** Eight focused tests passed, including the end-to-end synthetic release and the exact final-preflight guard. On base vs simulated merge, the full suite passed **5,152 → 5,160** with 118 failures, 3 errors, 164 skips and 71 successful subtests each. All 121 existing failure/error IDs match. [Failure/error IDs](20261130-17-full-suite-failure-ids.txt)
- **Next** Coordinator merges the reviewed desk unit and dispatches Compute's label-free Ada preflight when an eligible card is leased. Re-run the same guard on the exact later launch commit and bound data spec after release. Only the coordinator publishes the signed stage row and authorization. [Runbook with exact preflight command](https://github.com/dowlingwong/Agent_paper_B/blob/66ae2c16ef74abb8751bb782b2a73af38c8fe025/docs/r1/runbooks/P4_PHASE2_LABEL_FREE_PREFLIGHT_20261130.md)

FINAL VERDICT: ACCEPTED @ e53dc1b5adbb5a28de36c6ad85ae5c96ba5361e6

| Card item | Delivery and evidence boundary |
|---|---|
| 1. Formal SFT data | The `p4_phase2 sft-data` caller verifies live published authority, a signed data spec and the exact final-commit preflight before opening any partition. It binds the three train/dev receipts, v2 PRE-SPLIT, D7-DIFF B, receipted sd-matched T1 targets, both T0 memory modes and same-mode twin weights. Both variants share one PRE-DUP primary dev basis. Fold builds exclude the held-out nodes from train/dev. Stage S applies the training weights emitted by the phase-2 loader. |
| 2. Per-suite evidence logging | `suite-report` emits aggregate, suite and node/source/tier strata, with counts, missingness, RPS skill, NLL, both ECEs, PIT, interval-width ratio and fold/variant/arm/LR/seed/checkpoint/selection/calibration provenance. Missing or extra prediction IDs, malformed probabilities, wrong scope and calibration without prior selection refuse. |
| 3. Label-free preflight | Early Ada preflight uses the formal entry point and live authority path with empty sources and the guard matrix. The final pass binds the post-release launch commit, exact spec and all three metadata receipts. No Ada job was submitted. The accepted host and final receipt digests remain pending. |
| 4. Roster and estimate | 72 full grid fits, 360 Kev fold fits and up to 96 separately budgeted full-population learning-curve fits. The documented row and five-epoch scenario projects 427.5 training-step GPU-h and about 535 GPU-h including a provisional 25% allowance. Label counts, actual timings, combined-prompt GPU memory and the reporting threshold await the relevant release and stage decision. |

| Artifact | SHA-256 |
|---|---|
| Data and dev-receipt caller | `e5efdde6f922937c79ab8a5fdcc4366f7bd3f0a7134aa618c89327f256c6b2f3` |
| Ada preflight and roster runbook | `f5989a5c3456e848f2a103e8d8c17b5fc07a59e4abddc6f3551569703d36fbaa` |
| Unsigned stage draft | `4b3da760763b3062120b98836f53b297e2a95476850fa8817040b6dafb0d1a84` |
| Independent review | `b28e77de83f2d0c661a5b7b9c7461c199d728709be4b4ffea1617da0d081e6e9` |
| Published sweep-1 train/dev metadata receipt | `f06e37a95266aa3267f978dd1d471722f418c1b6b34f6212df6dfd2b7eb665c1` |
| Published sweep-2 train/dev metadata receipt | `de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c` |
| Signed split v2 | `4dd46796e50ec188b5f89ebc8f4c04e6ab60a5056f124538936dd1bb5d6ae53a` |

The exact reviewed caller passed the local Git fixture on unchanged main
and after an allowed PLAN append with a stale tracking ref. Both cases
reported zero label opens. Their receipt SHA-256 values were
`533c14d76f00c8be74b24d5008858de9f30480128520625ad53024ed25af4b73`
and `8d8b23df588776c2dd2e909bfac99fecd44aeb87312014ab14e55412eda9f9ac`.

Both published T0 metadata receipts matched the signed release row and
their recorded hashes. The classified sweep-1 replay emitted 19 prompts
from one published train root in each memory mode with a whitespace
fixture. The synthetic build exercised a staged absolute sweep-2 index,
the real G.5 synthetic assembler, both T0 replayers and the strict
train/dev reader. Actual sweep-2 input staging and the T1 hash-bound
production path remain with Compute. No real label partition was opened.

The full suite ran serially as `python -m pytest -q -p no:cacheprovider -rfE r1/tests`
on base `0b5b4b04d` and the exact simulated merge
`568e1872b314cbe95e37d54d40bc63730a28851e`. The merge tree matches
the delivery tree. Both used Python 3.12.8, pytest 9.2.0, torch 2.15.0,
the harness `9bb416805175149eb87b71f28d77530572aa4bce`, LightGBM off
the path and fresh temporary directories. Failure/error ID list SHA-256
`22e6590f94cef93c2374e460e7ee86bf070c12ccee98bc8a05e5194689ffbb65`.

**Decided alone.** Kept the preregistration-pinned SFT data builder
unchanged and reused it from a separate phase-2 caller. The manifest
records mean-one scaling of the twin weights for the exact training
partition. Kept label-free authority receipts separate from data bytes so
an allowed later PLAN append does not change the SFT manifest.
