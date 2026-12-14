# Independent review — D.3c attempt-6 node-tree diagnostic

**Reviewer:** independent reviewer (d3c-attempt6-diag-reviewer), Paper B Compute
**Date:** 2026-12-14
**Scope / read-only note:** Reviewed the deliverable at `reports/20261214-10-attempt6-node-diag/`
against the local worktree and the pinned driver source only. No SSH, no network, no
credentials, no lease/GPU/model/LLM, no modification to any deliverable evidence file or
to the bound node tree. The only file written is this `REVIEW.md`.

## Verdict

**ACCEPT WITH MINORS** — no blocking issue. The central finding is confirmed against the
pinned driver source, and the local evidence bundle verifies cleanly. The minor items below
are disclosure/hygiene qualifications, not contradictions of the finding.

## Bundle integrity and local recomputation

`sha256sum -c SHA256SUMS` in `evidence/` passes for all 11 listed files (exit 0).

Independently recomputed locally:

| Check | Expected | Recomputed | Result |
|---|---|---|---|
| `node_spec.json` canonical digest (`json.dumps(sort_keys=True, separators=(",",":"), ensure_ascii=False, default=str)`) | `65f229affedca7abcc0a78792053cf5fa3c8a1237bf683298faa03e674a152e9` | `65f229affedca7abcc0a78792053cf5fa3c8a1237bf683298faa03e674a152e9` | match |
| `node_spec.json` file sha256 | `da8ea5ea...` | `da8ea5eacd3ae279acf3da00e21ca072b45022006a1548559fc5da2da7918c94` | match |
| `dataset_manifest.json` sha256 | `24cb3448...` | `24cb34483c5a23b4e7a198ac2840044171f2668d4f8cb3fe8b5e53ac69cadc32` | match |
| `launch-05.json` `node_spec_sha256.mlgym_fmnist` | `65f229af...` | `65f229aff...` | match |
| `launch-05.json` `pins.start_code` | `f2823aaf...` | `f2823aafbe3dd5ec35a3da15ac9ffde06977bf4e8f4546a4feb8e26a31a77eef` | match |
| `launch-05.json` `pins.dataset` | `24cb3448...` | `24cb34483c5a23b4e7a198ac2840044171f2668d4f8cb3fe8b5e53ac69cadc32` | match |
| `snapshot-policy.json` `data_symlink` / `external_symlinks` | `true` / `true` | `true` / `true` | match |
| script sha256 vs CAPTURE printed value | `bf1b32e6...` | `bf1b32e6f9989889d9f41aad7d332705a761b2edd31d9f0ec346d2e2c5fce8b9` | match |
| pinned driver `r1/c3/d3c_smoke.py` sha256 | `95aeb575...` | `95aeb575913005ec4b42add79f16e74fbb2542b286e3b48ccb0fb0b07594b525` | match (also matches the blob at launch commit `c2bdf9aa`) |

Summary/log consistency: `diag-summary.json` commits (`paper_head` `c2bdf9aa...`,
`harness_head` `100dd560...`, both clean), node path
(`/home/dowling/r1_tracks/d3c_smoke_20261213a/node/mlgym_fmnist`), checks
(`controller_pin_tree` error, driver validate pass/fail), and digest fields agree with
`diag.log` / `attempt-b-driver.log` and `launch-05.json`. The `remote-SHA256SUMS` base-file
entries (8 files) exactly match the local file hashes; the 27 retained materialized-variant
entries cannot be re-verified locally, by design (host seal only). `remote-SHA256SUMS` itself
is not listed in local `SHA256SUMS` (self-seal), which is expected.

## Central finding — confirmed

At launch commit `c2bdf9aa8d2b6072f76d903c53140727d22e0ed5` the driver
`r1/c3/d3c_smoke.py` (blob sha256 `95aeb575...`) does require an external `data` symlink in
two independent places:

1. `_validate_staged_node_tree` (defined line 185) at lines 187–192:
   `data = root / "data"`; `if not data.is_symlink(): raise SmokeStop("the staged FMNIST
   tree must keep data as an external symlink, not materialized bytes")`; then requires the
   resolved target to be an external dir. It is called from `build_campaign_factory`
   (defined line 1606) at line 1630, i.e. before any campaign in every arm including A0.
2. `validate_runtime_files` at lines 1018–1023 requires snapshot policy
   `code_only_snapshot is True`, `data_symlink is True`, `external_symlinks is True`, and
   `dataset_manifest_sha256 == pins["dataset"]`; the bound policy has both flags true.
   `validate_runtime_files` is called from `build_campaign_factory` at line 1615, before
   line 1630.

Therefore a materialized in-tree `data/` directory would STOP with the recorded `SmokeStop`
at line 188–189, even though:
- the canonical node-spec digest (`65f229...`), `start_code` (`f2823aaf...`), and dataset
  manifest (`24cb3448...`) are unchanged (confirmed in `diag-summary.json` and by the local
  recomputation above; `_node_code_manifest` explicitly skips the root `data` entry at
  line 146, so the code manifest is identical);
- `isolation.frozen_file_hashes` is recomputed fresh at driver line 1634 and does change:
  17 entries with `data = link:/home/dowling/r1_tracks/t1_tasl/data/mlgym_fmnist` and
  canonical digest `e379d158...` for the current tree, versus 21 entries with five
  `data/...` file hashes and canonical digest `da2a9af7...` for the materialized variant.
  As CAPTURE states, this is a derived value fed to the runner (`WorkingCopyRunner` at
  line 1655), not a launch-spec pin.

