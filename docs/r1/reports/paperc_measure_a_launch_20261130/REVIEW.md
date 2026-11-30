# Independent review — Paper C measurement (a) launch record

Deliverable-Tip: f10bd7ae4a6d86196832f74f42d17181e4c58c9c
Reviewer: independent subagent, 30 Nov 2026

Reviewed the launch record, its captures and the live remote scene. Read-only: no job, seal or
remote state was started, stopped or signalled.

## Verified independently

| Check | Evidence | Result |
|---|---|---|
| Note sha256 | `git show cf4ed93b:docs/r1/authorizations/paperc_measure_a_20261127.md \| shasum -a 256` | `f812aa611e67f6e4200fbaabf1375706235dffc34501bd7b9794d9d1e09a1694` (match) |
| Joint review sha256 | `git show cf4ed93b:docs/r1/reviews/PAPERC_MEASURE_JOINT_BINDING_REVIEW_20261130.md \| shasum -a 256` | `7acd61c221eb77c54e798963e2ac301bf92eeee82c680961f5fe974354606bd0` (match); contains `Code-Commit: 9f8edcc12a313fba89b58c31ead4b6b34982ff72` and `Verdict: ACCEPTED` |
| PLAN row | `docs/r1/PLAN.md:1837` at `cf4ed93b` | row `R1-PAPERC-MEASURE-A-LAUNCH` contains the exact note sha; review sha is cited as prefix `7acd61c2…`, full sha in the note key block matches the file |
| Code pin | `git merge-base --is-ancestor 9f8edcc12a313fba89b58c31ead4b6b34982ff72 cf4ed93bd8f88d50734a1b7564c22ec45c8a9e47` | ancestor = yes |
| Registry | `git show cf4ed93b:paperC/seeds/registry_v1.json \| shasum -a 256` | `15ed0260952ace21c635c4c06dadbbe3bf41c8a4a557f9cce30f8842c495f0f9` (match) |
| Plan reproduction | exported trees at `9f8edcc1` (code) and `cf4ed93b` (published), ran `PYTHONPATH=paperC/src python3 -m paperc.incumbent_audits prepare --paper <published> --out <plan>` | plan sha256 `3638543c5a3b9fdb83bee947625d6778e40d3387bedf741d12327bdb25ec74db` (match) |
| Plan counts | parsed the reproduced plan | 144 roots, 452 retained edges, 496 unique `(node, block, config)` jobs, 4,960 executions, 72 blocks `10900000–10900719`; per-node table matches the record exactly |
| Runtime | `git show cf4ed93b:docs/r1/reports/paperc_measure_a_runtime_20261130/RUNTIME.json` | sha256 `fdf2fbf33f68af9ddb8eda3af01bf62154168e2c7cf42f6a1ba4de3a4f0e624f`; `expected_worker` agrees with `captures/worker_runtime.txt` |
| Worker fingerprint | remote probe of `/ceph/dwong/r1_prepare_20261025/venv/bin/python3 -B` on deepthought2 | Python `3.13.15`, sklearn `1.8.0`, numpy `2.4.4`, scipy `1.17.1`, pandas `3.0.3`, `package_list_sha256 a089bbf1…` (match) |
| Launch form | read `/ceph/dwong/paperc_measure_a_20261130/run_measure_a.sh` | wrapper exports `PATH`, `AR_HARNESS_ROOT`, `PYTHONPATH=.:paperC/src`, `cd "$PAPER"`, then runs the note's `run` with the six paths (`python3` for the note's `python`); equivalent to the signed form |
| Fresh attempt | `ls /ceph/dwong/paperc_measure_a/` | only `20261130T0925Z-a01`; `/ceph/srv/dwong/paperb/paperc_measure_a/` absent; no earlier seal/out with this id |
| Live checkouts | deepthought2, `/ceph/dwong/paperc_measure_a_20261130/{paper,published}` | `paper` clean at `9f8edcc1…`; `published` clean at `cf4ed93b…`; `origin/main` at the same commit |
| Live out | deepthought2, `.../20261130T0925Z-a01/out` | present with `plan.json`, `runtime.json`, `workers/` |
| Live run | deepthought2, `run.log`, `run.status`, journal mtimes | at `2026-11-30T09:24:09Z`: 104 journal rows, last append `09:22:33Z`, log progressing, `run.status` empty; process alive |
| Seal | deepthought2, `/ceph/srv/dwong/paperb/paperc_measure_a/20261130T0925Z-a01` | absent at `09:24:09Z`, consistent with the record's in-flight batch |
| tmux | `tmux ls` on deepthought, one successful attempt | session `paperc-measure-a-20261130` exists (created 10:03:29 local); pane command/pid not retrievable (later SSH attempts hung) |
| STOP evidence | deepthought2, `out/workers/*.jsonl` | exactly three `success:false` rows: `digits_mlp` seeds `10900000` (`600.271 s`), `10900010` (`600.2773 s`), `10900010` (`600.3067 s`), all `failure:"run_command timed out after 600s"`, `metric:null`, `changed_files:false`; the other 99 rows in that 102-row snapshot were successes |
| STOP path | code at `9f8edcc1`, `paperC/src/paperc/incumbent_audits.py` and `r1/c3/audit.py` | `audit.run_config(..., stop_on_invalid=True, stop_on_failure=True)` breaks on the failed seed and raises; `run()` catches, writes `out/STOP.json`, re-raises; wrapper captures `rc` and seals |
| STOP clause | note text | "A missing input, failed replay, mismatched pin, invalid seed result or incomplete audit requires STOP and preservation of the scene." |

## Findings

