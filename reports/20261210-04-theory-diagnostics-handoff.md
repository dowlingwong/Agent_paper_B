# local/20261210-04 — authorized P1/P2 theory-diagnostics Compute handoff

for: coordinator; compute after coordinator admission

**Task ID.** `local/20261210-04` (`tasks/local/20261210-04-theory-diagnostics-p1-p2.md`).

**Base.** Accepted implementation `b570fc3ca0bb656558643cabe001ec93460943ab`; published `origin/main` at round start
`9236d17c705817bb9cee51aa9d17acdfbf239d9c`. The coordinator's F4/A4-firewall authorization is
`3bc3eba98df33ef61a5c825b37a4fd01512a40f1`.

**Deliverable branch.** `local-20261210-04-theory-diagnostics` at
`e35fbd69b9e88d9c2180c91e603d0c9a39e3e14c`, pushed.

**Independent review.** `review-20261210-04-theory-diagnostics-handoff` at
`090af7aa4409f23825124cf3e7fbbc8f8e216d57`, **FINAL VERDICT: ACCEPTED** for the exact candidate tip.

## Result (five lines)

- Activated the previously held Compute handoff after the coordinator authorized the full-byte proposal-table pin read and
  confirmed the A4 firewall; the real P1/P2 run remains **NO RUN** by Local.
- The production analysis module is byte-identical to the independently accepted `b570fc3ca` version; only the handoff
  document and its regression test changed.
- The handoff uses a clean detached checkout, fresh output directories, the documented per-source train/dev roots, and a
  duplicate-active-job check before submission; no test/evaluation route was added.
- Focused suite: **28 passed**. Independent review: **ACCEPTED**. Matched full suite: **335 IDs on both base and tip,
  0 new, 0 missing**.
- No host job, SSH session, credential, real label, test/evaluation value or sealed path was accessed by Local.

## Tests

Commands used a fresh `TMPDIR`, `PYTHONDONTWRITEBYTECODE=1`, one-thread BLAS/OpenMP limits, no cacheprovider and serial
execution. LightGBM is absent on this Mac, matching the base environment.

- Focused candidate suite: **28 passed in 2.42 s**; independent reviewer repeat: **28 passed in 2.25 s**.
- Base `b570fc3ca`: **150 failed, 3819 passed, 196 skipped, 185 errors**; **335** unique failure/error IDs.
- Tip `e35fbd69b`: **150 failed, 3819 passed, 196 skipped, 185 errors**; **335** unique failure/error IDs.
- ID comparison: **identical sets, 0 new, 0 missing**.

The full suite is non-green on the unchanged base; acceptance is by matched failure/error IDs, not by a green exit code.

## Required hashes

| Item | SHA-256 |
|---|---|
| `r1/c3/theory_diagnostics.py` (unchanged) | `3ca473f3549387abc176520acbda90864febfc679083a7370a0bdccd206cd601` |
| Activated `PREFLIGHT.md` | `9562847caa618782a8e15a7194682900bfe51a9ffa24093706ebbe3f0eacc9b9` |
| Updated handoff regression test | `f5a138a16d3488e4eca3cabab7078d4f8524cdd0a4692f5bfcbb9e801dc61e1c` |
| Independent review | `5f12bbd28957da5497d2cb2dd677b9b79067399373369ada3a711a48415f2bd7` |
| Base full-suite log | `88131a3e39e611805c93a77c8e8b265f40ed6e990904aa5d77fb8da077cea389` |
| Tip full-suite log | `9611d95c1ac600ecc83a9fc2671000e164a9665f96e178419372b104e15743b6` |
| Base/tip failure-ID lists (identical) | `91cc981d30b7ad8788fd268e81733be2fd172bb04757cc9d081dccaef01fd936` |
| Final ID comparison | `2b9d4d30b8d0133808a8f98ba2a6a27394e085ddf694e985edcdab8f07563163` |
| Evidence `SHA256SUMS` (15 files) | `7ff01150be299002cc7f71f4b0340eade47d1931b8f83841d53cf40306e90a9f` |

## for: compute

After the coordinator records admission, reconcile the Compute journal and check recorded active job IDs. Do not submit a
duplicate if an equivalent P1/P2 diagnostics job is active. Create a clean **detached** checkout at
`e35fbd69b9e88d9c2180c91e603d0c9a39e3e14c`; keep the existing data/evidence root and pass the release roots directly.
Run the label-free preflight first, then the real analysis once:

