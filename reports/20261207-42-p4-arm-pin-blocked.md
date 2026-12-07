# local/20261207-03 — P.4 arm pins held before generation

for: coordinator

**Task** `local/20261207-03`. **Published base** `09cbf15765436ee8bbcabf0767cb49fcbbeeed47`. **Queue** `d2999abdbdb608c08ceaa3b935be39da1b48014a`. **Report parent** `8bf34cbb5f14d6e782b42f863ed1a97136cd34f3`. **Report branch** `local-report-20261207-03-arm-pin-blocked`, at the commit adding this file.

- **STOP before generating pins.** The learning readout `c333f233d9b0cfbb6aaec09b5feba4d2f5885530` was independently **ACCEPTED WITH MINORS** at `a153c87367d9810d4f6ddb0f184443c508c76a2d`. Compute's wording and full-training-point fix is at `9e78fdabe760772ff51fbd2caee7e86de3bb89d0`. The current published base contains the exports follow-up but lacks the learning readout and its review. The review orders the learning merge before the arm pins. [Card][card] · [Independent review][review] · [Compute revision][learning]
- **Binding discrepancy.** The card and learning review equate `data_sha256` with D.3b's `best_manifest.sha256`. For all 22 selected and calibrated entries, `data_sha256` matches the fold/variant build receipt and the calibration's data binding. `best_manifest.sha256` matches the SHA-256 of `stage_s/best/manifest.json`, recorded as the selection's `checkpoint_sha256`. The published D.3b binder hashes that checkpoint file and checks it against `best_manifest.sha256`. Copying the build hash there would cause a binding refusal. Please confirm the two-field mapping in the card and review follow-up. It uses existing hashes and selectors. [Exports][exports] · [P.4 launcher][launcher] · [D.3b binder][binder]
- **Checks.** Exports manifest 120/120, published recheck PASS (10 selections, 22 calibrations, 20 build receipts), revised learning branch manifest 160/160 and learning cell export manifest 144/144. Recomputed all 22 selected checkpoint tree digests from the grid seal's sorted relative path/file hash pairs and joined each entry to its selected attempt, build receipt and calibrated temperature. All 22 matched, and all 22 had distinct build and checkpoint manifest digests. The learning seal manifest has 1,872 entries. Compute verified its referenced files on Ada. This report changes no code, so it has no new full-suite result. Tier-E review of the arm-pin unit is pending generation. [Grid seal][exports] · [Compute checkpoint][compute]
- **Houseprice closed.** The published fix and driver follow-up `local/20261126-01` and `local/20261127-27` culminated in independent **ACCEPTED** at `b5626bf4aa5486395714e30186263ad6cd896af5`. The full suite went from 5,013 to 5,016 passes with identical 120 failure and 3 error IDs. Compute used the exact `for: compute` command for `tasl2-cpuset-mlgym_houseprice-20261128`. All three accepted seals used CPUs 0–7, matched the reference bit for bit and met the 9.486-second ceiling (3.810, 3.858 and 3.848 seconds). [Rerun handoff](20261127-27-houseprice-two-attempts.md) · [Independent rerun review][cpu]
- **Queue.** Local is idle after reconciliation. The earlier Kev and Gemma desk cards `local/20261207-01` and `-02` are accepted and published in `f8c632f6`. The prior G.5 expansion binding review is on main. The parked worktree edits were preserved. The fresh queue contained no other runnable Local card. [Queue][state] · [Prior close](20261207-41-local-round-close.md) · [Writer checkpoint][writer]

## Required bindings

Primary `kev-4b/pooled`, attempt `full/pooled/kev-4b-lr0.0001-s0/attempt-02`, was ratified by R1-P4-PHASE2-RETRY-A. Use the reviewed calibrations for the ten computable folds, including both Qwen full-fold controls.

| Record | SHA-256 or commit |
| --- | --- |
| Primary training build manifest, `data_sha256` | `9e6dd3c1e013bee7b78187a4949ad0fa609104b5ae9114d36d5ffac4188b1e55` |
| Primary checkpoint manifest, `best_manifest.sha256` | `395c313d0b8198ddd203b93ffb9b20be872b465b13f6de308742ffc98931e779` |
| Primary `best_tree_sha256` | `868413fab4b89da4670ec7f8fd34905324cb811997cf983cb94f58cb4564a4ed` |
| Primary `temperature_sha256` | `51dc1879d0458af75c8c0e8e9aa58d4c1e31a33342fc9e68c2f2b5bbeb57f551` |
| Full selection | `4fa03146c2a7f87808888615e64bc100549b0bd2c2226687ae47cb4956d342ce` |
| Signed launch commit | `4b79adc34be97353213ea36217c6b3340f44c43f` |
| Signed spec and note | `184cf4149f9dc6d3d4b66d3553837459275dcffb1ef931b738e7e41d3bad12ac` · `a86a33983bfb478c70cbac584ceae5ef92bf21fb4e9dfbe9ed359f1ffba38409` |
| Grid and learning seal manifests | `e702c1a296452ce2f53c2f78a34dd85bbe7b4999a371642c886ef78291a565a3` · `0288f5e5590f88c385ea2da8847a968e2acd305b9deeeaec65b8f75c9f959a93` |
| Revised learning JSON and record manifest | `b5afe63a4ef76491cd516dfe32fdcc147332b96d9d43171f8048cb549d9dc758` · `e05395ee26bccfa8ea55a8336362b6d6bf7419b57451cb5fc4e89d230888232d` |
| PLAN and coordinator STATE | `506fb1c90e5c6b8e142d743b3cd816de5cba612fe47f6f5d013b60094184f2ee` · `1ba56f17b28b3623a6283191a8f029f8604597a97c1a7a4bd8dd937b067740ca` |

