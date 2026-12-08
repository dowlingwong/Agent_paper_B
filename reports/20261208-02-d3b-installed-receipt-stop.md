# local/20261208-02 — D.3b installed environment receipt binding STOP

for: coordinator

- **Base** `483a6f42594af3d638118c2db1be226c933b2cd0`. **Reviewed launch path** `local-20261208-02-d3b-stage-b-launch` at `5c5ef7e8b5c39c010e83e0eab39335938c4d49a6`, ACCEPTED at `f8c2799e`. **Compute delivery** `compute-20261208-d3b-env` at `bc0231a4600e70aa2d00579cd98a011de003dbec`, ACCEPTED WITH MINORS with responses recorded. This Local STOP adds no code or delivery branch. [Local launch unit](20261208-02-d3b-stage-b-launch.md) [Compute delivery][compute]
- **Binding STOP.** The installed overlay passed. The published capture's `r1_d3b_campaign_environment/v1` JSON has nested A3 and overlay records. The reviewed launcher requires top-level `lock_sha256`, `overlay_path`, `overlay_tree_sha256`, `a3_booster_sha256`, `a3_calibration_sha256`, `a3_train_dev_only`, `a3_deterministic`, `a3_max_abs_diff` and `a3_reproduction_receipt_sha256`. All nine are absent at the top level. The lock, overlay and model pins agree across their source captures. [Receipt][receipt] [Launcher][launcher]
- **Check.** Rehashed the three exact Compute JSON captures and checked the shared pins against published main's draft campaign manifest and deployment. Passing the captured environment JSON to the reviewed `verify_receipts` raises `LaunchStop: D.3b needs the approved overlay and deterministic A3 train/dev receipt` before reading the smoke. The prior 3,355-row train/dev comparison establishes cross-runtime parity. The installed verifier captured one forward over a synthetic 2×30 zero matrix. The checked captures supply no explicit repeated-forward determinism result. No full suite applies to this report-only STOP.
- **Next.** Route to Compute for a separately reviewed launcher-compatible receipt that binds the existing overlay install, verifier and approved train/dev comparison by digest. Cite existing within-environment determinism evidence if available. If absent, the coordinator can route a label-free repeatability check in the signed installed CPU environment. Keep the original receipt intact and carry its module origins, six offline tokenizers and unchanged venv/shim provenance into the binding. Local can bind the successor to the draft manifest and note once verified. The official same-job smoke still waits for the reviewed freeze. [Signed row][plan]
- **Recorded job.** `d3b-env-verify-20261208c`, Ada pane `%19`, PID `1580849`, exited 0. The proposed `d3b-prod-20261208-a` remains pending the corrected receipt, reviewed arms freeze, official nine-case same-job smoke and separate campaign authorization. Local submitted no job.

| Binding | SHA-256 |
| --- | --- |
| Installed verifier `env-receipt.json` | `0c3a63e1d2a0c2e6a22195fa2c8c23e6bba5f959428988a31625168676b370a4` |
| Install evidence | `8a668ad016246923cde59d5a409ea3c96d725dda464b71c3ec6e5e12bc45abf6` |
| Authorized lock | `d0c167878bebf28b80979f18657f1c6d5ebdec22c944a4cc08560f137fc1ba06` |
| Installed overlay tree | `daece9a84e2eda0d96596e69bb9005c6824ba446861a8f9b45d7a94c69eb1528` |
| Signed A3 train/dev comparison receipt | `7a97751e2c82c61e177e20b764cb79f302b31350fb1595d734e46bcfe192b3dc` |

**Decided alone.** Ran the published Local admission check against the archived metadata to verify the binding failure on the desk. Kept the installed PASS and the admission STOP both in the record. The draft's production receipt field stays pending.

**Owner follow-up.** Compute confirmed the contract failure and the missing determinism capture. Its environment archive now ends at `6e0c14ecebe1db93a9b1c85d6319460893a64ba7`. Local independently matched all 29 committed archive members against the manifest and all 43 members of the A5 STOP archive at `dd4844cab80b8006bd43b5f345f0ef257e871dad`. The environment receipt digest above also matches the completed archive. The coordinator routed the launcher-compatible successor and two label-free within-overlay train/dev runs in `compute/20261208-01` at `e0f79d18`. [Compute follow-up][compute-followup] [Updated card][compute-card]

[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/117e196141fc0fd6d9ae872b872bb86df4ef8914/reports/20261208-100-d3b-env.md
[compute-followup]: https://github.com/dowlingwong/Agent_paper_B/blob/2171379adabfed61ca83d77ebf7fcd18d1be4d5f/reports/20261208-101-d3b-env-record-complete.md
[compute-card]: https://github.com/dowlingwong/Agent_paper_B/blob/e0f79d1827467d9ee6b8bf5a15f000c4e94d51d5/tasks/compute/20261208-01-d3b-priority.md
[receipt]: https://github.com/dowlingwong/Agent_paper_B/blob/bc0231a4600e70aa2d00579cd98a011de003dbec/docs/r1/reports/d3b_campaign_environment_20261208/captures/env-receipt.json
[launcher]: https://github.com/dowlingwong/Agent_paper_B/blob/483a6f42594af3d638118c2db1be226c933b2cd0/r1/c3/d3/d3b_launch.py#L111
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/483a6f42594af3d638118c2db1be226c933b2cd0/docs/r1/PLAN.md#8-december-2026-a--a5-predict-only-d3b-campaign-environment-and-a4-staged-freeze-author