```bash
CODE_ROOT="/work/dwong/theory_diagnostics_20261210/paper"
PAPER_ROOT="/work/dwong/s2_audit_20261122/paper"
SWEEP1_TABLE="/ceph/srv/dwong/paperb/b2-ab79b4ce-20261119T002306Z/table"
SWEEP2_TABLE="/work/dwong/s2_audit_20261122/table"
SWEEP1_RELEASE="/work/dwong/s2_release_20261123/release_sweep1_traindev"
SWEEP2_RELEASE="/work/dwong/s2_release_20261122/release_sweep2_traindev_v2"
SWEEP1_INDEX="$PAPER_ROOT/results/r1/pilot/C3_sweep_index_20261028T033315Z.json"
SWEEP2_INDEX="$PAPER_ROOT/results/r1/evidence/C3_sweep2_batch_s2ev-20261119-a/C3_sweep2_index_s2ev-20261119-a.json"
PREFLIGHT_OUT="$(mktemp -d "${TMPDIR:-/tmp}/paperb-theory-preflight.XXXXXX")"
RUN_OUT="$(mktemp -d "${TMPDIR:-/tmp}/paperb-theory-run.XXXXXX")"
cd "$CODE_ROOT" || exit 1
test -z "$(git status --porcelain)" || { echo "REFUSE: code checkout is dirty" >&2; exit 1; }
git rev-parse HEAD
PYTHONPATH="$CODE_ROOT" TMPDIR="$PREFLIGHT_OUT" PYTHONDONTWRITEBYTECODE=1 \
  /ceph/dwong/r1_prepare_20261025/venv/bin/python3 -m r1.c3.theory_diagnostics preflight \
  --paper-root "$PAPER_ROOT" --sweep sweep1 sweep2 \
  --sweep1-index "$SWEEP1_INDEX" --sweep2-index "$SWEEP2_INDEX" \
  --sweep1-table "$SWEEP1_TABLE" --sweep2-table "$SWEEP2_TABLE" \
  --output-dir "$PREFLIGHT_OUT"
PYTHONPATH="$CODE_ROOT" TMPDIR="$RUN_OUT" PYTHONDONTWRITEBYTECODE=1 \
  /ceph/dwong/r1_prepare_20261025/venv/bin/python3 -m r1.c3.theory_diagnostics run \
  --paper-root "$PAPER_ROOT" --sweep sweep1 sweep2 \
  --sweep1-index "$SWEEP1_INDEX" --sweep2-index "$SWEEP2_INDEX" \
  --sweep1-table "$SWEEP1_TABLE" --sweep2-table "$SWEEP2_TABLE" \
  --sweep1-release-root "$SWEEP1_RELEASE" --sweep2-release-root "$SWEEP2_RELEASE" \
  --output-dir "$RUN_OUT"
```

Return the printed JSON/Markdown paths and SHA-256 values, host environment, checkout revision, coverage, intervals and
cluster counts for independent review. A blocked result is a result; change neither inputs nor code. Diagnostics outputs
stay out of A4 materials until the A4 supplementary record or signed omission is published.

## Jobs, blockers and next

- **Local:** no host job submitted; both matched full-suite jobs and the focused/review jobs are complete. No Local job
  remains active.
- **HPO-REF:** Compute 195 records `hpo-ref-completion-20261210a` (pane PID `990992`, python PID `991037`) **STOPPED** at
  21:58:31Z before any audit. No Compute job is running as of that report. Do not relaunch; a new author row must dispose
  of the two preserved failed-attempt artifacts and authorize one corrected completion.
- **A4:** runner is on `main`; Compute's values-free Ada measure/admit/preflight waits on coordinator admission. No Local
  host job is active.
- **C1:** bound unit 5 and chain check are complete; the full analysis waits for the signed T0 test/evaluation release.
- **D.3c `local/20261210-05`:** **BLOCKED** on the author's Q1–Q8 scope row in `D3C_SCOPING_MEMO_20261127.md` §6. No such
  row is present in fetched `PLAN §10`, `AUTHOR.md` or `STATE.md`; no branch, tests or review were produced for it.
- **Next round:** re-fetch the queue for the D.3c author row, A4 admission/signature, HPO-REF retry row and any new Local
  card. No recorded Local job ID needs resumption.

## Evidence and worktree hygiene

Evidence: `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/theory-diagnostics-handoff-evidence-20261210/`
with `SHA256SUMS` (15 files, verified; manifest SHA-256
`7ff01150be299002cc7f71f4b0340eade47d1931b8f83841d53cf40306e90a9f`). The session sandbox denied writing to
`~/PaperB_evidence/`; the evidence is retained in the approved role scratch directory and coordinator backup is pending.

The accepted task worktree pre-existed this round and retains its earlier untracked preflight directories; it was not
removed. The temporary base and review worktrees created this round were removed after their suites/review and remote-tip
checks. The report worktree is under `.scratch/` and will be removed after its push. Initial temporary worktree placement
under `.local-round/` preceded reading the standing hygiene rule; this is disclosed and no round-created worktree will be
left behind.

**Decided alone:** resumed the accepted branch rather than rebasing or changing analysis semantics; activated only the
coordinator-authorized handoff; used matched serial suites and a fresh independent reviewer; made no remote job submission.
Publication to `main` remains with the coordinator.