The table in `CAPTURE.md` is thus accurate, including its conclusion that fix (a) clears
the controller's escaping-symlink STOP but is **not** no-code-change: it would trip the
driver's staged-tree validation before the first campaign factory build.

## Minor findings / limitations

1. **Dataset read qualification.** The script does not modify the bound tree, does not take
   a lease, does not touch the GPU or load a model, and makes no LLM/network call (only
   `git rev-parse`/`git status` subprocesses; all writes are under `--out`). However,
   `data_manifest_check` follows the `data` symlink and SHA-256-reads all four dataset
   `.npy` files, including `test_y.npy`, and the materialized variant hashes them again.
   `CAPTURE.md`/the script docstring say "no protected read"; if the sealed Fashion-MNIST
   test labels count as a protected partition, that statement should be qualified: the
   script read the test features/labels only to hash them against `data_manifest.json`, and
   no label contents are written to the report. Everything else in the no-protected-read
   claim is consistent with the code reviewed.
2. **Stale attempt-a defaults in the retained script.** The evidence script still has
   `REMOTE_NAME = "d3c-attempt6-diag-20261214a"` and default `--out ...20261214a`, while
   the authoritative run and summary are attempt `b` (`--out`/`--remote-name` must have been
   overridden on the command line). This is harmless for the evidence but is a hygiene
   blemish for a script described as the fixed attempt-b script.
3. **Attempt-a disclosure and fix not fully shown.** Failed attempt a is properly disclosed
   in `CAPTURE.md` and `failed-attempt-a.log` (mappingproxy TypeError in the summary write,
   rc=1; it reached the variant facts and created only its scratch root). The traceback
   line numbers (324/344) differ by one from the retained attempt-b script (323/343),
   consistent with a one-line fix, but attempt a's script revision itself is not retained,
   so the exact fix cannot be inspected locally.
4. **Job key is only described, not recorded.** The remote output root
   (`/home/dowling/r1_tracks/d3c_attempt6_diag_20261214b`), remote name/tmux session,
   pane pid `2186149`, and the task/remote-name are recorded (CAPTURE, summary). The
   actual journal/job key value is not reproduced — CAPTURE says only "journal key recorded
   intent then submitted". If the coordinator requires the literal job key in the evidence,
   this is the one recording gap.
5. **"Only `mlgym_fmnist` node" is supported by the launch spec, not by a parent-dir scan.**
   The script scans only the given `--node-dir` (`node/mlgym_fmnist`); it does not enumerate
   the parent `node/` for other node directories. `launch-05.json` pins `nodes:
   ["mlgym_fmnist"]` and `instance_seeds` only for `mlgym_fmnist` (4 arms × 2 seeds = eight
   campaigns), which supports the binding claim. Within the bound tree, the scan claim
   (exactly one escaping `data` symlink, zero hardlinked files, no other symlinks) is
   supported by `diag.log` and `diag-summary.json`.
6. **Minor null field.** `comparison.snapshot_policy_path` is `null` because
   `runtime-05.json` has no `snapshot_policy_path`; the script's binding fallback found
   `launch-binding/launch05/snapshot-policy.json` and recorded its path, sha256
   (`cf5a3d38...`), and content in `summary.snapshot_policy`. Not a gap, but the null can
   confuse a reader.

## Verified file sha256s

| File | sha256 |
|---|---|
| `evidence/SHA256SUMS` | `8c8f29287ecd05609a52ef73c1703a9187c90aae33807af70e9d769af8e79b0f` |
| `evidence/diag-summary.json` | `b649032501978adcd60df4231236816bb4b242277e69bbacfd61960d76bb2602` |
| `CAPTURE.md` | `133a396b823372ae7d3e55eea1e1033e334b1958936807bfbdc2fe00e78363b0` |
| `evidence/diag_d3c_attempt6_node_tree.py` | `bf1b32e6f9989889d9f41aad7d332705a761b2edd31d9f0ec346d2e2c5fce8b9` |
| `evidence/node_spec.json` | `da8ea5eacd3ae279acf3da00e21ca072b45022006a1548559fc5da2da7918c94` |
| `evidence/dataset_manifest.json` | `24cb34483c5a23b4e7a198ac2840044171f2668d4f8cb3fe8b5e53ac69cadc32` |
| `evidence/snapshot-policy.json` | `cf5a3d383edc08243e63a86901a9d65abf1632ec8b75f1bd9a8c55df785f19d9` |
| `evidence/launch-05.json` | `6ffe7c3350388ed773a80bb043cc651538ff82f7591d04ea09dff9cb9dc4b838` |
| `evidence/runtime-05.json` | `c857b71b4ccd04df12d9dc7f6d4d9433ba565cd8139eb9864224e224b9f0a594` |
| `evidence/diag.log` | `350e673f525318ceb0bda0bfabb76d24314ee63648f199b233d1209e096d522e` |
| `evidence/failed-attempt-a.log` | `d22016a6e13345e091da2a910d6739b0478f9ae3080e3f83995e73f9bc99bf3f` |
| `evidence/attempt-b-driver.log` | `c5c104a86a76e9810084402c5c423a112f5fc3bb130b85c5697fdc7a9a92ad74` |
| `evidence/prior-attempts-v5.json` | `72e5d632c2d788754baff08a80900830214c655e7674a0397db6e88557fd5fea` |
| `evidence/remote-SHA256SUMS` | `c8e17625e70635608a118a4ecfee3e2877e2b37d0f8bd2e939f6e10b5c1789bd` |
| `r1/c3/d3c_smoke.py` | `95aeb575913005ec4b42add79f16e74fbb2542b286e3b48ccb0fb0b07594b525` |