**F1 — medium: committed launch capture is not the live capture (hash mismatch).**
`captures/launch.txt` has sha256 `bc81ad081ad045493afa399ec729f66493e2a822e6259c1165d03afbf3b629ad`;
the live `/ceph/dwong/paperc_measure_a_20261130/preflight/launch.txt` has sha256
`e4a01734510663ca507db3de18f3bb3e3111c6457eccbc313cb997cc8cc9c44c`. The only difference is
`start_utc`: committed `2026-11-30T09:03:29Z (wrapper host_record)` vs live
`2026-11-30T10:03:32Z (wrapper)`. The committed UTC value is correct and is corroborated by
`host_record.txt` (`09:03:29Z`), `run.log` (`=== RUN START 2026-11-30T09:03:30Z ===`) and directory
mtimes; the live file appears to have written local CEST time with a `Z` suffix. Fix: restore the
raw live bytes and annotate the source timestamp error (or explicitly disclose the normalization);
do not silently edit a capture while its manifest presents it as the capture. Not material to the
STOP decision, but it is a record-integrity defect.

**F2 — low: STOP capture contains SSH warning noise.**
`captures/stop_evidence.txt` embeds three `** WARNING: connection is not using a post-quantum…`
lines. Its three JSON records are byte-identical to the live journal lines. Cosmetic capture
hygiene only.

**F3 — low: incorrect citation for the in-flight batch rule.**
The record says "the note allows at most one such batch"; the note contains no such sentence. The
rule is in `paperC/docs/PAPERC_MEASURE_A_RUNBOOK_20261127.md:59` ("At most one in-flight batch may
finish after the first failure"). Cite the runbook, not the note.

**F4 — low: manifest path scope is ambiguous.**
`captures/SHA256SUMS` sits in `captures/` but lists parent-relative paths (`RECORD.md`,
`commands.sh`, `captures/...`). It verifies from the report root, not from inside `captures/`.
Document the working directory or move the manifest.

**F5 — informational: STOP.json and seal are still absent.**
At `09:24:09Z` the run was alive with no `out/STOP.json` and no seal directory. The record
discloses this (in-flight batch unwinding) and the STOP is established by the three failed seed
records. The seal must be verified when the wrapper exits; do not treat this review as
verification of a seal that does not yet exist.

## Sizing deviation

The note projects ~24 min / 6.5 worker-slot hours. The observed first batch is far slower: at
`09:13Z`, 80 completed seed rows (8 configurations) consumed `1,126.2 s` = `0.313` worker-hours;
the 102-row snapshot at review time summed `7,879.5 s` = `2.19` worker-hours, already 34 % of the
6.5-hour reservation at ~2 % of the 4,960 executions. This is correctly a resource-reporting item
under R1-NO-TIMEOUT and the note sets no wall cap; no pin was changed. The 600 s figure is the
fixed audit-worker run budget, not a host-loss timeout: a seed that reaches it is a failed replay,
which the note turns into a STOP. The record now separates the two properly — the slowdown is not
itself a STOP, the three failed seed records are. The STOP treatment (no re-run, no relaxed
budget, scene preserved) is correct.

## Could not verify

- tmux pane command/pid over SSH: `deepthought` SSH hung repeatedly; one `tmux ls` succeeded and
  showed the session, but the pane query could not be completed. The run is confirmed alive by
  advancing journals and `run.log` on shared `/ceph`, not by the pane.
- The `/tmp` scratch tree on deepthought is node-local and not visible from deepthought2.
- "No Paper B CPU demand at dispatch" is not reconstructible post hoc; `host_record.txt` shows
  load 0.75/0.87/0.60 and the runner's own `sched_getaffinity >= workers + 10` check passed because
  the run started. No contradicting evidence was found.
- The 40 CPUs / affinity width 40 values are the preflight capture; they were not re-probed on
  deepthought because of the SSH hang.

Original verdict at tip f10bd7ae4: ACCEPTED WITH MINORS

---

## Re-check addendum — tip 4211152e1

Delivered-Tip: 4211152e1d4f782a04036f3dc36faed671a07e43
Re-checked: 30 Nov 2026

This addendum supersedes the Deliverable-Tip above. The original review is kept unchanged; the
F1–F4 findings were re-checked against the new tip and the live remote.

| Finding | Re-check | Result |
|---|---|---|
| F1 raw launch capture | `shasum -a 256 captures/launch.txt` = `e4a01734510663ca507db3de18f3bb3e3111c6457eccbc313cb997cc8cc9c44c`; `cmp` against live `/ceph/dwong/paperc_measure_a_20261130/preflight/launch.txt` | byte-identical; `captures/launch_annotation.txt` (`e196b215…`) discloses the CEST/`Z` error; RECORD keeps the authoritative `09:03:29Z` |
| F2 STOP capture noise | `grep -c 'WARNING: connection' captures/stop_evidence.txt` | 0; the three JSON records are byte-identical to the live failed journals |
| F3 runbook citation | RECORD lines 133–134 | cites `paperC/docs/PAPERC_MEASURE_A_RUNBOOK_20261127.md` line 59 and states the signed note itself does not allow the batch |
| F4 manifest scope | `shasum -a 256 -c SHA256SUMS` from the report directory | 10/10 OK; manifest now at the report root with report-relative paths |
| F5 seal pending | deepthought2 `/ceph`, at `09:26:12Z` | `out/STOP.json` and seal still absent; run alive (109 journal rows, last append `09:25:25Z`); record discloses this as an open item |

No new findings on the F1–F4 changes; `git diff f10bd7ae4..4211152e1` touches only the record,
manifest, launch capture, annotation and STOP evidence. F5 remains an open verification item for
the wrapper exit, not a defect in this record.

Verdict: ACCEPTED
