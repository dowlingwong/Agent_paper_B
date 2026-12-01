# Independent review — D.3a terminal audit completion and seal (compute/20261201-02)

**Tip reviewed:** `85d754a6c239e0a5abb7dad5048162a2e1243cfc` (branch
`compute-20261201-02-d3a-audit-seal`).
**Base:** `origin/main` `577fadab8d54358778fdab7da7d930d543fd1346`; `git merge-base HEAD origin/main`
is the base. The unit changes only the report directory (23 files, 19,630 insertions; no code).

I created a separate worktree at `.worktrees/d3a-audit-seal-review-20261201` from the unit tip; the
unit branch was not modified. Remote checks were read-only against `deepthought`.

## Checks run

### Authority and identity

```sh
git rev-parse HEAD                      # 85d754a6c239e0a5abb7dad5048162a2e1243cfc
git merge-base HEAD origin/main         # 577fadab8d54358778fdab7da7d930d543fd1346
sha256sum docs/r1/authorizations/d3a_audit_20261130.md
# 8e4d206ac68faf0ae8b082ad40a1ceb182602faf6e43a64079f44a3cfd046ef7  (matches authority)
sha256sum docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md
# 259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af  (matches frozen rev 7)
sha256sum docs/r1/runbooks/D3A_TERMINAL_AUDIT_20261130.md
# 82d590d016e212c86b0635634de40dd7d879c65fbab93fc15f1f3fc4ce88a0f9
sha256sum docs/r1/reports/d3a_terminal_audit_20261201/capture_remote.sh
# 14a781b66a0c9a9a79d416f0dc11437b9acf9672d2224b3e4eb96ee4c02e0668  (matches RECORD)
```

The authority document hashes and the frozen pre-declaration hash match the values in `RECORD.md`.
`PREFLIGHT.json`'s four authority hashes (`PLAN.md` `746c3f6f…`, `d3a_20261129.md` `80e65daf…`,
rev 7 `25960536…`, addendum `8e4d206a…`) also match the files in the reviewed tree.

### Capture manifest

```sh
cd docs/r1/reports/d3a_terminal_audit_20261201/captures
sha256sum -c SHA256SUMS; echo "EXIT:$?"
```

All 20 committed capture files are `OK`, but the manifest also lists `watch.log`:

```text
sha256sum:  watch.log: No such file or directory
EXIT:1
```

`captures/SHA256SUMS` line: `9a648af258f9a20c3067905f1436aeabac8835cb3aa16ca980ec9b432401fbfb  watch.log`.
`captures/watch.log` is not in `git ls-files`. On `deepthought`,
`sha256sum /work/dwong/d3a_audit_20261130/watch.log` returns the same
`9a648af258f9a20c3067905f1436aeabac8835cb3aa16ca980ec9b432401fbfb` (1,289 bytes), and the live
capture directory `seal-capture-20261201/` contains that file. The file is therefore missing from the
commit, not corrupt on the host.

### Live audit root

Remote root `/work/dwong/d3a_audit_20261130/out-d3a-terminal-audit-20261201-a`:

| Check | Result |
|---|---|
| `cat /work/.../run.exit` | `0` |
| `cat out/COMPLETE.json` | `{"campaigns": 882, "groups": 7, "run_id": "d3a-prod-20261128-a", "status": "complete"}` |
| `STOP.json`, `CAPACITY.json` | both absent |
| `wc -l` | `Y_final` 882, `Y_keep` 3,656, `Y_w` 3,528, `g7_rows` 7,934 |
| `sha256sum out/SHA256SUMS` | `85f436364ac5ace6aeecf1f9f329d6b55912f7785b9c631ec6962b8cc0c34e86` |
| `sha256sum` of the nine RECORD-table artifacts | all match the table in `RECORD.md` |
| `(cd out && sha256sum -c SHA256SUMS)` rerun | exit `0`, 19,080 `OK`, 0 `FAILED` |

`parts/` has seven groups (`A0`, `A0R`, `A1`, `A2`, `EGATE`, `FIXR3`, `LADDER`), 126 campaign
directories each, 882 total, and 882 `Y_final.jsonl` part files. `out/SHA256SUMS` has 19,080 entries.

