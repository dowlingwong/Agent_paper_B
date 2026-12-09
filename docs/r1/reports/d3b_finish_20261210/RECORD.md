# D.3b terminal-audit finish and final handoff (10 December 2026)

**Task.** `compute/20261208-01` — D.3b first priority, C6 steps 10–14:
S3 read-only checks, m2 `FINAL_OUT`, m3 D.3a-family reproduction, one `finish`,
m4 start-configuration seed table, m5 handoff. The terminal-audit seal
`d99f0cee…` was accepted by the independent review
`D3B_AUDIT_SEAL_CLAUDE_REVIEW_20261210.md` (`ACCEPTED`, review commit
`fd17fd5f`) and the coordinator cleared this sequence on `coord/coordinator`
`6116c80df` ("D.3b audit seal accepted; S1/S4 recorded; finish cleared").

**Result.** **PROCESS PASS.** One `finish` invocation, exit `0`, no STOP.
The sealed output is `14d24ef5d08fcdc35bfcf4a0c199c1367b9c032b39f7e095cf79df9aa5124fe1`
(6 entries, all verify). `COMPLETE.json` reports 252 campaigns. The frozen
D.3a family reproduces exactly in the finish interpreter. m4: all 1,260
start-configuration seed metrics are identical to the D.3a records (maximum
absolute difference `0.0`; no missing pair). The K2 supplement source is
committed and reproduces the accepted supplement byte-for-byte. No outcome,
label or evaluation value is read, printed or committed in this record; the
finished artifacts stay sealed on deepthought.

**Base.** `origin/main` `b6a7e4613e9262f294cac0a39e0d490e1f6ab520`. Audit code
detached at `eb85fff43947efcdb124ac4a19e2b30a8b761ec7`; audit harness
`9bb416805175149eb87b71f28d77530572aa4bce`.

**Deliverable branch.** `compute-20261210-d3b-finish`, branched from the
accepted audit-seal deliverable `e8442778705bbfb1097a309280921df410cb3b15`
(one commit on the base). This record and its captures are the branch tip;
the exact tip is in the `coord/compute` report.

## C6 order and result

### S3 — read-only checks

Run twice: before m2/m3 (`22:37:42–22:37:48Z`) and again immediately before
`finish` (`22:38:48–22:38:55Z`). Both PASS. The checks were exactly the S3
block of the accepted audit-seal review:

- audit seal digest `d99f0cee…` and staging seal `2d86db53…`;
- `sha256sum --check --strict --quiet` in both trees, with exact file-name
  sets and zero symlinks;
- `COMPLETE.json` `a934a004…`, `PREFLIGHT.json` `efc52ecd…`, no
  `STOP.json`, no `CAPACITY.json`;
- audit checkout clean at `eb85fff4`, `origin/main` equal to the live
  `ls-remote`, published B review digest `f80c066d…`;
- harness clean at `9bb41680`, no `d3b_audit` process;
- the chosen `FINAL_OUT` absent.

### m2 — one durable `FINAL_OUT`

Recorded before dispatch at `22:38:31Z`:

`/work/dwong/d3b_audit_20261210/final-out-d3b-prod-20261208-a`

The selection record (`M2_FINAL_OUT.json`, sha256 `7469ab83…`) records that no
other `final-out-*` directory, `analysis_started.json` or prior finish log
existed, and names the journal key `d3b-finish-20261210a`. The only
`analysis_started.json` for this run is the one written by `finish` itself.

### m3 — D.3a-family reproduction before the frozen analysis

In the same detached `eb85fff4` checkout and the same finish interpreter
(`/ceph/dwong/r1_prepare_20261025/venv/bin/python3`, Python 3.13.15), the
D.3a-only report was produced with:

```bash
python -B -m r1.c3.d3_analysis analyse \
  --d3a docs/r1/reports/d3a_g7_20261201/r1_d3_outcome_v2.json \
  --d3b-not-run not_started \
  --predeclaration docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md \
  --out /work/dwong/d3b_audit_20261210/preflight-m3-20261210a/d3a_only.json
```

`families["D.3a"]` equals the published D.3a analysis exactly (`True`,
8 contrasts); the new report's D3b family is `not_run` / `not_started`. The
input digests are the signed pins `85c28272…` (table) and `e4218377…`
(published analysis). m3 output sha256 `69647774…`. This pre-check avoids
spending the once-only analysis on a host-side float mismatch.

### finish — the single frozen analysis

Started `22:38:48Z`, exit `0` at `22:39:14Z`. S3 re-ran and passed immediately
before the call. Exact command:

