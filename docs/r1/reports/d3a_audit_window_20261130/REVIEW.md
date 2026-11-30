# Independent review — D.3a terminal-audit deepthought window (`compute/20261130-13`)

**Reviewer:** fresh independent reviewer (`reviewer-d3a-window`); not the author of this record, its captures or its projection.
**Date/time:** 2026-11-30T11:17:43Z (UTC).
**Tip reviewed:** `66c29b28f69b2567a04ab6ad994917fdadb914d2` on `compute-20261130-13-d3a-audit-window-review`.
**Deliverable tip:** the same hash is `origin/compute-20261130-13-d3a-audit-window`; the tip's parent is `cc6c9bb52c3190ed58d35a4cf8d821cb481eb98b` (`origin/main`).
**Result:** the substantive projection, the "no per-chunk audit" finding, the host checks, the audit environment, the G.5 continuation and the window logic re-derive / re-check correctly. **One material delivery defect:** the record's sole projection input, `captures/d3a_a02_driver.log`, is not in the branch, so `sha256sum -c SHA256SUMS.txt` fails. The record is not acceptable in its delivered form until that capture is committed and the manifest verifies.
**Re-check (2026-11-30T11:21:42Z):** at `b42c2483ffa7ad5fed7029ec40ef38e9d14b9700` F1–F7 are fixed; one new minor F8 remains (`captures/projection.stdout` is stale). The final verdict is now `ACCEPTED WITH MINORS`; see the re-check addendum at the end.
**Final re-check (2026-11-30T11:23:47Z):** at `609e8d3af42b231f2084c32b05163270644e0668` F8 is fixed: `sha256sum -c SHA256SUMS.txt` verifies 20/20, and `captures/projection.stdout` is byte-identical to `python3 analyze_window.py` and `projection.json` (`d0716a54…`). The final verdict is `ACCEPTED`; see the final addendum at the end.

## What I re-verified

### 1. Base, tip and push

```text
$ git rev-parse HEAD
66c29b28f69b2567a04ab6ad994917fdadb914d2
$ git rev-parse HEAD^
cc6c9bb52c3190ed58d35a4cf8d821cb481eb98b
$ git branch -r --contains 66c29b28f69b2567a04ab6ad994917fdadb914d2
  origin/compute-20261130-13-d3a-audit-window
```

The tip contains the record; its parent is `origin/main` `cc6c9bb52`; the deliverable tip is pushed. `git status` in the review worktree was clean before this review file.

### 2. SHA256SUMS and cited hashes

Run in `docs/r1/reports/d3a_audit_window_20261130/`:

```text
$ sha256sum -c SHA256SUMS.txt
sha256sum:  ./captures/d3a_a02_driver.log: No such file or directory
./analyze_window.py: OK
./captures/ada_d3a_snapshot_20261130T110445Z.txt: OK
./captures/d3a_a02_chunks.tsv: OK
./captures/d3a_analysis.py: OK
./captures/d3a_failure_analysis_28chunks.json: OK
./captures/d3a_failure_analysis_28chunks.stdout: OK
./captures/deepthought_audit_env_20261130T110445Z.txt: OK
./captures/deepthought_snapshot_20261130T110445Z.txt: OK
./captures/deepthought2_paperc_20261130T110445Z.txt: OK
./captures/kept_incumbent_count.json: OK
./captures/projection.stdout: OK
./captures/sha256_inputs.txt: OK
./captures/snapshot_utc.txt: OK
./captures/tasl2_g5_20261130T110445Z.txt: OK
./captures/tasl7_proposer_20261130T110445Z.txt: OK
./COMMANDS.md: OK
./projection.json: OK
./RECORD.md: OK
EXIT=1
```

Eighteen entries verify; the nineteenth (`./captures/d3a_a02_driver.log`) is absent. `git ls-tree -r HEAD` does not contain it, `git rev-list --objects --all` has no object for it, and `.gitignore:3:*.log` ignores it. The cited hash `cce56cabe2c6124181701624193c47b21a7b58061fd506910a0cf70c9eaf6179` is nevertheless correct for the live remote file (see below), so the defect is delivery, not a wrong hash.

Recomputed locally:

```text
chunks.tsv                         2114b8817cc5757e7ad5acedfd58adb9646b93e34f0a56bebb3601c8f0d1b2f4  (49 lines)
d3a_analysis.py                    426d7fc01813a882c502e5591502607c1b2e294d715f1ec9bd88a34df39b498f  (= compute/20261130-09 analysis.py, byte-identical)
d3a_failure_analysis_28chunks.json 4d30f7787bcfd180e06549f912d91c8a56cc406c611eb30a32cd14940672c900
projection.json                    5cf35c58000160a2ed10d192f6b19a6813af55720745fab597e7521267a6818e  (= captures/projection.stdout)
RECORD.md                          34116cbce79bdff16ec8f8c6f00c51010e93582dc959c3e5abfd9ff501d7aa0e
```

All four hashes cited inside the record (`driver.log`, `chunks.tsv`, analysis JSON, analysis.py) and the projection hash re-derive correctly for the files that exist. The remote driver log is:

```text
$ ssh ada_server 'cd /data1/zli538/paperb_d3a_20261129 && sha256sum work/.../driver.log && wc -l work/.../driver.log'
cce56cabe2c6124181701624193c47b21a7b58061fd506910a0cf70c9eaf6179  work/.../driver.log
124 work/.../driver.log
```

### 3. Projection arithmetic, re-derived independently

I piped the live 124-line driver log through my own parser (not `analyze_window.py`):

```text
starts=29 ends=28 done=[1..28]
n=28 mean=34.628 median=39.042 p90=51.883 min=8.850 max=62.417 sum_h=16.160
last_seal=2026-11-30T10:39:33Z  chunk_29_start=2026-11-30T10:39:34Z
central (mean)  = 2026-11-30T22:46Z
median          = 2026-12-01T00:19Z
slow tail (p90) = 2026-12-01T04:49Z
```

This exactly reproduces `projection.json` and `captures/projection.stdout`. I also confirmed the 28 finalized chunks all have `chunk_rc=0`, chunk 29 is the only started-and-unfinished chunk, and 21 chunks (30–49) are pending.

The audit bounds re-derive as well:

```text
10,080 runs × 4.68 worker-s / 16 workers / 60 = 49.14 min; 10,080 × 4.68 / 3600 = 13.104 worker-h
Y(w) 3.6× = 176.90 min = 2.948 h; 7× = 343.98 min = 5.733 h
kept 2,805 × 10 × 4.68 / 16 / 60 = 136.74 min = 2.279 h
total 6.046 h (low) to 8.831 h (high); 10 h reservation.
```

The kept-count side is also correct: I re-ran the counts-only query on Ada and got **504 campaigns, 1,603 kept** (`1,603 / 504 = 3.1806`; `× 882 = 2,805`). `captures/kept_incumbent_count.json` matches. The 28 chunks × 18 campaigns = 504; 49 × 18 = 882.

### 4. "No per-chunk audit" — verified

- The live a02 `driver.log` has no audit stage; the word `audit` occurs only in the `pydeps_audit_ada` shim path of the environment check.
- All 28 `runs/*/summary.json` have `stage: "a"`, `schema: "r1_d3_chunk_summary/v1"`, and no `audit` field/stage. The actual key set is `arm, campaigns, campaigns_detail, ended_on, llm_calls, node, repetition, schema, stage, worker_runs`.
- `find runs -maxdepth 6 -iname "*audit*"` on Ada returns nothing; the only audit-named directories at the run root are the Python dependency shims `pydeps_audit` / `pydeps_audit_ada`.
- On deepthought, `find /ceph/dwong -maxdepth 3 \( -iname "*d3a*" -o -iname "*d3-audit*" -o -iname "*d3_audit*" \)` returns nothing; `/work/dwong/d3-audit-harness-20261128` is only the harness checkout (HEAD `9bb416805175149eb87b71f28d77530572aa4bce`), with no audit output tree; `pgrep -u dwong` found no `d3`/`audit_g`/`r1.c3` process.
- The G.5 audits on TASL-2 (`mlgym_fmnist`) are a separate campaign and do not supply a D.3a audit row.

So the record's "per-chunk D.3a audits already done: 0; all 49 chunks await the terminal audit" is correct.

### 5. Host snapshots (read-only SSH)