Staging and launch identity:

| Check | Result |
|---|---|
| `find staged-20261201-a -type f \| wc -l` | 8,838 |
| `sha256sum staged-20261201-a/SHA256SUMS` | `458c38408f300981b63461188f20d0f0cb4e5fa3bcbde9484ac050e718869867` |
| `(cd staged-20261201-a && sha256sum -c SHA256SUMS)` | exit `0`, 8,837 `OK`, 0 `FAILED` |
| `sha256sum staged-20261201-a/a02_admission.json` | `6172f10529d2fe6b9132888d9ad8f4d2a19b2e9c2e485c8d2bd376276826547a` |
| `sha256sum run.20261201T025238Z.out` | `c84126303f4a036672efd7b36de359ca2869d8c96a6b453b917deade5ba3a5db` |
| `watch.log` | watcher `2462496`; GO `2026-12-01T02:52:38Z`; run PID `2842844`; finish `03:55:56Z` `rc=0` |
| `run.pid` | `2842844` |
| `PREFLIGHT.json` | `16` workers, manifest `2b7e4470888f8047905ba80c064c09bda8d5cf1c70a15a4c8939c684ae16f577`, staging seal `458c3840…` |

The elapsed time from GO `02:52:38Z` to finish `03:55:56Z` is 1 h 03 m 18 s, matching `RECORD.md`.
`PREFLIGHT.json`'s UTC mtime is `2026-12-01 02:54:14.889594440 +0000`; the first audit log line is
`03:54:17` local (CET) = `02:54:17Z`, so preflight was written immediately before dispatch.

### `Y_final.jsonl`, the 13 unaudited finals, and the other aggregates

Checked without printing any `Y` or `y_raw` value:

- 882 records; `final=true`, `k=10`, positive finite `sigma_node`, finite `Y` and `y_raw` for all;
  `Y = y_raw / sigma_node` within floating-point tolerance; 882 unique
  `(arm, node, instance_id, repetition)` keys.
- 49 `(arm, node)` pairs, each with 18 instances; 126 instances, each present in all seven arms.
- 869 rows `audited=true`; 13 rows `audited=false`. All 13 have `rule = "incumbent equals start"`,
  `config_sha256 == start_config_sha256`, `runs = []`, `y_raw = 0` and `Y = 0`; all have
  `final=true`, `w=20`, `repetition=0`, `ended_on="worker_runs"`; 10 are `openml_breast_w`, 3 are
  `openml_sonar`. This matches the pre-declaration §7.1 rule and `RECORD.md`.
- The audited rows have exactly the ten per-instance seeds `6701–6880` in `seeds` and `runs`; every
  incumbent/start metric and every delta is finite; 0 bad seed records.