```bash
python -B -m r1.c3.d3.d3b_audit finish \
  --staged /work/dwong/d3b_audit_20261210/staged-d3b-audit-20261210-a \
  --admission-sha256 7328707765272348bdba725c4db4755720a216d0fdd946215404b3203389bc30 \
  --audit /work/dwong/d3b_audit_20261210/out-d3b-terminal-audit-20261210-b \
  --audit-sha256 d99f0ceebf1cb5286bfdc39220bf112ad5c3ae36359f75a90f3df4a62fb5d780 \
  --out /work/dwong/d3b_audit_20261210/final-out-d3b-prod-20261208-a
```

The launcher printed
`{"out": ".../final-out-d3b-prod-20261208-a", "sha256sums": "14d24ef5…"}`.
`sha256sum --check --strict SHA256SUMS` in the output root: 6/6 OK. There is
no `STOP.json`; `analysis_started.json` exists once. The frozen D.3a family
equality check inside `finish` also passed; a mismatch would have sealed a
STOP and left the analysis spent.

| Output | SHA-256 |
| --- | --- |
| `SHA256SUMS` (seal) | `14d24ef5d08fcdc35bfcf4a0c199c1367b9c032b39f7e095cf79df9aa5124fe1` |
| `COMPLETE.json` | `c9c35c41a3b5acf5bec7cda94402cc0c74eab557c6266add99bbc99ac3cd088c` |
| `analysis_started.json` | `b42015feffcbbdecd4c738820fddcb2cd36e5652d9fc87aa1b93f4437f6430ac` |
| `analysis.json` | `91d50b8c12187b29ef195d8e5567251ba4f3bf8e598ecf1a5511968028018989` |
| `results.json` | `a6e8839709e4da18a690e85dc5f5fa2ddcf391832f819d549ac0f112bd104be0` |
| `r1_d3_outcome_v2.json` | `81be8b5a03ad9ca7e404531cf24e781e51653c771c34f43d983ca88e09a73ea5` |
| `signed_d3b_note.md` | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |

`analysis_started.json` binds the audit commit `eb85fff4`, audit seal
`d99f0cee…`, D.3a table `85c28272…`, D.3b table `81be8b5a…`, manifest
`e3a6db2b…` and note `3410b8dd…`; nothing in it is an outcome value.
`COMPLETE.json` is `{"campaigns": 252, "run_id": "d3b-prod-20261208-a",
"status": "complete"}`. `results.json` has 4 arm rows (`A0`, `A2`, `A3`,
`A5`) and 5 declared paired intervals (`A3 - A2`, `A5 - A2`, `A3 - A0`,
`A5 - A0`, `A5 - A3`). Counts and column names only; no estimate is quoted
in this record, and the values remain sealed for the coordinator/reviewer.

### m4 — start-configuration seed table after the seal

Only after `finish` sealed, the read-only comparison read each of the 252
campaign snapshots' `start_config` (126 paired instances, A3 and A5 agree),
looked up the ten paired audit seeds in the D.3b and D.3a caches, and compared
the seed metrics. Result:

| Field | Value |
| --- | --- |
| Instances / campaign snapshots | 126 / 252 |
| Comparisons | 1,260 |
| Metric-identical | **1,260** |
| Metric mismatches | **0** |
| Missing in D.3a or D.3b | **0** |
| Maximum absolute metric difference | **0.0** |
| D.3a / D.3b cache conflicts | 0 / 0 |
| Verdict | `METRICS_IDENTICAL` |

`run_sha256` differs in all 1,260 rows. That digest hashes the whole worker
result row (`audit.harness_runner`), not the metric, so a cross-run difference
is expected even for an identical metric; it is disclosed here and is not an
m4 metric mismatch. **No non-identical metric was found, so m4 raises no
author disclosure.**

The comparison script is `m4_start_config_seed_compare.py`; the result is
`captures/m4_seed_compare.json` (sha256 `eb852478…`). Attempt a failed before
reading data with `ModuleNotFoundError: r1` (the script lives outside the
checkout and needs `PYTHONPATH`; exit 1). Attempt b used an over-strict
criterion that treated the expected run-digest difference as a mismatch;
attempt c separates metric equality from the run digest and is the recorded
result. No outcome value was read by any attempt.

### m5 — handoff

- The finished artifacts remain at `FINAL_OUT` on deepthought, sealed by
  `14d24ef5…`; they were not moved, copied to the repository or interpreted.