**deepthought** at the record's `11:04:48Z` snapshot: host `deepthought`, 40 logical CPUs, load `0.44 / 0.56 / 2.23`, 5 sessions (`sweber` ×4, `friemer` ×1), heaviest process `htop` 8.0 %, `0` `dwong` HTCondor jobs (1 job of another user), `/work` 862 G free, `/ceph` 332 T free, and no `dwong` D.3/Paper C/audit process. My independent re-check at `11:13:33Z` found load `1.39 / 0.89 / 1.61`, the same 5 sessions, 0 `dwong` jobs, and still no audit process. There was a transient `dwong` `git worktree add` for `/ceph/dwong/paperc_measure_b_20261130` at 11:13Z (C(b) preparation); it is not a C(b) worker and does not contradict the 11:04Z snapshot.

**Ada**: 28 `summary.json` files; chunk 29 `A0__openml_ionosphere__r0` is running (`campaign_chunk`, pid 3229040, started `10:39:34Z`); the driver-log tail matches the record; `chunks.tsv`, `manifest.json` and `driver.log` hashes match the captures.

**deepthought2** at `11:07:05Z`: load 8.34, 529 GiB free, no `paperc`/`v22`/`apptainer`/`d3b` process. The two L40S cards were used by `lbogner` (pid 4022128) and `bmaier` (pid 847292), i.e. other users, as the record says. Paper C (a)'s a01 attempt has `out/STOP.json` and is sealed at `/ceph/srv/dwong/paperb/...`; a02 is not launched (only a `dt2_attest_20261130` preparation tree exists).

### 6. Audit environment and P8

On deepthought:

```text
$ /ceph/dwong/r1_prepare_20261025/venv/bin/python3 --version
Python 3.13.15
$ .../python3 -c "import sklearn,numpy,pandas,scipy;print(...)"
1.8.0 2.4.4 3.0.3 1.17.1
$ git -C /work/dwong/d3-audit-harness-20261128 rev-parse HEAD
9bb416805175149eb87b71f28d77530572aa4bce
```

This matches rev 7 §7.2. `docs/r1/reviews/D3A_P8_HOST_RECHECK2_20261128.md` at `b70cfa01` begins `Verdict: ACCEPTED`; `b70cfa01` is an ancestor of `origin/main`, and the review file is unchanged at the tip.

### 7. G.5 continuation

On TASL-2:

```text
$ cd .../mlgym_fmnist/audits-wave1/chunk-0/attempt-1 && sha256sum -c SHA256SUMS
out.tar: 成功  job_record.json: 成功  diagnostics.json: 成功
$ cat .../mlgym_fmnist/wave_checks_wave1.json
{"stops": [], "utc": "2026-11-30T10:32:20Z", "warnings": [], "wave": 1}
```

The `audits-wave1` node log (`mlgym_fmnist-20261130T082309Z-2978481.node.log`) contains `"job": "audits-wave1"` and `NODE_EXIT=0`. All campaign pids are alive: tmux `3069276`, `3069277`, wrapper `3069279`, `3069289`, `g5_tasl.py run` `3069291`, `audit_g5` `3069615`; `attempt.json` is `{"attempt": 1, "pid": 3069291, "hostname": "TASL-2", "started_utc": "2026-11-30T11:04:45Z"}`; the node log is `mlgym_fmnist-20261130T110443Z-3069279.node.log`. The spec hash is `7dcc581573f84044495006865ff3e6966dab3b0e49ad53afff873b7e41dfaa4e`; checkout HEAD is `2178bc6e1d6ae9e2c58fbe57ca42b955dc09dd8a`, an ancestor of `origin/main` `cc6c9bb52`; `server_record.json` is `8069cc5588e9e02246f98d370eb34c4fd0923a9014adcad4f6841019f13e7721`; TASL-7 pids `3096384` (`g5_tasl.py serve`) and `3096456` (`llama-server`) are alive and `/health` answers. The strict note check returns `{"ok": true, "K": 10, "mode": "strict"}`.

### 8. Window logic

The record's trigger is the **chunk-49 seal**, not a date or clock: "the audit starts when the design is complete, whenever that is" and "the trigger is the chunk-49 seal, not a date or clock." The 10 h is a planning reservation ("planned 10 h maximum"), not a STOP; the completion record releases it. This is consistent with `R1-NO-TIMEOUT`: no wall-clock limit decides a D.3a check or outcome. The C(b) exclusion is operational: C(b) may use deepthought before the audit, no C(b) worker during it, and C(b) should not start a root that cannot finish before the earliest plausible start. That is phrased so the coordinator can publish it, subject to F5 below (the word "infrastructure interruption" needs the right citation).

