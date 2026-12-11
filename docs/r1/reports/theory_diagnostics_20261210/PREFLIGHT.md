# Theory diagnostics P1/P2 — label-free input preflight

**Task.** `local/20261210-04` · base `f09d73f19b1470de4467d15b4cf90609a0993201`.

**Boundary.** This preflight opened no label row, test/evaluation value, sealed path, credential or host session. It read
only committed receipts, the label-free P3 split code, the sweep index/classification and raw proposal/worker ledgers.
The mixed `docs/r1/reports/b2_audit_20261119/label_block.jsonl` was not opened. No diagnostic result was calculated.

## Authority pins rechecked

| Item | SHA-256 | Result |
|---|---|---|
| Sweep-1 train/dev receipt | `f06e37a95266aa3267f978dd1d471722f418c1b6b34f6212df6dfd2b7eb665c1` | matches the published receipt |
| Sweep-2 v2 train/dev receipt | `de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c` | matches the published receipt |
| Sweep-1 index | `812468e26c0901a6cb5b3241f44a46fd4d1d2e498d172b76d63b1e91f6d835ab` | matches the receipt |
| Sweep-1 classification | `bb6d891c499f0fc187726ed7c8c1e1bce107a029b9106ccb95115989c0c0f1dc` | matches the receipt |
| Sweep-2 proposal-table pin | `379b17ca0783571f87724fc1687d02dfb4084d7ebcec69ab296e855de02197d9` | receipt pin recorded; table not local |
| Sweep-2 ledger-index pin | `b4697c496ca00659b8768afad238ae1bd20e1335597dd6a69cfdc1a23b7460b4` | receipt pin recorded; index not local |

## Local raw-ledger availability

The sweep-1 index names the original `results/r1/pilot/...` directories. The receipt-bound classification maps them to
the committed `results/r1/evidence/...` copies; the preflight used the classified copies.

| Memory mode | Train/dev root ledgers | Nodes × instances | Ledger rows | Malformed JSON | Duplicate `(node, instance, budget_index)` | `budget_index` gaps | Missing structured edit | Missing `delta_vs_best` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `append_only_summary` | 72 | 8 × 9 | 1,471 | 0 | 0 | 0 | 0 | 247 |
| `none` | 72 | 8 × 9 | 1,440 | 0 | 0 | 0 | 0 | 138 |

All 144 train/dev paths resolve outside `r1_sealed`. The missing comparisons reconcile exactly to the first incumbent
plus invalid/failed rows (append-only `72 + 175 = 247`; no-memory `72 + 66 = 138`), not missing chronology.
Execution/decision counts are label-free: append-only has 260 kept, 1,036 discarded and 175 failed-invalid rows;
no-memory has 89 kept, 1,285 discarded and 66 failed-invalid rows.

A deterministic train/dev corpus digest (SHA-256 of sorted `relative_path + NUL + file_sha256 + newline` lines) is
`832a0aa8a25984fff038a7960ca0c263b02c10c4bf9958fbfffa9334d1a5328c` for append-only and
`1c9b30109efd1a7c05e7191b24c9d2c029f59aebdd40e552d69b1522d0a75fc3` for no-memory. These are local preflight
identifiers, not substitutes for the receipt-bound proposal-table/index pins.

### Scope correction / incident disclosure

The first local inventory globbed all 288 committed sweep-1 ledgers before applying the P3 filter. That broad read
included 144 test-instance raw search ledgers. It opened no audit label, test label, evaluation value, sealed path or
credential, and no test-root value was retained in a diagnostic output; only aggregate counts and hashes were computed.
The broad inventory was stopped and discarded. The table and corpus digests above are from a fresh train/dev-only
preflight, and the implementation opens only the 144 train/dev roots. The coordinator classified this at
`origin/coord/coordinator` `b0af9911f` as a disclosed procedural deviation with no exposure and allowed the
train/dev-only implementation to proceed with a pre-open root guard. Local does not self-admit any broader read.

**Sweep 1 full chronology is therefore available locally.** The raw ledgers retain invalid/failed attempts that the
proposal table drops, so they are required for proposal-attempt ordinals, causal history and spell boundaries.

## Inputs not available on this Mac

| Input | Documented location | Local result |
|---|---|---|
| Sweep-1 released train/dev partition | `/work/dwong/s2_release_20261123/release_sweep1_traindev` | absent |
| Sweep-2 v2 released train/dev partition | `/work/dwong/s2_release_20261122/release_sweep2_traindev_v2` | absent |
| Sweep-2 index | `results/r1/evidence/C3_sweep2_batch_s2ev-20261119-a/C3_sweep2_index_s2ev-20261119-a.json` in the audit paper root | absent |
| Sweep-2 proposal table | the receipt-bound `table/proposals.jsonl` | absent |
| Sweep-2 raw root ledgers | the indexed `sweeps/<mode>/ledgers/<instance>/root_trials.jsonl` tree | absent |

