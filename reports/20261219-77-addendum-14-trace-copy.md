# compute/20261219-77 addendum 14 — verified raw-trace copy (staged; exact Mac path blocked by worker sandbox)

- **Task ID / base.** `compute/20261219-77` addendum 14 (CPU/copy only; no GPU, lease, model call,
  submission or protected read), coordinator `f684e75bd93b7456568fe8c62d5a6321ba07cc03`,
  base `origin/coord/compute` `d809d1c33c744157b33d0b4eccd605a4bafa5161`, research `main`
  `3c2aeae8bccafa124b7fd19142f0010e8a2bc41a`. **Pause/holder checked:** `PAUSED` absent;
  `.work-edits/paperbc-flow/ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched
  `COORDINATOR` names the same holder; queue RUNNING. **Remote state checked before action:**
  prior pilot job `pbc-20261219-77-pilot-01` on TASL-7 is terminal (exit 0, report addendum 13);
  no own `pbc-20261219-77` process remains; no new submission or intent. `-63` untouched.

## Result (five lines)

- **Exact requested destination could not be created under the worker sandbox.**
  `mkdir -p /Users/wongdowling/Documents/agent_paper_B-workers/.coordinator-inputs` failed with
  `Operation not permitted` (`[sandbox: file access denied under workspace-write mode]`);
  escalation to `danger-full-access` required approval but no approval channel was available.
  This is the only held operation; no integrity or data loss occurred. No bypass was attempted.
- **A full verified copy was staged inside the allowed state directory.**
  Staged copy path:
  `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/pbc-20261219-77-pilot-01/out`.
  Copy receipt:
  `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/pbc-20261219-77-pilot-01/copy-receipt.json`
  (sha256 `d6e13a936ac368eae1dab38fd9185ddbbccdbc132d8581d996e721249a701b7e`), published at
  `reports/20261219-77-addendum-14/copy-receipt.json`.
- **Verification against the manifest passed.** Published `reports/20261219-77-addendum-13/trace_manifest.json`
  sha256 `4577996050c30cf03d7d43b81897e0c761f7449a50f1582213c8317e5b6ca7a3` equals the manifest
  present on TASL-7 at `/home/dowling/r1_tracks/pbc-20261219-77-pilot-01/trace_manifest.json`;
  internal `files_sha256` = `4e59980d4164c83bd0386ab845f691968c21850263a9054ec8fbe990653a6770`.
  Copied **1,667/1,667** files, **12,252,551** bytes: **0** SHA-256/size mismatches, **0** missing,
  **0** extra.
- **Only `checkpoint.pt` binaries were excluded.** **64** excluded files, **151,411,008** bytes;
  every excluded path, byte count and manifest SHA-256 is listed in the receipt, and none is
  present in the copy. Manifest totals reconcile: 1,731 files / 163,663,559 file bytes =
  1,667 copied + 64 excluded. (The addendum-13 `raw-tree-digest.txt` total 164,716,231 includes
  257 directory entries × 4,096 B = 1,052,672 B; the file-byte sum matches the manifest.)
- **No other reads.** Only read-only listing/hash copy from TASL-7; no outcome values or JSON
  contents examined, no GPU/lease, no retry/resubmission.

## Changed inputs, decisions, delivery and next

- **Changed inputs:** `-77` addendum 14 at coordinator `f684e75b`; `-77` pilot terminal report
  `d809d1c33`; manifest unchanged.
- **Decided alone:** staged the verified copy under the allowed `.compute-supervisor` state path
  after the exact `.coordinator-inputs` path was denied by policy; did not bypass the sandbox.
- **Required action / blocker:** Coordinator should either collect/move the verified staged copy
  into `/Users/wongdowling/Documents/agent_paper_B-workers/.coordinator-inputs/pbc-20261219-77-pilot-01/out`
  using its host access, or provide/create that path and write access for this worker. All
  manifest verification in the receipt applies byte-for-byte to the staged copy.
- **Review verdict:** none requested here; Coordinator recomputes the frozen fields.
- **Delivery / slots:** report and artifacts pushed from detached HEAD of reused slot
  `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z`
  (base `d809d1c33`) to `HEAD:refs/heads/coord/compute` without force; advertised SHA verified.
  **Zero new worktrees/local branches created;** worktrees **321/32** (full, inherited excess),
  local branches **24/20** (over-limit inherited); no prune/delete/detach of another worker.
  Inherited worker-home local name `compute-20261209-round155` =
  `b787b04b9bc52df53fcedafec55c928a1e639bcf` unchanged (remaining dependencies: live `-63`,
  `-77` raw-trace collection/handoff and that state; Coordinator collection after acceptance).
- **Next:** Coordinator collects the verified copy into the requested path, then recomputes frozen
  fields; `-75` add. 27 waits Local `-80` review; `-76` waits Local; `-63` continues first.
- **Artifacts:** `reports/20261219-77-addendum-14/` (`SHA256SUMS`, `copy-receipt.json`).