### 9. Prohibited reads

No label, test or evaluation value is read. `captures/d3a_analysis.py` reads only `summary["worker_runs"]`, `summary["campaigns"]` and the failure fields (`campaign_id`, `campaign_kind`, `success`, `role`, `j`, `step`, `failure_class`, `budget_index`, `execution_status`, `failure_category`) of `runs.jsonl`; it does not touch `parsed_metrics`. The kept count reads only `decision_made.payload.decision == "kept"`. The analysis JSON contains failure IDs and hashes, not metric values. The host captures contain process names/UUIDs, not labels. I found no evidence of a label read.

## Findings

**F1 — MATERIAL, open. Missing projection capture; the delivered manifest fails.**
`captures/d3a_a02_driver.log` is listed in `SHA256SUMS.txt` and in RECORD §2/§6 with SHA-256 `cce56cab…`, but it is not in the tree, not in any git object, and ignored by `.gitignore:3:*.log`. `sha256sum -c SHA256SUMS.txt` therefore exits 1 (18 OK, 1 missing), and `python3 analyze_window.py` raises `FileNotFoundError` on the same file. The hash is correct for the live remote file and the projection is independently reproducible **from the remote host**, but the branch deliverable cannot reproduce its own central evidence. Remedy: force-add the 124-line log (`git add -f captures/d3a_a02_driver.log`) and re-commit; the manifest should then verify 19/19. This is the only material defect.

**F2 — minor, open. GPU-hours percentage is wrong.**
RECORD §5 says "GPU-hours **16.1486** (16.07 % of the 140 reporting threshold)". Even using the record's own figure, `16.1486 / 140 = 11.53 %`; the driver-sum figure is `16.1597 h = 11.54 %`. `16.07 %` corresponds to 22.50 h, not 16.15 h. The number does not affect the window, but it is a false percentage against a reporting threshold.

**F3 — minor, open. The Y(w) row mixes two upper bounds.**
RECORD §1/§2 says Y(w) is "3.6–7× the primary, cache-aware" but also "≤35,280" runs. `35,280 = 4 × 882 × 10 = 3.5 × 10,080`; the 3.6–7× basis corresponds to 36,288–70,560 runs, and the 6.0–8.8 h envelope's high end (5.733 h) uses the 7× basis. The 10 h reservation is still conservative because it uses the larger bound, but the table should state one basis (or explain that 35,280 is the four-snapshot raw bound, not the 3.6–7× bound).

**F4 — minor, open. "≈20:30Z on the fastest observed chunk pattern" is not reproducible as stated.**
From the driver log, the fastest contiguous 21-chunk window averages 34.428 min → finish `22:42Z`; the 21 shortest individual chunk durations average 28.893 min → `20:46Z`. `20:30Z` is close to the latter but is not a contiguous "pattern" and is 16 min earlier than the reproducible lower figure. It is conservative for the exclusion, but the derivation/label should be corrected (or the figure changed to ≈20:46Z).

**F5 — minor, open. The C(b) "infrastructure interruption" attribution is not in the C(b) note.**
`docs/r1/authorizations/paperc_measure_b_20261127.md` says "Reserve both resources only for a spare window" and lists STOP conditions, but it does not use "infrastructure" for a CPU preemption; the explicit "a lost forward is an infrastructure re-attempt of the root" language is in PLAN row `R1-PAPERC-MEASURE-B-LAUNCH`, and the "Paper B has priority" basis is `R1-PAPERC-30NOV-DECISIONS (3)`. The substantive treatment (C(b) yields, the cut root is re-run, not an outcome) is consistent with those rows, but RECORD §4's "under the C(b) note" is the wrong citation. The coordinator should publish the exclusion with the priority row, or the C(b) launch row should state the preemption classification. The core "no overlap" exclusion is publishable.

**F6 — minor, open. Schema and manifest wording.**
RECORD §1's summary schema omits the actual `schema` key (`r1_d3_chunk_summary/v1`); the "no audit field or audit stage" conclusion is still correct (`stage: "a"`, no `audit` field). Separately, RECORD §6 says "`SHA256SUMS.txt` covers every capture"; it does not list `captures/projection_sha256.txt`, and the listed `driver.log` is absent (F1). Neither affects the substantive result.