The local worker has no SSH and does not touch servers. No local fixture is substituted for these inputs.

## Executable preflight at `aa4896e1a`

```text
TMPDIR=<fresh> PYTHONDONTWRITEBYTECODE=1 /Users/wongdowling/anaconda3/bin/python \
  -m r1.c3.theory_diagnostics preflight --paper-root . --sweep sweep1 \
  --output-dir .local-round-diag-preflight
```

Result: **PASS**, `chronology=raw_ledger`, **144/144** train/dev roots readable, **0** label reads, no chronology
losses, test roots excluded. JSON SHA-256
`d94b78fc53ba84e77f4d33228c52606341e76cce96c79a31a279d7bfb9d04f06`; Markdown SHA-256
`a2bd60702c50e723daf186205aba174434312ff0564ac4318da36556e364294b`. The executable's ledger-tree digest is
`6233bdc7eb6669de9be01197ef30152ff3f297933614046653bc2ffe872e40e7` under its documented hashed-root membership
scheme.

## Local analysis environment

The implementation and synthetic checks use Anaconda Python 3.11.5, NumPy 1.24.3, SciPy 1.11.1 and
scikit-learn 1.3.0. The execution host must record its own versions; the fixed learner is
`Ridge(alpha=1.0, solver="lsqr")` with an intercept.

## Fixed fallback and execution route

1. The implementation prefers full raw ledgers and verifies the index/table hashes before scoring. Sweep 1 can use
   the committed classified ledgers above once Compute supplies the released train/dev partition and proposal table.
2. If a source's raw ledgers are unavailable on the execution host, the only fallback is the card's table-only path:
   proposal rows remain in pinned table order, and every `budget_index` jump becomes an explicit gap marker. The
   output reports the affected campaigns/rows and excludes unresolved spell/boundary claims; it never invents missing
   attempts or treats table adjacency as ledger adjacency.
3. The real P1/P2 run must execute where the receipted release roots and sweep-2 index/table/ledgers are mounted. The
   coordinator authorized this route at `origin/coord/coordinator` `3bc3eba98df33ef61a5c825b37a4fd01512a40f1`;
   the exact `for: compute` handoff is active below. Local validates the code and evidence boundary with synthetic
   fixtures first and submits no host job.
4. `sigma_node` must match exactly between each label row and proposal row. Labels are opened only through
   `r1.c3.release.traindev_labels`; test/evaluation files and `r1/c3/ni_masking.py` remain outside this unit.

## Proposal-table byte-scope disclosure (review F4; coordinator-authorized)

The receipt pin is the SHA-256 of the complete mixed `proposals.jsonl`. Verifying that pin necessarily reads the full
file bytes. The implementation skips non-train/dev lines by proposal id before JSON row parsing and does not retain
those rows, but this is **not byte-strict train/dev-only table access**. No test label or evaluation value is read.
At `origin/coord/coordinator` `3bc3eba98df33ef61a5c825b37a4fd01512a40f1` the coordinator authorized this full-byte
integrity read: only P3 train/dev rows may be parsed and retained, and labels still come only through the receipted
`traindev_labels` reader. The same decision confirms the A4 firewall; these outputs stay on the diagnostics branch and
in its evidence store and do not inform A4 design or selection before the supplementary record or signed omission.

## Paste-ready Compute handoff (activated by coordinator; review F5 closed)

**Status: AUTHORIZED FOR COMPUTE; NO LOCAL RUN.** Authorization:
`origin/coord/coordinator` `3bc3eba98df33ef61a5c825b37a4fd01512a40f1`. Before submission, Compute must reconcile its
journal and check the recorded active job IDs; if an equivalent P1/P2 diagnostics job is already running, do not submit
a duplicate. Use a
clean detached code checkout at the accepted handoff tip named in the delivery report, the existing data/evidence root,
and a fresh output directory for each invocation. Do not copy or symlink the release roots; pass the documented
per-source roots directly. Local has no SSH and submits no host job.

```text
CODE_ROOT="/work/dwong/theory_diagnostics_20261210/paper"  # clean accepted code worktree
PAPER_ROOT="/work/dwong/s2_audit_20261122/paper"           # existing data/evidence root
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

The preflight is label-free. The run verifies both receipts and all pins before calling
`r1.c3.release.traindev_labels`; it opens no test label or evaluation file. Record the printed JSON/Markdown paths and
SHA-256 values, the host environment, and the checkout revision in the Compute handoff. If raw chronology is missing or
has budget gaps, the fixed table-only fallback is reported and P2 is unavailable; corrupt duplicate, nonmonotonic or
identity-mismatched raw ledgers refuse before any label read.

## Firewall

These diagnostics stay on `local-20261210-04-theory-diagnostics`. Their outputs go to the coordinator and Writer after
review and do not inform A4 arm design or selection before the A4 supplementary freeze or signed omission.