- The single frozen analysis has been spent exactly once. Any further
  `finish` is refused (directory exists); any change after
  `analysis_started.json` needs coordinator disposition.
- **A1 K2 supplement source.** `k2_supplement.py` is committed here. It reads
  only the sealed production failure metadata and reproduces the accepted
  `admission-review-k2-supplement.txt` byte-for-byte: sha256
  `dfe37687892eb6b7f9bb840a1792f4db213ed2567d57ba26bccef5bfc24dbb72`,
  44 lines, totals 511 `not-in-allowed-values` + 156
  `outside-allowed-range` + 6 `ParserError`, 0 Python traceback frames. The
  committed output is in `captures/k2_supplement_repro.txt`.
- **Next:** the coordinator routes the independent review of the finish seal
  and output hashes. After ACCEPTED, the coordinator may relay the frozen
  analysis result to the author. This record does not interpret any estimate.
- **Step5** remains blocked: the paid smoke PASSed on relay config
  `c52a8902…` (CNY 0.003615), the key is mode 600 and loaded only into the
  run shell, and `infer` waits for the author's relay-billing confirmation.
  No paid request was made this round beyond the already-reported smoke.

## Hashes

| Binding | SHA-256 |
| --- | --- |
| Signed D.3b note | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| Audit commit / B review | `eb85fff4…` / `f80c066d…` |
| Audit seal (attempt b) | `d99f0ceebf1cb5286bfdc39220bf112ad5c3ae36359f75a90f3df4a62fb5d780` |
| Staging seal | `2d86db53f869d9479d31f04563b5b3bf0d342a226ec583a78080235344cdd04d` |
| Admission | `7328707765272348bdba725c4db4755720a216d0fdd946215404b3203389bc30` |
| m2 `FINAL_OUT` record | `7469ab83d6761f5d8df2a41f9e0047753a02080208837077287e34e1201210ac` |
| m3 D.3a-only report | `696477745e06e295304d75e7d3757f041b2bb99a12f4c3f3dc9540ecf4ffec9c` |
| **Finish seal** | **`14d24ef5d08fcdc35bfcf4a0c199c1367b9c032b39f7e095cf79df9aa5124fe1`** |
| m4 result | `eb852478994c856b0e3c5962fbd02edeb1d573bfb705206b50404a070e95848a` |
| K2 supplement source / output | `d6ac6013a0a3e26043e317989f93203292622626e63e0e1b14ad932a3e4e9543` / `dfe37687…` |

## Tests and checks

- S3 twice: PASS (seal digests, strict checks, exact file sets, no symlinks,
  bindings, clean code/harness, no running audit).
- m3: exact equality of `families["D.3a"]`; 8 contrasts; D3b `not_run`.
- `finish`: exit 0; seal 6/6 verify; `COMPLETE.json` 252 campaigns; no STOP;
  one `analysis_started.json`; D.3a family check passed inside `finish`.
- m4: 1,260/1,260 metrics identical; 0 missing; 0 cache conflicts.
- K2 source reproduces the accepted supplement byte-for-byte (44 lines).
- No production byte, wrapper, launch, chunk record, signed file or
  repository code was changed; the deliverable is records and captures only,
  so no repository test suite is implicated.

## Review verdict

**Pending.** Independent review of the finish seal, output hashes and the
m2/m3/m4 capture set is required before the coordinator relays any result.
This report stops before interpretation.

## Idle, running elsewhere and blocked

- **Running here:** none. The `finish` and m4 sessions exited; deepthought has
  no `d3b_audit` process.
- **Journal / remote IDs:** `d3b-finish-preflight-20261210a` (S3+m3, exit 0),
  `d3b-finish-20261210a` (finish, exit 0; pane pid 3838260), m4 attempts
  `d3b-m4-20261210a` (missing PYTHONPATH), `-b` (over-strict criterion) and
  `-c` (recorded); `step5-audit-estimate-smoke-20261210a` (earlier round).
  **Do not run another `finish`; do not resubmit the audit.**
- **Idle:** deepthought CPU lane, Ada card lane (only other users' processes),
  TASL-2, TASL-7. No Paper B HTCondor job.
- **Blocked:** the finish record on independent review; Step5 `infer` on the
  author's relay-billing confirmation.

## Capture

`captures/` holds the preflight log, m2 record, finish log/exit, finish and
file hashes, `analysis_started.json`, `COMPLETE.json`, the results shape
(counts and contrast names only), the m4 result, the K2 source and its
reproduction, and the remote-path/date record. No metric, label, prediction or
outcome value is present.
