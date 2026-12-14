# D.3c attempt-6 fix (a) pre-check — node-tree symlink/materialization diagnostic

**Task.** `compute/20261213-10`, coordinator disposition of the launch-05 STOP (14 Dec ~11:45):
before choosing fix (a) (replace the `mlgym_fmnist/data` escaping symlink with a real in-tree
copy), report whether the canonical node-spec digest, the node-tree `start_code` and any dataset
fingerprint change, and check all bound nodes for other escaping symlinks. Engineering only; no
lease, no GPU, no model/LLM call, no protected read, no pinned file edited, bound node tree
untouched.

**Bases at start.** `origin/main` `13d12cfcdd9f6821b33e51e923a5f603bbebda8c`;
`origin/coord/coordinator` `0c5d1852f53c32e4b0cbf249ca51cf1cecd88d7c`;
`origin/coord/compute` `75997fa316244bbfaf10b554f658c4525f781729`.

**Next action stated before the work.** Run a read-only TASL-2 diagnostic on the bound node tree
and on a scratch materialized copy: scan symlinks/hardlinks, recompute node-spec canonical digest,
`start_code` (`_node_code_manifest`), `frozen_file_hashes`, dataset manifest, the driver's
`_validate_staged_node_tree`, and `controller_v2_diff.pin_tree`. Stop and report for ruling before
changing the bound tree or choosing a code-change route.

## Remote job

- Stable remote name / tmux session: `d3c-attempt6-diag-20261214b` on TASL-2 (pane pid 2186149;
  journal key recorded intent then submitted).
- Run root: `/home/dowling/r1_tracks/d3c_attempt6_diag_20261214b` (scratch materialized variant
  retained under `variants/materialized/node/mlgym_fmnist`).
- Script: `diag_d3c_attempt6_node_tree.py`, sha256
  `bf1b32e6f9989889d9f41aad7d332705a761b2edd31d9f0ec346d2e2c5fce8b9`; interpreter
  `d3c_smoke_20261213b/envs/torch312-np244/bin/python` (Python 3.12.16).
- First attempt `d3c-attempt6-diag-20261214a` failed in the script's summary write (a
  `mappingproxy` from `pin_tree` was not JSON-serializable). It made no remote changes beyond its
  own scratch root; its log is preserved as `evidence/failed-attempt-a.log`. Attempt b is the
  fixed script; remote root b is the authoritative evidence.

## Result — pinned digests and the fix-(a) contradiction

The bound node tree was **not modified**. All eight campaigns bind only `mlgym_fmnist` (launch-05
nodes `["mlgym_fmnist"]`, instance seeds `79001`, `79002`, arms `A0`, `A2`, `A3`, `A5`). The full
scan found exactly one symlink and zero hardlinked files in the bound tree:
`mlgym_fmnist/data -> /home/dowling/r1_tracks/t1_tasl/data/mlgym_fmnist`; its resolved directory
contains no symlinks and all four `.npy` files match `data_manifest.json`.

A scratch copy with `data/` materialized as a real in-tree directory (`shutil.copytree` with
`cp -a` semantics, no hardlinks) gives:

| Quantity | Current (external symlink) | Materialized scratch copy | Launch pin / verdict |
|---|---|---|---|
| canonical node-spec digest | `65f229affedca7abcc0a78792053cf5fa3c8a1237bf683298faa03e674a152e9` | same | **unchanged, matches pin** |
| node-tree `start_code` (`_node_code_manifest`) | `f2823aafbe3dd5ec35a3da15ac9ffde06977bf4e8f4546a4feb8e26a31a77eef` | same | **unchanged, matches pin** |
| dataset manifest `data_manifest.json` | `24cb34483c5a23b4e7a198ac2840044171f2668d4f8cb3fe8b5e53ac69cadc32` | same (in-tree copy byte-identical; all 4 files match) | **unchanged, matches pin** |
| `isolation.frozen_file_hashes` canonical digest | `e379d158218bd7dd867a69559f1f3cfe1e8505add3884843ec4c9aaa83e3bed0` (17 entries; `data` = `link:/home/dowling/r1_tracks/t1_tasl/data/mlgym_fmnist`) | `da2a9af720e36adee0b0bfb471ffdf3f7bb71babf4382b7fd06f376b0f5dea46` (21 entries; five `data/...` file hashes) | changed; **not a launch-spec pin** (computed fresh by driver and controller) |
| `controller_v2_diff.pin_tree` | **FAILS** `D3CContractError: escaping symlink is not allowed in a pinned tree` | **PASS** digest `498d6e0697443e7af9f13ba3f52ad48521371c856ebe5548393e334d471b05f7` (32 entries) | fix (a) clears the launch-05 A2 STOP |
| driver `_validate_staged_node_tree` | PASS | **FAILS** `SmokeStop: the staged FMNIST tree must keep data as an external symlink, not materialized bytes` | **fix (a) is NOT no-code-change** |

**Blocking finding for the coordinator ruling.** At the launch commit `c2bdf9aa`, the driver
requires the external `data` symlink in two independent places:
`r1/c3/d3c_smoke.py:185-192` (`_validate_staged_node_tree`, called by `build_campaign_factory` at
line 1630, i.e. before any campaign in every arm including A0), and
`r1/c3/d3c_smoke.py:1019-1023` (`validate_runtime_files`, requiring snapshot policy
`data_symlink: true` and `external_symlinks: true`). The bound `snapshot-policy.json` (sha256
`cf5a3d383edc08243e63a86901a9d65abf1632ec8b75f1bd9a8c55df785f19d9`) has both `true`. Thus
materializing `data/` as proposed in fix (a) would STOP in the driver before A0's first factory
build, even though it clears the controller's escaping-symlink error and leaves every launch-spec
pin (node spec, `start_code`, `dataset`) unchanged. Fix (a) therefore needs a new reviewed driver
commit (to accept/validate an in-tree materialized data directory and adjust the snapshot policy
and snapshot-copy/pin handling) or another ruled route. Per the card, no fix (b) or bound-tree
materialization was performed.

## Evidence

`evidence/diag-summary.json` holds the full per-tree facts (symlink/hardlink scans, digest inputs,
controller pin-tree digest/entry count, driver check results, data-manifest file checks, copied
launch/runtime/node-spec files). `evidence/SHA256SUMS` verifies the local bundle; the
`evidence/remote-SHA256SUMS` is the host seal (includes the retained 54 MB scratch variant).

Remote status: TASL-2 has no Paper B job, GPU 394 MiB/no compute app, `gpu0.lock` not held by a
Paper B process; TASL-7 no proposer/server; Ada has only foreign processes; deepthought has no
Paper B job and no `dwong` HTCondor job. The diagnostic also confirmed tmux `d3c-smoke-20261213b`
is the old launch shell (not a running driver).

## Tests and review

Read-only diagnostic, no repository code changed (no `r1/tests` suite required).
`sha256sum -c evidence/SHA256SUMS` passes locally; on the host `sha256sum -c SHA256SUMS` passed
for the full output root (including the retained scratch variant). Independent review:
`REVIEW.md` (see report on `coord/compute` for verdict and hash).

## Decided alone

Chose to copy the bound node tree into a new scratch root and compute both trees rather than
touch `/home/dowling/r1_tracks/d3c_smoke_20261213a/node`; chose `shutil.copytree(symlinks=True)`
then materializing only the scratch copy; chose the torch312-np244 interpreter; did not acquire
the GPU lease or start the sidecar/proposer.
