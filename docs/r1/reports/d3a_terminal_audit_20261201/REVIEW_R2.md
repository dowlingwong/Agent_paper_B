# Independent re-check — D.3a terminal audit completion and seal (compute/20261201-02)

**Tip reviewed:** `2d5b2c322ea02be50ee3e9b8c71e6935425027a6` (branch
`compute-20261201-02-d3a-audit-seal`).
**Base:** `origin/main` `577fadab8d54358778fdab7da7d930d543fd1346`. The fix commit changes four
files since the first review (`85d754a6c`): `RECORD.md`, `captures/SHA256SUMS`,
`captures/watch.log` and `captures/run.sh`; no code or `Y_*` artifact changed.

I created a fresh worktree at `.worktrees/d3a-audit-seal-review-r2-20261201` from the new tip and
did not modify the unit branch.

## Disposition of the first review's findings

| Finding | Status | Evidence |
|---|---|---|
| F1 — `watch.log` listed but missing | **FIXED** | `captures/watch.log` is committed; its sha256 is `9a648af258f9a20c3067905f1436aeabac8835cb3aa16ca980ec9b432401fbfb`, matching `captures/SHA256SUMS` and the live `/work/dwong/d3a_audit_20261130/watch.log`. |
| F2 — `PREFLIGHT.json` time one hour off | **FIXED** | The live UTC mtime is `2026-12-01 02:54:14.889594440 +0000`; `RECORD.md` now says `02:54:14Z` (03:54 CET), before the first cotenancy sample at `02:54:15.146989Z`. |
| F3 — over-narrow capture description | **FIXED** | `RECORD.md` now says the capture contains metadata, hashes, counts, the seal-verification log and a 40-line run-log tail, and no per-campaign `Y`. `wc -l captures/runlog.tail.txt` is 40. |
| F4 — missing wrapper bytes | **FIXED** | `captures/run.sh` is committed and hashes to `7316635a181423af3e169a0992e3db06a8b4c2597c2a0682b76eda4d07433a92`, equal to the launch record. Its four literals match `RUNNING.json` and the reconstructed block matches the published runbook template. |

## Checks run

### Capture manifest

```sh
cd docs/r1/reports/d3a_terminal_audit_20261201/captures
sha256sum -c SHA256SUMS; echo "EXIT:$?"
```

All 22 entries verify: `EXIT:0`, 22 `OK`, 0 `FAILED`. The manifest adds `run.sh` to the 20 original
hashes plus `watch.log`; all original hashes are unchanged from the first review's manifest.

```sh
sha256sum watch.log run.sh
# 9a648af258f9a20c3067905f1436aeabac8835cb3aa16ca980ec9b432401fbfb  watch.log
# 7316635a181423af3e169a0992e3db06a8b4c2597c2a0682b76eda4d07433a92  run.sh
git ls-files . | grep -E 'watch.log|run.sh'
# both are tracked
```

`captures/run.sh` contains the runbook template's `AUDIT_CODE`, `ATTEMPT`, `STAGED`,
`ADMISSION_SHA`, `BASE`, `VENV`, clone/checkout, the four authority overlays, the one-thread caps
and the `audit_launcher run` exec. A scripted check confirmed the four literals equal `RUNNING.json`
values and the file hash equals `RUNNING.json`'s `run_sh_sha256`. The record honestly labels it a
reconstruction; because it hashes to the digest recorded at launch, the bytes are the audited
wrapper bytes.

### Live audit root (unchanged)

Remote root `/work/dwong/d3a_audit_20261130/out-d3a-terminal-audit-20261201-a`:

| Check | Result |
|---|---|
| `cat /work/.../run.exit` | `0` |
| `cat out/COMPLETE.json` | 882 campaigns, 7 groups, `status: complete` |
| `STOP.json`, `CAPACITY.json` | both absent |
| `wc -l` | `Y_final` 882, `Y_keep` 3,656, `Y_w` 3,528, `g7_rows` 7,934 |
| `sha256sum out/SHA256SUMS` | `85f436364ac5ace6aeecf1f9f329d6b55912f7785b9c631ec6962b8cc0c34e86` |
| all nine RECORD-table artifact hashes | match the table |
| `(cd out && sha256sum -c SHA256SUMS)` rerun | exit `0`, 19,080 `OK`, 0 `FAILED` |
| `watch.log`, `run.pid`, run log | watcher `2462496`; run PID `2842844`; run log `c8412630…`; finish `03:55:56Z` `rc=0` |

The staging root is still 8,838 files with seal
`458c38408f300981b63461188f20d0f0cb4e5fa3bcbde9484ac050e718869867` and admission
`6172f10529d2fe6b9132888d9ad8f4d2a19b2e9c2e485c8d2bd376276826547a`.

### `Y_final`, the 13 start-final rows, and the other aggregates

Re-ran the compact integrity check without printing any `Y` value: 882 records, all `final=true`,
all `k=10`, all `sigma_node` positive and finite, all `Y` and `y_raw` finite, 882 unique
`(arm, node, instance_id, repetition)` keys, 49 `(arm, node)` pairs, 126 instances. 869 rows are
audited; 13 are start-final (`rule = "incumbent equals start"`, `config_sha256 ==
start_config_sha256`, `ended_on = worker_runs`, 10 `openml_breast_w` and 3 `openml_sonar`).
`g7_rows` has 7,934 rows with the six expected keys. This is unchanged from the first review and
matches `RECORD.md`.

### Co-tenancy

Independent parse: 728 samples (1 prelaunch, 727 during), minimum `free_for_others` 31.43 of 40
CPUs, 0 samples below 10, `ok` true on 728/728, maximum `our_workers` 16. Matches the record.

### No committed `Y` value

Scanning the corrected `captures/` for `"Y":`, `y_raw`, `Y_final`, `Y_keep` and `Y_w` finds only
file names and hashes, never a per-campaign `Y` or `y_raw` value. `runlog.tail.txt` still has 13
per-trial `val_score`/`train_loss` lines; these are campaign trial metrics, not the D.3a audit
`Y`, and the record no longer describes the capture as metadata-only.

## Findings

No blocking finding. F1–F4 from the first review are resolved. Two non-blocking notes:

- The `02:54:15Z` sample is the **prelaunch** sample (`our_workers=0`); the first `during` sample
  is `02:54:20.149Z`. The record's "before the first dispatch sample" is therefore a slight
  terminology shorthand, but the timestamp and the before-dispatch relation are correct.
- The reconstruction argument for `captures/run.sh` is digest-based, as the record states. It is
  sound for a collision-resistant hash and is the only available reconstruction because the
  watcher deleted the original.

The audit evidence is otherwise intact: exit 0, 882/7, no STOP/CAPACITY, seal 19,080/0, matching
authority and artifact hashes, verified 13 start-final rows, and the same co-tenancy result. The
capture now verifies 22/22.

FINAL VERDICT: ACCEPTED @ 2d5b2c322ea02be50ee3e9b8c71e6935425027a6