- Every `audit_record` exists and its `record_sha256` matches the file (882/882).
- Every row's `sigma_node` equals the corresponding `PREFLIGHT.json` `sigma_node` value.
- `Y_keep` 3,656 rows; `Y_w` 3,528 rows (132 have `y_raw: null` and `missing_w: true`, as expected
  for `w` above the campaign's final `w`); `g7_rows` 7,934 rows, every row has exactly the six keys
  `campaign_id, config_sha256, keep_run, point, schema, y_raw`, and every `y_raw` is finite.

The 13 were independently re-checked against the staged `snapshots/final.json` files, recomputing the
canonical configuration hash from the file maps (`json.dumps(sort_keys=True, separators=(",",":"))`
per the audited `snapshots.py` algorithm). For all 13, the recomputed incumbent hash equals the row's
`config_sha256`, the recomputed start hash equals the row's `start_config_sha256`, the snapshot's own
`config_sha256` equals the recomputed incumbent hash, and `incumbent_config == start_config`. The
launcher code at `c577cd8fa` (`r1/c3/d3/audit.py`, `audit_snapshot`) implements
`if w == 0 or inc_sha == start_sha: rule = ...; y_raw = 0.0` and writes `audited=False`; `_run_groups`
and `_merge` count all 882 parts without an `audited` gate. The launcher's acceptance of these 13 is
consistent with §7.1.

The admitted charged-failure rate is corroborated: `1,615 / 17,368 = 9.29871 %`, the value in the
admission capture and in `RECORD.md`.

### Co-tenancy

Independent parse of `out/cotenancy.log` (no values from `Y_*`):

| Field | Result |
|---|---|
| samples | 728 (1 `prelaunch`, 727 `during`) |
| `free_for_others` | minimum `31.43` of `40` CPUs; 0 samples below `10` |
| `ok` field | `true` on 728/728 samples; capture summary `all_ok: true` |
| `our_workers` | maximum `16`; prelaunch sample `0` |
| first / last `utc` | `2026-12-01T02:54:15.146989+00:00` / `2026-12-01T03:55:00.138171+00:00` |

This matches `RECORD.md` and `captures/cotenancy_summary.json`.

### No committed `Y` values

Scanning `captures/` for `Y`, `y_raw`, `val_score`, `train_loss` and per-campaign metric rows finds no
`Y` or `y_raw` value. `runlog.tail.txt` does contain 13 per-trial lines with
`metrics={'val_score': …, 'train_loss': …}`; these are campaign trial metrics, not the D.3a audit
`Y`, and no `Y`/`y_raw` is exposed.

## Findings

### F1 — BLOCKING: `captures/watch.log` is listed in `captures/SHA256SUMS` but absent from the commit

`sha256sum -c SHA256SUMS` in `docs/r1/reports/d3a_terminal_audit_20261201/captures` exits `1` with
`watch.log: No such file or directory`; the other 20 files are `OK`. The live file exists on
`deepthought` and hashes to the manifest value `9a648af2…`, so the capture itself is recoverable. But
as committed the capture seal does not verify, and `RECORD.md`'s statement that
"`captures/SHA256SUMS` covers every captured file" is false. Commit `captures/watch.log` (1,289
bytes, metadata only) or regenerate the manifest without it, then re-verify.

### F2 — MINOR: `PREFLIGHT.json`'s stated time is one hour off

`RECORD.md` says `PREFLIGHT.json` was "written 03:54Z before dispatch". The file's UTC mtime is
`02:54:14.889Z` (`03:54:14` local CET), and dispatch began at `02:54:17Z`; the correct UTC time is
`02:54Z`. The "before dispatch" relation is true, but the `03:54Z` stamp is a local-time value
mislabelled as UTC. Correct the record.

### F3 — MINOR: the capture description overstates "only metadata"

`RECORD.md` says `captures/` "contains only metadata, hashes, counts and the seal-verification log".
`captures/runlog.tail.txt` additionally contains 13 per-trial `val_score` / `train_loss` metric lines.
No `Y` or `y_raw` value is present, so the no-`Y` claim stands, but the "only metadata" sentence
should be narrowed or the metric lines removed.

### F4 — MINOR: the `run.sh` wrapper bytes are not preserved

`RECORD.md` records the wrapper hash
`7316635a181423af3e169a0992e3db06a8b4c2597c2a0682b76eda4d07433a92`, and `RUNNING.json` agrees, but
the watcher deletes `$BASE/run.sh` after each attempt (`watch.sh`: `rm -f "$BASE/run.sh"`), so the
bytes cannot be checked against the hash and are not in the commit. The runbook asks Compute to
"preserve the exact wrapper bytes in the Compute record". The hash is consistent with the
contemporaneous launch record, so this does not change the audit conclusion, but the wrapper bytes
should be preserved.

No wrong authority/artifact hash, no STOP, no `CAPACITY.json`, no audit-seal failure, no co-tenancy
breach, and no non-finite or failed seed was found. The audit evidence and the 13 start-final
acceptances are sound. F1 is a packaging defect in the capture manifest, but it is a missing capture
and the capture's own `sha256sum -c` fails, so the record cannot be accepted as committed.

FINAL VERDICT: NOT ACCEPTED @ 85d754a6c239e0a5abb7dad5048162a2e1243cfc
