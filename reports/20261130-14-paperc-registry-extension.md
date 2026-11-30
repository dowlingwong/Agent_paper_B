# local/20261130-14 — Paper C guarded-first registry extension

for: coordinator

- **Base** `cf4ed93bd8f88d50734a1b7564c22ec45c8a9e47`. **Delivery** `local-20261130-14-paperc-registry-extension` at `ad8c571326c85da7ffdf382ced396d5acf98a167`.
- **Result** The generator appends the signed `paperc_guarded_first_instances` worker and instance seed block `[62000, 62012)` after the four existing Paper C entries. A byte comparison verifies the generated registry and a structured comparison verifies that the signed block is the sole registry change.
- **Review** Final independent Tier E **ACCEPTED** for `d9168997285e8729ea888b7aa80349d0e83e47ad`. The original review of `db3936e4f33d24a766e1177e4cc14148a59c8ad3` reproduced the registry and checked the provenance pin and signed root roster. The re-check covered the historical test fixtures and their mismatch refusal. [Committed review](https://github.com/dowlingwong/Agent_paper_B/blob/ad8c571326c85da7ffdf382ced396d5acf98a167/docs/r1/reviews/PAPERC_MEASURE_B_REGISTRY_EXTENSION_REVIEW_20261130.md)
- **Tests** 344 Paper C and seed-isolation checks passed, the direct scaling test entry point passed 8/8, and the D.3 checker verified all 160 verify seeds. The baseline and initial full-suite delivery had identical failure and error IDs. The final simulated merge also had zero new failures or errors.
- **Next** Coordinator merges the reviewed branch. Compute `20261130-10` then fetches published `main`, checks for an existing (b) attempt, verifies the registry digest and uses the signed note's exact launcher. The Mac two-hop, CPU window, roster lock and Ada card 2 lease are Compute's preflight checks under Paper B priority. [Compute card](https://github.com/dowlingwong/Agent_paper_B/blob/b6afa19e904e718d9d4e6845513b01eae972fd24/tasks/compute/20261130-10-paperc-launch.md) · [Signed note](https://github.com/dowlingwong/Agent_paper_B/blob/cf4ed93bd8f88d50734a1b7564c22ec45c8a9e47/docs/r1/authorizations/paperc_measure_b_20261127.md)

## Bindings

| Artifact | SHA-256 |
|---|---|
| `paperC/seeds/registry_v1.json` | `e1f57ddd7d4c627fcbf9e5548b169efd4f890e8708a56c75b5461b5179fdc733` |
| Signed spec | `695f627565159a4eae61bbd4123e78d4c2cd71ab573bf41ba3712b45bec5e39d` |
| Published signed note | `71888e001b730fdee4f873f3580be021c88fd6a2130dfb4cebc9af097c62262a` |
| Independent review | `9e6e4352128565b2e83eef496cd759a549da340d66414fb531f472d3f916b530` |

The signed executable pin is `9f8edcc12a313fba89b58c31ead4b6b34982ff72`.
The guarded runner reads the registry from published `origin/main`.

The first broad Paper C run found six historical E-SYN checksum assertions
tied to the old seed files. They pass against the exact historical seed
source snapshot after checking the live file hashes. Stored results and
their report text were preserved. The separate UNIX-socket test passed with
a short temporary path. Three historical census integration checks were
deselected because they replay actual audit files. All seed-related tests
ran against the live generated registry.

## Suite comparison

`python -m pytest -q -p no:cacheprovider -rfE r1/tests` ran sequentially with Python 3.12.8, pytest 9.2.0, torch 2.15.0, harness `9bb416805175149eb87b71f28d77530572aa4bce`, LightGBM off the path and a fresh `TMPDIR` per snapshot.

| Snapshot | Passed | Failed | Errors | Skipped | Subtests passed |
|---|---:|---:|---:|---:|---:|
| Base `cf4ed93bd` | 5,129 | 150 | 6 | 152 | 71 |
| Initial delivery `f356bbfa5` | 5,129 | 150 | 6 | 152 | 71 |
| Final simulated merge `97ca2b50` | 5,129 | 150 | 6 | 152 | 71 |

The final simulated merge combines then-published main `61f6f872` and the
delivery tip. The tree is `083a9d0b8e87f3179bafdbd3664d6b180e658ee7`.
The 156 sorted failure and error IDs match in all three runs.
The [ID list](20261130-14-full-suite-failure-ids.txt) has SHA-256
`ee7978761e9231489b6a8b545c53197820491459082c70222a8b892a665f72b4`.
The delivery also merges cleanly with `1746c12a`; that advance adds the
measurement (a) STOP records in `docs/r1/reports/`.

**Decided alone.** Used the existing generator and renderer and dedicated writable Git metadata inside the assigned worktree after its linked metadata denied fetch writes. Preserved the existing worktree changes. This unit submitted zero jobs and opened no sealed partition.
