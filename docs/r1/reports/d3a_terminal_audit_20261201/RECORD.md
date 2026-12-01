# D.3a terminal audit — completion and seal record (2026-12-01)

**Task.** `compute/20261201-02` (signed launches: D.3a terminal audit and Paper C (b) reissue),
the audit item. **Result: PASS, no STOP.**

The audit ran under `docs/r1/authorizations/d3a_audit_20261130.md` (sha256
`8e4d206ac68faf0ae8b082ad40a1ceb182602faf6e43a64079f44a3cfd046ef7`) and the published
audit runbook. It exited `0`; `COMPLETE.json` reports **882 campaigns in 7 groups**;
the audit's own seal verifies with **19,080 OK / 0 failed**; there is **no
`STOP.json` and no `CAPACITY.json`**. The G7 handoff may now be prepared.

## Identity and launch

| Field | Value |
|---|---|
| Campaign run / attempt | `d3a-prod-20261128-a`, campaign attempt `a02` |
| Campaign paper commit | `421559da246170f3dcc53a815f5151b58821d6fb` |
| Audit code | `c577cd8fa2dde81354b6bc439d00d5f47b3e5a31` (clean checkout, four authority overlays from published main) |
| Signed addendum | `8e4d206ac68faf0ae8b082ad40a1ceb182602faf6e43a64079f44a3cfd046ef7` |
| Frozen pre-declaration | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` (revision 7) |
| Admission receipt | `6172f10529d2fe6b9132888d9ad8f4d2a19b2e9c2e485c8d2bd376276826547a` |
| Staged inputs | `/work/dwong/d3a_audit_20261130/staged-20261201-a`, seal `458c38408f300981b63461188f20d0f0cb4e5fa3bcbde9484ac050e718869867`, 8,838 files |
| Detached watcher | PID `2462496` (`watch.sh`, started 2026-11-30T15:20:13Z) |
| `run.sh` sha256 | `7316635a181423af3e169a0992e3db06a8b4c2597c2a0682b76eda4d07433a92` |
| GO | `2026-12-01T02:52:38Z` |
| Run PID | `2842844` |
| Run log | `/work/dwong/d3a_audit_20261130/run.20261201T025238Z.out`, sha256 `c84126303f4a036672efd7b36de359ca2869d8c96a6b453b917deade5ba3a5db` |
| Finish | `2026-12-01T03:55:56Z`, `watch.log` `run_finish pid=2842844 rc=0`; elapsed 1 h 03 m 18 s |
| Output / scratch | `/work/dwong/d3a_audit_20261130/out-d3a-terminal-audit-20261201-a`, `scratch-d3a-terminal-audit-20261201-a` |

## Seal and aggregate verification

| Artifact | sha256 |
|---|---|
| `out/SHA256SUMS` (19,080 entries) | `85f436364ac5ace6aeecf1f9f329d6b55912f7785b9c631ec6962b8cc0c34e86` |
| `out/COMPLETE.json` | `d0b61668d9f1c49022739788a22b7a07f43626c1229f77bdffc15cbb9140e2a0` |
| `out/PREFLIGHT.json` | `5b25c7087c11a24a6d699188d2d14016e50e879acf2aabb05c31ff2a0d0cc015` |
| `out/Y_final.jsonl` | `e1ffb8c70ecff4daf8f885b0fb254b53c31075751279d6ab3ed95eaa3a41c7a5` |
| `out/Y_keep.jsonl` | `223ee4f0001590729eb01d4b493d6549c4e2ba14911f1e7db39000849c2be4b1` |
| `out/Y_w.jsonl` | `839bcb1bfcf4c743f0505a093a2c0df4f41350b68810be9f7aaaedfa7ae6e525` |
| `out/g7_rows.jsonl` | `923e4dcd28b0f2c9374097eb170b8358f454ebc5692a8ca1790f5ce901621b39` |
| `out/cache.jsonl` | `4b68950c72d325673f1c4ce9afae7021197168671651f2933fa8bbed8449d43a` |
| `out/cotenancy.log` | `df396fc6dc49faf21e3adcfbccbe30ec5f5c495543111e36f70547dc6943e20f` |

- `sha256sum -c SHA256SUMS` in the output root: exit `0`, 19,080 `OK`, 0 `FAILED`
  (`captures/seal_verify.exit`, `captures/seal_verify.ok_count`, `captures/seal_verify.failed_count`).
- `COMPLETE.json`: `{"campaigns": 882, "groups": 7, "run_id": "d3a-prod-20261128-a", "status": "complete"}`.
- `PREFLIGHT.json`: 16 single-thread workers, manifest
  `2b7e4470888f8047905ba80c064c09bda8d5cf1c70a15a4c8939c684ae16f577`, staging seal
  `458c3840…`; written `02:54:14Z` by the launcher (03:54 CET), before the first
  dispatch sample at `02:54:15Z`.
- `parts/`: 882 campaign directories in 7 arm groups, 126 per group; 882 `Y_final.jsonl`
  part files.
- Aggregate rows: `Y_final` 882; `Y_keep` 3,656; `Y_w` 3,528; `g7_rows` 7,934.
- `Y_final` integrity (checked without printing any value): 882 records, finite `Y` and
  `y_raw` for all, positive finite `sigma_node`, `k = 10` for all, `final = true` for all,
  882 unique `(arm, node, instance_id, repetition)` keys, 49 chunk identities × 18 instances.
  **869** are audited and **13** ended with the start configuration as final; for those the
  frozen pre-declaration sets `y_raw = 0` by rule and no audit is run (§7.1: "the start
  configuration if …"; `y_raw = 0` by rule when the final configuration equals the start
  configuration). The 13 sit on `openml_breast_w` (10) and `openml_sonar` (3), all with
  `ended_on = worker_runs`, consistent with the admitted 9.29871 % charged-failure rate.
- `g7_rows` records have the six expected keys (`campaign_id`, `config_sha256`, `keep_run`,
  `point`, `schema`, `y_raw`); 7,934 rows.

## Cotenancy

`cotenancy.log`: 728 samples (1 prelaunch, 727 during), first
`2026-12-01T02:54:15Z`, last `2026-12-01T03:55:00Z`. **Minimum `free_for_others` =
31.43 of 40 CPUs; 0 samples below 10; `all_ok = true`.** No co-tenancy breach; no STOP.
`our_workers` reached 16 and the pre-GO sample had zero active audit workers.

## No STOP / capacity refusal

`out/STOP.json` and `out/CAPACITY.json` are both absent (`captures/stop_capacity_ls.txt`);
the run log ends with the launcher's output receipt
`{"out": ".../out-d3a-terminal-audit-20261201-a", "sha256sums": "85f43636…"}`.
No seed run failed or was non-finite in a way that triggered the sealed STOP.

## Capture

`captures/` is a read-only capture taken on deepthought at `2026-12-01T03:56:06Z` by
`capture_remote.sh` (sha256
`14a781b66a0c9a9a79d416f0dc11437b9acf9672d2224b3e4eb96ee4c02e0668`). It contains
metadata, hashes, counts, the seal-verification log and a 40-line run-log tail; no
per-campaign `Y` value is present. `captures/SHA256SUMS` covers every captured file
(including the ignored `watch.log`, force-added) and `sha256sum -c` passes; `captures/summary.json`
is the machine-readable verdict.

The watcher deletes its staged `run.sh` after each attempt, so the audited wrapper bytes were
reconstructed from the published runbook template and the four literal values recorded in
`RUNNING.json` (`AUDIT_CODE`, `ATTEMPT`, `STAGED`, `ADMISSION_SHA`) and stored as
`captures/run.sh`; its sha256 is `7316635a181423af3e169a0992e3db06a8b4c2597c2a0682b76eda4d07433a92`,
which equals the digest recorded at launch. The reconstruction is exact because that digest
matches; it was not used to run anything.

## Review

The first independent review (`compute-20261201-02-d3a-audit-seal-review` @
`0d0d68fc703f37753d4de584fb0bd28f74e23328`, parent `85d754a6c`) returned **NOT ACCEPTED**:
F1 (blocking) — `captures/watch.log` was named by `captures/SHA256SUMS` but kept out of the
commit by the repository's `*.log` ignore rule; F2–F4 (minor) — the `PREFLIGHT.json` UTC time,
an over-narrow capture description, and the missing wrapper bytes. This revision force-adds
`watch.log`, corrects F2/F3, adds `captures/run.sh` with the recorded hash (F4), and
regenerates `captures/SHA256SUMS`; `sha256sum -c` now passes 22/22. A re-check is pending on
this tip. G7 does not start until the re-check returns ACCEPTED.

## Next

G7 handoff under the published runbook: pass this sealed audit root as `--audit` and the
49 admitted G1 chunk directories as `--chunk` arguments to `r1.c3.d3.assemble`; then the
one-time D.3a analysis. Paper C (b) was started on deepthought at `2026-12-01T04:04:36Z`
after this audit exited (`paperc-b-measure-20261201`); its own record is in the round report.