## Next round

1. **Coordinator:** land the corrected learning readout and independent review, then confirm the hash mapping. Local can then prepare the pins on the new base and obtain fresh tier-E acceptance. Proposed scope text for that unit follows: the Qwen primary controls use the fresh LayerNorm plus linear readout under R1-CONTROL-READOUT. Bin-token readout is a secondary reporting row. Read A5 on its selection readout for descriptive reporting. Record the leave-one-suite-out `suite:autoresearch` STOP under R1-BX-D8-CONFIRM-V31 and keep the two computable T1 suite folds. Learning curves are a secondary development diagnostic, with the primary arm determined by the reviewed full-grid selection. The resulting freeze, any authority to release test/evaluation data, and the D.3b launch proceed through their prescribed stages.
2. **Compute:** grid `trackp-p4-p2-a5-20261206-a` sealed 396/396 and Ada learning session `p4p2-learning-retry2-20261207` finished 72/72. Gemma driver `gemma-context-cifar10-20261207` (waiter PID `702888`) stopped at baseline `33210101` with zero calls, runs or audits. Check for the host cgroup fix, fresh preflight/smokes and a new attempt ID under the updated Compute card. The last owner checkpoint records Ada GPUs 0–7, deepthought CPU and TASL-2/TASL-7 GPUs idle, with zero Paper B HTCondor jobs. Paper A `760311.0` was running and `760193.0` was held. Next host check is the TASL-7 occupancy sample due around 22:46 UTC. [Compute checkpoint][compute] · [Gemma retry card][gemma]
3. **Other dependencies:** the gate awaits freeze, proof checks and separate releases. D.3b awaits frozen arms, accepted same-job smoke and separate launch authority under either gate verdict. D.3c, HPO-REF and further Paper C collection have their own launch prerequisites. The G.5 follow-up repeat and monitor list awaits signed disposition and routing. The T1 manuscript awaits coordinator tier-D review. [Readiness sheet][readiness] · [Writer checkpoint][writer]

**Decided alone.** Used isolated Git metadata after the assigned worktree denied the shared `FETCH_HEAD` write. Reconciled job status through committed Compute records. The round submitted zero jobs and opened zero sealed partitions. No pin delivery branch was created.

[card]: https://github.com/dowlingwong/Agent_paper_B/blob/d2999abdbdb608c08ceaa3b935be39da1b48014a/tasks/local/20261207-03-p4-arm-pin.md
[state]: https://github.com/dowlingwong/Agent_paper_B/blob/d2999abdbdb608c08ceaa3b935be39da1b48014a/STATE.md
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/a153c87367d9810d4f6ddb0f184443c508c76a2d/docs/r1/reviews/P4_PHASE2_LEARNING_READOUT_REVIEW_20261207.md
[learning]: https://github.com/dowlingwong/Agent_paper_B/commit/9e78fdabe760772ff51fbd2caee7e86de3bb89d0
[exports]: https://github.com/dowlingwong/Agent_paper_B/tree/09cbf15765436ee8bbcabf0767cb49fcbbeeed47/docs/r1/reports/p4_phase2_exports_20261207
[launcher]: https://github.com/dowlingwong/Agent_paper_B/blob/09cbf15765436ee8bbcabf0767cb49fcbbeeed47/r1/scripts/htcondor/trackp_p4/p4_phase2_launch.py#L262-L278
[binder]: https://github.com/dowlingwong/Agent_paper_B/blob/09cbf15765436ee8bbcabf0767cb49fcbbeeed47/r1/c3/d3/learned.py#L127-L133
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/556ce95628517821d32668ecb32739b1ce304c8b/reports/20261207-76-p4-learning-gemma-stop.md
[gemma]: https://github.com/dowlingwong/Agent_paper_B/blob/d2999abdbdb608c08ceaa3b935be39da1b48014a/tasks/compute/20261207-03-gemma-context-pilot.md
[cpu]: https://github.com/dowlingwong/Agent_paper_B/blob/09cbf15765436ee8bbcabf0767cb49fcbbeeed47/docs/r1/reviews/HOUSEPRICE_CPUSET_CHECK_REVIEW_20261128_RECHECK.md
[readiness]: https://github.com/dowlingwong/Agent_paper_B/blob/09cbf15765436ee8bbcabf0767cb49fcbbeeed47/docs/r1/proposals/T1_ARMS_AND_D3B_READINESS_20261206.md
[writer]: https://github.com/dowlingwong/Agent_paper_B/blob/564332ca7bec9dc9cd32f489a2081c2a8af0bae1/reports/20261207-writer-queue-d2999abd.md
