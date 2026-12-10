# HPO-REF remedy B — audit-completion preparation (compute/20261210-01)

**Status: PREPARED, not run.** ENGINEERING_ONLY. No campaign or audit was written; the only
production-scene access was a read-only check of the sealed manifest, campaign/audit presence and
hashes (counts and hashes only; no label, metric or evaluation value). The author decision (A/B/C) is
pending; this record is the remedy-B preparation the coordinator carded at
`origin/coord/coordinator` `2f10f685`.

## Task and base

| Item | Value |
|---|---|
| Task | `compute/20261210-01` — HPO-REF, remedy-B preparation |
| Base | `origin/main` `0b303864d3f941c1a26f35468e72bdd882141466` |
| Queue | `origin/coord/coordinator` `3783ab9a723908fc7caa07eb24c5acb6aab366ea` |
| Report parent | `origin/coord/compute` `2a9f76bf6eb6b6f6f031d8e1a312817a6eedbae3` (report 192) |
| Deliverable branch | `compute-20261210-hpo-remedy-b` |
| Code commit (r1 code last changed) | `f4fa34f6067676f1099491226236e626d378e9dd` |

## Result

The attempt-2 STOP scene is complete and coherent. A read-only `check-completion` against
`/work/dwong/hpo_ref_stage_20261210/stage-20261210g` reports:

- 252 sealed campaigns, 216 completed audits, **36 missing audits**;
- the missing set is exactly the 36 `tabular_mlp` campaigns (18 RS + 18 SMAC3), IDs s6201–s6218;
- the only existing missing audit directory is
  `HPO-REF__RS__tabular_mlp__s6201__r0`, and it is empty;
- the sealed `SHA256SUMS` verifies all **29,937** entries;
- the sealed `STOP.json` is `4062d1c3c3c6b283a78c827e5baffd20ca3d75c8003fda65e0c80936cdacb226`;
- the sealed manifest is `672ad65fbb4f980edc5e00c46009018e293d5bab373bcfdea982635ef922a012`;
- the plan's canonical hash is `7d831adc567c1ecbe2e2b8d0b24ab3f084c567516174404e757d45df9f76c51e`
  (file `plan.json` sha256 `f78d6ffb28848cf76e087c55bddb94becf41b014b70dfa40be5e39978612acec`);
- the sealed preflight is `f3bc87c1f2276b3d4ece6bb4487e13b63f2e07f79266b3e6eba38fd609474738`.

No `outcome_table.json`, `stage.json` or completion output exists.

The §7.2 audit interpreter probe on `/ceph/dwong/r1_prepare_20261025/venv/bin/python` was measured
10/10 successful at 0.1365 s min, 0.1411 s median, 0.1478 s max. The attempt-2 failure is therefore
consistent with a transient launch/IO stall, not a steady `/ceph` latency. The pinned interpreter is
kept; moving it would change a signed pin. The bounded probe retry covers the transient case.

## Code prepared

| File | Change |
|---|---|
| `r1/c3/audit.py` | `worker_runtime` retries only the probe launch/decode failure, 3 attempts 30 s apart; identity/version mismatches are never retried; a final failure names exception class, message, elapsed seconds, command and timeout. |
| `r1/c3/d3/hpo_stage.py` | `_subprocess_audit` preserves the subprocess failure (rc, elapsed, command, stdout/stderr tails) in `probe_failure.json`; new `check-completion` (read-only) and `complete-audits` commands. Completion verifies the sealed plan/preflight/manifest, the exact 216/36 split, the 36 empty/missing audit dirs, keeps the empty failed dir under `preserved-empty-audit-dirs/`, uses fresh completion cache/scratch/cotenancy, re-verifies the original manifest after the audits, builds the table and writes `completion.json`, `stage.json`, `SHA256SUMS.completion`. |
| `r1/tests/test_d3_hpo_completion.py` | Synthetic tests for the bounded retry, no-retry mismatch, preserved cause, 216/36 scene check, changed-audit refusal, and a full 36-audit completion that keeps the original manifest valid. |

## Tests

- Focused: `python -m pytest -q r1/tests/test_d3_hpo_stage.py r1/tests/test_d3_hpo_runner.py
  r1/tests/test_d3_hpo_ref.py r1/tests/test_d3_hpo_completion.py` — **63 passed, 2 skipped**, plus
  the documented base environment failure
  `test_g6_default_runner_uses_the_bound_openml_cache` (local `python3` resolves elsewhere; the full
  suite comparison below shows the same ID failing on base and tip).
- Full `r1/tests` base versus final code tip: `captures/suite-comparison.txt` — 145 failed, 5,112
  passed, 176 skipped, 25 errors on base (`0b303864`) vs 145 failed, 5,124 passed, 176 skipped, 25
  errors on the final code tip (`f4fa34f6`); the same 170 failure/error IDs, **0 new**; the 12 extra
  passes are exactly the 12 new remedy-B tests. The one-line `NOTE_REQUIRED` change is an existing
  test and did not change state. Two Track P modules are ignored on both sides (torch absent
  locally).
- Real read-only scene check: `captures/check-completion-20261210.json`.
- Probe latency: `captures/probe-latency-20261210.json`; interpreter/command metadata:
  `captures/probe-latency-metadata-20261210.json`.

## Note draft

`docs/r1/authorizations/HPO_REF_STAGE_COMPLETION_DRAFT_20261210.md`, sha256
`786ceb0b61b49c6e551682fdcc8e712f8636f40fecccfc00a001709b90c3e055`. It is a draft: `approved:
false`, `signed_by: <pending>`, and one `<pending>` field (`paper_commit`) that the
coordinator/author fills from the signing checklist at the exact review/merge commit; the
`launcher_sha256` is concrete (`c6610f2e…`) and is re-hashed after any review edit. The sealed
plan, preflight, manifest and STOP hashes are concrete and must not change.

## Decisions made alone

- Prepared remedy B rather than waiting idle for the A/B/C decision, because the coordinator card
  explicitly says "prepare remedy B, no run until the author's row".
- Chose fresh completion cache/scratch/cotenancy paths so the sealed attempt-2 manifest stays
  byte-identical; preserved the one empty failed audit directory rather than deleting it.
- Did not move the audit interpreter off `/ceph`: measured latency is low and the move would change a
  signed pin; the retry/diagnostics fix is the narrower remedy.
- No remote submission and no scheduler/session was started.

## Next

1. Independent tier-E review of this branch (fresh reviewer).
2. Full-suite base-vs-branch comparison.
3. Author decision on remedy B; coordinator publishes the signed `hpo_ref_20261210c.md` and the PLAN
   row with the exact `paper_commit`/`launcher_sha256`.
4. Compute runs `complete-audits` once; then the single frozen `d3_analysis analyse --hpo-ref` after
   the table seals. Publication to `main` remains the coordinator's.

## Captures

`captures/check-completion-20261210.json`, `captures/probe-latency-20261210.json`,
`captures/probe-latency-metadata-20261210.json`, `captures/suite-comparison.txt`,
`captures/SHA256SUMS`.
