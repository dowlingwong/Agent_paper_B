# `compute/20261213-10` — D.3c attempt-6 fix (a) pre-check: pinned digests unchanged, but the driver rejects materialized data (STOP for ruling)

**Task.** `compute/20261213-10` (D.3c engineering smoke), coordinator disposition of the
launch-05 STOP (14 Dec ~11:45): before choosing fix (a), report whether the canonical
node-spec digest, node-tree `start_code` and any dataset fingerprint change, and check all
nodes the eight campaigns bind for other escaping symlinks. **Status: diagnostic delivered;
STOP for coordinator ruling before fix (a); no attempt 6; bound node tree untouched.**
Engineering only.

**Bases at start.** `origin/main` `13d12cfcdd9f6821b33e51e923a5f603bbebda8c`;
`origin/coord/coordinator` `0c5d1852f53c32e4b0cbf249ca51cf1cecd88d7c` (heartbeat
`0a9a7b2cf` arrived during the round; no instruction change); `origin/coord/compute`
`75997fa316244bbfaf10b554f658c4525f781729`.

**Next action stated before the work.** Run a read-only TASL-2 diagnostic on the bound node
tree and a scratch materialized copy (no lease, GPU, model or protected read): scan
symlinks/hardlinks, recompute node-spec digest, `start_code`, `frozen_file_hashes`,
dataset manifest, `_validate_staged_node_tree` and `controller_v2_diff.pin_tree`. Report
old/new values and stop for ruling before modifying the bound tree or choosing a code route.

## Five lines

- **Bound tree untouched; only `mlgym_fmnist` is bound.** Launch-05 nodes = `["mlgym_fmnist"]`,
  seeds `79001, 79002`, arms `A0, A2, A3, A5` (eight campaigns). Full scan: exactly one
  symlink, `data -> /home/dowling/r1_tracks/t1_tasl/data/mlgym_fmnist`; zero hardlinked
  files; the resolved dataset has no symlinks and all four `.npy` files match its manifest.
- **No launch-spec pinned digest changes.** Canonical node-spec digest
  `65f229affedca7abcc0a78792053cf5fa3c8a1237bf683298faa03e674a152e9` and `start_code`
  `f2823aafbe3dd5ec35a3da15ac9ffde06977bf4e8f4546a4feb8e26a31a77eef` are identical in the
  current and materialized scratch tree and match launch-05 pins. Dataset manifest
  `data_manifest.json` is byte-identical (`24cb34483c5a23b4e7a198ac2840044171f2668d4f8cb3fe8b5e53ac69cadc32`,
  matches pin); all four file hashes match. Only `isolation.frozen_file_hashes` changes
  (17 entries, `data = link:...`, canonical `e379d158…` → 21 entries, five `data/...` file
  hashes, canonical `da2a9af7…`); it is computed fresh by driver/controller and is not a
  launch-spec pin.
- **Fix (a) clears the launch-05 controller STOP but STOPs the driver.** On the scratch
  materialized tree `controller_v2_diff.pin_tree` now PASSes
  (`498d6e0697443e7af9f13ba3f52ad48521371c856ebe5548393e334d471b05f7`; 32 entries), instead of
  the launch-05 escaping-symlink error. But driver `_validate_staged_node_tree`
  (`r1/c3/d3c_smoke.py:185-192`, called by `build_campaign_factory` line 1630, before any
  campaign in every arm including A0) **raises `SmokeStop: the staged FMNIST tree must keep
  data as an external symlink, not materialized bytes`**. `validate_runtime_files`
  (lines 1018-1023) also requires the bound snapshot policy (sha256 `cf5a3d38…`) to have
  `data_symlink: true` and `external_symlinks: true`. Therefore fix (a) is **not**
  no-code-change; it needs a newly reviewed driver commit (accept/validate materialized
  in-tree data and update snapshot-policy/copy/pin handling) or another ruled route. Per the
  card I did not pick (b), materialize the bound tree, or edit any pinned file.
- **No launch or lease.** No attempt 6, no GPU lease, no sidecar or proposer start, no model
  call. The per-arm value-free rehearsal gate and launch-06 binding/addendum G preparation
  wait on the ruling.
- **Evidence independently reviewed: ACCEPT WITH MINORS**, no blocking issue. The reviewer
  recomputed node-spec/dataset hashes locally and confirmed the driver contradiction against
  the pinned `d3c_smoke.py` blob; minor wording/hygiene items are listed below.

## Remote job and evidence

- Completed job: stable remote name / tmux session `d3c-attempt6-diag-20261214b` on TASL-2
  (pane pid 2186149), journal key `d3c-attempt6-diag-20261214b` recorded intent then
  submitted; root `/home/dowling/r1_tracks/d3c_attempt6_diag_20261214b`, log
  `/home/dowling/r1_tracks/d3c-attempt6-diag-20261214b.log`; script
  `diag_d3c_attempt6_node_tree.py` sha256 `bf1b32e6…`; interpreter torch312-np244
  (Python 3.12.16). Host `sha256sum -c SHA256SUMS` passed for the full output root (34
  entries, including the retained 54 MB scratch materialized variant).
- First attempt `d3c-attempt6-diag-20261214a` (pane pid 2185490; root
  `/home/dowling/r1_tracks/d3c_attempt6_diag_20261214a`) failed writing its summary because a
  `mappingproxy` was not JSON-serializable; log preserved as `failed-attempt-a.log`, its
  scratch root left untouched. Attempt b is the authoritative run.