**F7 — minor, open. The deepthought2 GPU-owner claim is not in its capture.**
RECORD §3 says the two L40S cards "were in other users' use", but `captures/deepthought2_paperc_20261130T110445Z.txt` records only UUID/memory/utilization, not owners. I independently confirmed the owners (`lbogner`, `bmaier`) at review time, so the statement is true; the capture simply does not prove it. Add the owner query or cite the check elsewhere.

## What I did not do

I did not edit the record, captures, projection or any remote state; I did not submit, stop or modify any job; I did not push. I did not read sealed labels, test values or evaluation values. I did not re-run the full 65 s co-tenancy load or the D.3a audit, and I did not verify Paper C (b)'s runner beyond the absence of a process and the signed-note wording.

## Re-check addendum — `b42c2483` (2026-11-30T11:21:42Z)

**New tip re-checked:** `b42c2483ffa7ad5fed7029ec40ef38e9d14b9700` on `compute-20261130-13-d3a-audit-window`; parent `66c29b28f69b2567a04ab6ad994917fdadb914d2`; base `cc6c9bb52c3190ed58d35a4cf8d821cb481eb98b` (`origin/main`); pushed as `origin/compute-20261130-13-d3a-audit-window`. The diff from `66c29b28f` touches exactly six files: `RECORD.md`, `SHA256SUMS.txt`, `analyze_window.py`, `captures/d3a_a02_driver.log`, `captures/projection_sha256.txt`, `projection.json`. I extracted the exact tip with `git archive b42c2483 docs/r1/reports/d3a_audit_window_20261130` and ran the checks below in the extracted report directory. No host or remote state was changed by this review.

| Finding | Status at `b42c2483` |
|---|---|
| F1 — missing driver.log / failing manifest | **FIXED / closed** |
| F2 — 16.07 % GPU-hours | **FIXED / closed** |
| F3 — mixed Y(w) upper bounds | **FIXED / closed** |
| F4 — unsupported 20:30Z | **FIXED / closed** |
| F5 — C(b) infrastructure attribution | **FIXED / closed** |
| F6 — schema / manifest wording | **FIXED / closed** |
| F7 — unevidenced deepthought2 GPU-owner claim | **FIXED / closed** |
| F8 — stale `captures/projection.stdout` | **NEW minor / open** |

**F1 fixed.** `git ls-tree -r b42c2483 -- docs/r1/reports/d3a_audit_window_20261130/captures/d3a_a02_driver.log` shows `100644 blob 57067cad90ff1dd0d9715bbc3eb02264e67139fe`; the blob is 12,334 bytes / 124 lines, sha256 `cce56cabe2c6124181701624193c47b21a7b58061fd506910a0cf70c9eaf6179`. In the extracted tip:

```text
$ sha256sum -c SHA256SUMS.txt
... ./projection.json: OK
./RECORD.md: OK
ok_count=20; exit 0
```

`python3 analyze_window.py` runs without error, twice, and both runs produce `d0716a54db61bd486e00b3508e89fe1aa09fa89841a4e7c988cb86faf1d6ad47` — byte-identical and equal to the committed `projection.json`. `git check-ignore` still matches `.gitignore:3:*.log`, but the blob is tracked and hashed, so the force-add is effective; the "not ignored" wording is loose, not a defect.

**F2 fixed.** The record now reads `GPU-hours 16.1486 (11.53 % of the 140 reporting threshold)`; `16.1486 / 140 × 100 = 11.53`. Good.

**F3 fixed.** The Y(w) row now separates the absolute `35,280` bound (`3.5×` primary, `2.87 h`) from the note's cache-aware `3.6–7×` estimate (`2.95–5.73 h`) used in the envelope. `35,280 × 4.68 / 16 / 3600 = 2.866 h`; `49.14 × 3.6 / 60 = 2.948 h`; `49.14 × 7 / 60 = 5.733 h`. Good.

**F4 fixed.** The record now uses `20:46Z`, the sum of the 21 fastest observed chunk durations: mean `28.893 min × 21` from the last seal `10:39:33Z` gives `20:46Z`; the central projection remains `22:46Z`. Good.