- No diag session/process remains; TASL-2 GPU 402 MiB, no compute applications; only the old
  launch tmux `d3c-smoke-20261213b` remains (no running driver).

| Item | sha256 / value |
|---|---|
| Deliverable branch `compute-20261214-10-attempt6-node-diag` | `7d85d15f29b0916ee08dc87bf07d12eba55893b5` |
| `CAPTURE.md` | `133a396b823372ae7d3e55eea1e1033e334b1958936807bfbdc2fe00e78363b0` |
| `REVIEW.md` | `77613d4dd13647127b08a9ee31cc064f554b0559f402afbf327b6ed230c25e5b` |
| evidence `SHA256SUMS` | `8c8f29287ecd05609a52ef73c1703a9187c90aae33807af70e9d769af8e79b0f` |
| `diag-summary.json` | `b649032501978adcd60df4231236816bb4b242277e69bbacfd61960d76bb2602` |
| `diag.log` / `attempt-b-driver.log` | `350e673f…` / `c5c104a8…` |
| `failed-attempt-a.log` | `d22016a6…` |
| `remote-SHA256SUMS` | `c8e17625e70635608a118a4ecfee3e2877e2b37d0f8bd2e939f6e10b5c1789bd` |
| script `diag_d3c_attempt6_node_tree.py` | `bf1b32e6…` |
| node-spec canonical / raw file sha | `65f229af…` / `da8ea5ea…` |
| `start_code` (both trees) | `f2823aaf…` |
| dataset manifest | `24cb3448…` |
| snapshot-policy.json | `cf5a3d383edc08243e63a86901a9d65abf1632ec8b75f1bd9a8c55df785f19d9` |
| controller `pin_tree` current / materialized | error (escaping symlink) / `498d6e06…` |
| frozen hashes canonical current / materialized | `e379d158…` / `da2a9af7…` |
| launch-05 / runtime-05 / prior-attempts-v5 | `6ffe7c33…` / `c857b71b…` / `72e5d632…` |

## Tests and review

- Local `sha256sum -c evidence/SHA256SUMS`: 11/11 OK; script `py_compile` OK; no repository
  code changed, so no `r1/tests` suite was run.
- Independent review `REVIEW.md` sha256 `77613d4d…`: **ACCEPT WITH MINORS**, no blocking
  issue; central finding confirmed against pinned driver `95aeb575…` (also the blob at launch
  commit `c2bdf9aa`). Minors: (1) the script hashed all four node `.npy` files including
  `test_y.npy` to verify `data_manifest.json`, recording only digests and printing no values;
  "no protected read" means no sealed partition/tree (e.g. `/ceph/srv/dwong/paperb`) was
  opened; (2) the retained script's defaults still name attempt `a`, overridden at runtime
  for `b`; (3) attempt `a` is disclosed but its exact script revision was not retained (line
  numbers differ by one); (4) journal/job keys are reported explicitly here; (5) the
  "only `mlgym_fmnist`" claim rests on the launch spec (`nodes`/`instance_seeds`), not a scan
  of the parent `node/` directory; (6) the snapshot policy was found via the binding
  directory (runtime-05 has no `snapshot_policy_path` key).

## Decided alone

Used a new scratch copy and a new output root rather than materializing the bound node tree;
retried the diagnostic as attempt `b` after the attempt-`a` summary-serialization failure;
used torch312-np244; did not acquire a lease/GPU, start a model/sidecar/proposer, edit any
pinned file, or start attempt 6.

## Idle, running elsewhere and blocked

- **Idle:** TASL-2 (no Paper B job; GPU 402 MiB, no compute apps; only the old launch tmux
  shell `d3c-smoke-20261213b`); TASL-7 (GPU 48 MiB, no server/tmux/lock holder at the 11:03Z
  check); Ada (all eight cards carried foreign apps only; no Paper B process); deepthought
  (four TITAN X free, no Paper B job; HTCondor queue read returned no jobs at 11:03Z).
- **Running elsewhere:** none under Compute; no foreign process touched; standing pool watch
  read-only. No HTCondor submission, no new lease.
- **Blocked:** `compute/20261213-10` attempt 6 waits on the coordinator's ruling on the
  fix-(a) driver contradiction and a new reviewed launch commit/addendum G (plus the
  per-arm value-free rehearsal gate); `compute/20261213-13` budget-pilot readiness still
  waits on Local's accepted production scheduler integration and declaration pins (P1 Ada
  reservation not taken). Stale boot items `compute/20261126-00`, `compute/20261126-04`
  (kit c1) and G.1b remain superseded; nothing to apply.

## What the next round should check

1. `origin/coord/coordinator` for the ruling after this report and any new launch-06 card/
   addendum: do not materialize the bound tree or start attempt 6 before a published launch
   commit + addendum G; no retry of launch-05.
2. If a fix route is accepted, build the mandatory per-arm value-free rehearsal
   (A0/A2/A3/A5 × bound node/seed: pinned-tree walk, workspace build, run-cgroup create+join
   probe, file pins; no GPU/LLM) into Gate A, then fresh receipts/bindings, Gate B, fresh
   proposer last; report per-card held time (the 6.2 GPU-h threshold was already reported
   at 6.3733).
3. `compute/20261213-13` dependencies (Local integration on main and declaration pins) and
   Ada card occupancy; no pilot campaign until then.
4. Standing pool watch; Paper A/foreign jobs are not ours.

Branch: `compute-report-20261214-10-attempt6`.