**F5 fixed.** The exclusion now says C(b) "must stop for the audit under Paper B priority (R1-PAPERC-30NOV-DECISIONS (3)); the C(b) note does not by itself declare that loss an infrastructure failure, so its disposition is a coordinator decision." This is the correct reading: the note's own "lost forward" re-attempt clause is not stretched to a CPU preemption, and the priority row supplies the stop. Good.

**F6 fixed.** The schema list now includes `schema`; the extracted report has 21 files and `SHA256SUMS.txt` has 20 entries, with the only unlisted file being `SHA256SUMS.txt` itself; `captures/projection_sha256.txt` is included. The record's "every file except itself (including projection_sha256.txt)" is accurate at this tip.

**F7 fixed.** The GPU-owner sentence is gone from RECORD §3; the record still states, correctly, that the deepthought2 capture shows no `paperc`/`v22` process. The owner claim is no longer made. Good.

**F8 — NEW minor, open. `captures/projection.stdout` is stale.**
`projection.json` is now deterministic (`as_of_utc = 2026-11-30T11:04:45Z`, sha256 `d0716a54…`; two runs of `analyze_window.py` produce byte-identical `d0716a54…` output and match the committed file). But `captures/projection.stdout` still contains the pre-fix run: `as_of_utc = 2026-11-30T11:09:07Z`, sha256 `5cf35c58000160a2ed10d192f6b19a6813af55720745fab597e7521267a6818e`. `sha256sum -c` passes because the manifest lists the old stdout hash, but the captured stdout no longer matches what `python3 analyze_window.py` prints today. This is a minor presentation/evidence inconsistency, not material: the primary `projection.json` is correct and deterministic, and every numeric result is unchanged. Remedy: regenerate `captures/projection.stdout` (and its `SHA256SUMS.txt` entry) or label it as the pre-fix capture.

**No new material error.** The driver-log hash is still `cce56cab…`; 28/21 progress, mean/median/p90 `34.628/39.042/51.883`, finish times `22:46Z/00:19Z/04:49Z`, audit bounds and the 10 h reservation are unchanged. The host captures and G.5 state are unchanged from the reviewed tip; the fixes are confined to the six report files above.

## Final re-check addendum — `609e8d3a` (2026-11-30T11:23:47Z)

**New tip:** `609e8d3af42b231f2084c32b05163270644e0668` on `compute-20261130-13-d3a-audit-window`; parent `b42c2483ffa7ad5fed7029ec40ef38e9d14b9700`; base `cc6c9bb52c3190ed58d35a4cf8d821cb481eb98b` (`origin/main`); pushed as `origin/compute-20261130-13-d3a-audit-window`. The diff from `b42c2483` touches exactly `RECORD.md`, `SHA256SUMS.txt` and `captures/projection.stdout`.

I extracted the exact tip with `git archive 609e8d3a docs/r1/reports/d3a_audit_window_20261130` and re-ran the two F8 checks:

```text
$ sha256sum -c SHA256SUMS.txt
... 20 entries ...
./projection.json: OK
./RECORD.md: OK
ok_count=20; exit 0

$ python3 analyze_window.py   # twice
both stdout captures: d0716a54db61bd486e00b3508e89fe1aa09fa89841a4e7c988cb86faf1d6ad47
cmp: run1 == run2 == committed captures/projection.stdout == committed projection.json
```

`captures/projection.stdout` now has `as_of_utc = 2026-11-30T11:04:45Z` and sha256 `d0716a54…`, the same as `projection.json`; the pre-fix `5cf35c58…` / `11:09:07Z` capture is gone. The `captures/projection.stdout` ↔ `python3 analyze_window.py` mismatch is closed.

**F8 fixed / closed.** RECORD §8 now records the review history (NOT ACCEPTED at `66c29b28f`, ACCEPTED WITH MINORS at `b42c2483`, F8 fixed here) and cites the review branch at `6cdd7692b` (the prior addendum; this final addendum is the next review commit). No record edit was requested or made.

No other change; F1–F7 remain fixed, the substantive projection is unchanged, and no record, capture or remote state was modified by this final re-check.

FINAL VERDICT: ACCEPTED @ 609e8d3af42b231f2084c32b05163270644e0668
