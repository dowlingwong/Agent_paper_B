# Independent review — HPO-REF production attempt 1 STOP record

**Reviewer.** `hpo-stop-reviewer`, a fresh subagent with no part in producing this record.
I made **no write on deepthought and submitted no job**; host checks were read-only SSH.
I did not read sealed or test data (I read code, manifests and campaign summaries only).

**Deliverable reviewed.** Commit `e3d516c6af54cb0e923980c6d067900f54712f9d`
(`compute-20261210-hpo-stop`), file
`docs/r1/reports/hpo_ref_stop_20261210/RECORD.md` and its `captures/`.

**Review checkout.** Fresh worktree `.wt-review-hpo-stop-20261210` on
`review-20261210-hpo-ref-stop`, created from the deliverable commit. The deliverable
branch and its files were not modified; this review branch adds only `REVIEW.md`.

## Bottom line

The substantive STOP is real and almost every quantitative claim recomputes: 252
campaigns, 5,040/5,040 worker successes, zero failures, 3.218482943 worker-hours, no
audit/table/contrast, and the `_sigma_table()` root cause is exact. The sealed run also
verifies on deepthought (11,757/11,757, rc 0).

However, the capture bundle is **not self-contained and its own advertised checksum check
fails**: `captures/SHA256SUMS` has 13 entries, but `cotenancy.log` and
`prod-20261210a.log` were not committed because `*.log` is in `.gitignore`. I hashed both
on the preserved scene; their hashes match the manifest exactly, so the fix is to
force-add them (or correct the manifest and the record). Until then the record's
claim that `captures/SHA256SUMS` verifies its 13 captures is false.

## Checks run and outcomes

### 1. Capture checksum manifest

`cd captures && sha256sum -c SHA256SUMS` returned **rc 1**:

```text
sha256sum:  cotenancy.log: No such file or directory
sha256sum:  prod-20261210a.log: No such file or directory
STOP.json: OK
campaigns.json: OK
plan.json: OK
preflight.json: OK
prod-20261210a.rc: OK
run-SHA256SUMS.txt: OK
stage-SHA256SUMS.txt: OK
traceback.txt: OK
campaign-summary.json: OK
cotenancy-summary.json: OK
root-cause.txt: OK
```

An independent hashlib loop confirmed **11 OK, 2 missing**. `git ls-tree` shows only 12
entries under `captures/` (11 payloads + `SHA256SUMS`); neither log is in the commit.
`git check-ignore -v` explains why:

```text
.gitignore:3:*.log  docs/.../captures/cotenancy.log
.gitignore:3:*.log  docs/.../captures/prod-20261210a.log
```

The two files exist in the preserved scene and match the recorded hashes:

```text
0452833c818aa7a70cfdeeb375eae2ce67a46629cda64077fc66ed7a4710722e  prod-20261210a.log
a054158bd0c80b49e6715c66cb544d1e140d9699bdda830f4cc31e635f0309b7  cotenancy.log
```

`cotenancy.log` is 124,452 bytes and `prod-20261210a.log` is 223,521 bytes, so size is
not a reason to omit them.

### 2. `campaigns.json` recomputation

Independent Python over the 252 rows:

- rows **252**, unique campaign ids **252**;
- `worker_successes` **5,040**, `worker_failures` **0**, zero-success campaigns **0**;
- `worker_seconds` **11,586.538595**, `worker_hours` **3.2184829430555557**;
- every campaign exactly **20 successes / 0 failures** (max charged draws = 20);
- arms **RS 126 / SMAC3 126**; nodes **36 each** for the seven D.3 nodes;
- every arm/node pair **18 campaigns** (14 pairs × 18 = 252);
- seeds exactly **6201–6218**, repetition 0.

`campaign-summary.json` cross-checks exactly against recomputation (all 14 `by_arm_node`
groups, totals, seconds, 0 failure rate). On the preserved scene, all **252**
per-campaign `summary.json` files say `status: complete`, all **252** `charged_runs.json`
files aggregate to 5,040 successes / 0 failures with no mismatch to `campaigns.json`, and
max `proposals` is 20 / max `worker_runs` is 20 (W = 20 and the 80-draw cap hold).

### 3. STOP record and traceback

`captures/STOP.json` has `status: STOP`, `records: 252`, `error: KeyError:
'openml_climate'`, `note_sha256:
b2c4fa1fa5116ff498c2dbcc48f66ff1aa5767ab8f3ac6ea04b1a62ecc9de96e`, and canonical
`plan_sha256: a40e4f1a71de7be66a6c02d44be48a3d7927b68d6c5202cd6a14c75dc609c3f9`.
Recomputing the canonical plan hash from `plan.json` after dropping its stored
`plan_sha256` field gives the same `a40e...`; file sha256 is `b1694cd6...`, also matching
the RECORD. `started_utc` 2026-12-10T09:15:39Z and `stopped_utc` 2026-12-10T09:41:11Z.
The latter bracket the cotenancy log (first 09:15:39Z, last 09:41:10Z).

`captures/traceback.txt` shows the `KeyError: 'openml_climate'` at
`hpo_stage.py` line **956** (`sigma = _sigma_table()`) and line **747**
(`return {node: float(table[node]["sigma_node"]) for node in D3.NODES}`); the enclosing
frames are lines 888 / 1220 / 1229. The local f09d checkout has exactly those line
numbers and calls. `prod-20261210a.rc` contains `1\n` (sha256 `4355a46b...`); the actual
file is at the stage root, not under `run/`.

### 4. Root cause

Local read-only code/JSON check (numpy 2.4.6), independent of the producer:

- `r1/c3/d3/hpo_stage.py:743-747` calls `noise_table()` with no argument; the default is
  `r1/c3/dataset.py:48` `results/r1/pilot/E1_20261022T214606Z/summary.json`.
- That E1 summary has 10 nodes but **no `openml_climate`**; the D3 node tuple includes it.
  Reproduced exactly: `KeyError('openml_climate')`.
- `results/r1/noise/D28_REPAIR_20261027/summary.json` has sha256
  `3d12ce058c584d862b683bf9e0c79b8c1f7609343c7b62b839c00c4a83c34310`, exactly the pin in
  `r1/c3/d3_analysis.py:216-217` and in the sealed D.3a table.
- `noise_table(D28 path)` returns all eight table nodes; for the seven D.3 nodes its
  `sigma_node` equals `docs/r1/reports/d3a_g7_20261201/r1_d3_outcome_v2.json`
  (`sigma_node`) exactly, max difference **0.0**. `openml_climate = 0.005471612522515804`.
  The D3a file's own sha256 is `85c282728706...`, matching the note.

So the reported root cause and the exact D.3a match are confirmed, not merely asserted.

### 5. Preserved scene on deepthought (read-only)

On `deepthought`, read-only:

- no `hpo_stage` process (`ps -eo pid,args | grep [h]po_stage` empty);
- no tmux server (`tmux ls`: "no server running"); no session `hpo-ref-prod-20261210a`;
- `run/audits/` is empty; there is no `run/outcome_table.json` and no `run/stage.json`;
- `stage-20261210f/prod-20261210a.rc` contains `1` (same sha256 as the capture);
- `sha256sum -c SHA256SUMS` in `run/` is **11,757/11,757 OK, rc 0**; the manifest itself
  has 11,757 lines and sha256 `cf267da1...`, matching the capture;
- `sha256sum -c SHA256SUMS` in the stage root is **2/2 OK, rc 0**;
- `cpus-0-23.lock` inode 1689148 has no entry in `/proc/locks`; `lsof`/`fuser` are not
  installed, so no holder is visible, and the lock file's recorded pid 122485 is gone.
  The lock is free;
- `cotenancy.log` has 504 records: 252 `campaign_start` + 252 `campaign_end`, host
  `deepthought`, block `0-23`, `our_workers` 8; foreign processes 923–970 and foreign RSS
  20,278.3–20,793.1 MiB, matching `cotenancy-summary.json`; no `audit_start`/`audit_end`;
- host `run/STOP.json`, `run/campaigns.json`, `run/cotenancy.log`, and the stage-root
  `prod-20261210a.log` / `prod-20261210a.rc` hashes all equal the capture/manifest hashes.

### 6. Signed note, launcher pin and disposition

`docs/r1/authorizations/hpo_ref_20261210.md` sha256 is
`b2c4fa1fa5116ff498c2dbcc48f66ff1aa5767ab8f3ac6ea04b1a62ecc9de96e`, matching the
RECORD and `STOP.json`. Its key block has `approved: true`, `signed_by: author`,
`launcher_sha256: efb2a96641b8f376203325300db894f4588aab56bbdfbf3cd79596378c27c27d`;
`r1/c3/d3/hpo_stage.py` has exactly that hash locally and on the launch checkout.
The quoted STOP sentence is present at note lines 229–230:

> "The stage is reported as stopped with the completed campaigns, no table and no
> contrast. The scene is preserved; any remedy needs an author row."

The author-row requirement follows: the failing launcher bytes are signed, so any code
fix changes `launcher_sha256` and needs a re-issued signed note. A fix would indeed change
the pin (the proposed edit changes the file bytes; any byte change changes sha256).

### 7. "No table, no contrast" and "no GPU" / "no label"

- No table/contrast: confirmed by empty `run/audits`, absent `outcome_table.json` and
  `stage.json`, `STOP.json`, and the traceback before audit.
- No GPU: supported by the CPU-only worker path (`r1/c3/d3/hpo_runner.py`,
  scikit-learn harness), the plan's CPU block, and all 252 campaign summaries carrying
  `gpu_model: null` and `proposer_gpu_seconds: 0.0`. I found no contrary evidence.
- "No label ... was read" is **not** supported as written; see M1.

### 8. Identity/base details

- Paper commit `e97890db73c...`; launch checkout `f09d73f19` is its descendant and
  `git diff --name-only` over that span is exactly 13 paths, all `docs/`.
- Deliverable parent is `f09d73f19`; branch base is as RECORD states.
- `origin/coord/coordinator` is `f492bb76d`, `origin/coord/compute` is `cbc7f424e`
  ("compute 178"), matching the report-time queue/parent. `origin/main` is `f09d73f19`.
- Note pins pre-declaration `25960536...`, analysis `e10118d3...`, preflight
  `83a3628a...`; all three files match locally. `preflight.json` has `verdict: PASS`,
  `inert: true`, `worker_runs: 0`, `manager_calls: 0`, and its plan hash matches.

## Findings

### Blocking

**B1. Two capture files are missing, so `captures/SHA256SUMS` does not verify.**
`captures/SHA256SUMS` has 13 entries and RECORD lines 105/108/116/122 treat
`cotenancy.log` and `prod-20261210a.log` as captures and claim the manifest "verifies the
13 captures above". Neither file is in commit `e3d516c6a`; both are ignored by
`.gitignore:3:*.log`. `sha256sum -c SHA256SUMS` therefore exits **1** with two "No such
file or directory" errors (11 OK). The RECORD's advertised self-check is false and a
reviewer without host access cannot check the cotenancy/prod-log evidence.
**Fix:** force-add the two files to `captures/` (`git add -f`) in a follow-up commit on
the deliverable branch (or amend before sign-off), and confirm `sha256sum -c SHA256SUMS`
gives 13/13 OK. Their content is already
preserved on deepthought and matches the recorded hashes. If publishing the logs is not
allowed, remove both entries from `SHA256SUMS` and from the Required-hashes table, change
"13 captures" to the actual count, and state that the cotenancy/prod-log evidence is
host-only.

### Minor

**M1. "No label, test or evaluation value was read" is an overclaim.** RECORD line 52
says this, but the campaign path necessarily reads training/validation labels and
validation metrics: `r1/c3/d3/hpo_runner.py:141` calls
`worker.run_trial_at_seed(...)` and lines 150–152 read `result.parsed_metrics` as the
optimisation objective. The pinned harness's `benchmark.py` (read-only code inspection at
`/work/dwong/d3-audit-harness-20261128/nodes/openml_climate/benchmark.py`) loads `x, y`,
splits train/val/test, and computes `val_auc` / `val_accuracy` for model selection. What
the evidence supports is the note's narrower claim: **no test/T1 label or sealed
evaluation value was used**; the record should use that wording (and should not imply
that the test labels, materialised as `_y_test` but unused, were never present in memory).

**M2. The inert preflight did not exercise the campaign or audit paths.** RECORD lines
78–80 say "The inert preflight and the 6301–6302 engineering smoke exercised the campaign
and audit paths". The preflight receipt itself is `inert: true`, `worker_runs: 0`,
`manager_calls: 0`; only the smoke ran campaigns/audits. The intended point is that
neither exercised `_sigma_table()`, which is true, but the sentence should be split.

**M3. The note's prose header contradicts its machine-readable approval.** Note lines 1–4
still say "draft authorization", `approved: false`, "This file authorizes nothing", while
the key block at lines 11–15 says `approved: true`, `signed_by: author`. The record's
"signed note" is correct only for the key block that the launcher parses. This should be
cleaned when the note is re-issued; it is a note-hygiene defect, not a defect in the STOP
evidence.

### Nits

**N1. The proposed "one-line" fix is cwd-dependent and omits the noise-source hash
check.** `noise_table()` resolves an explicit relative path with
`Path(summary_path).read_text()`, i.e. against the current working directory, not
`r1.harness.REPO`. The production wrapper `run_prod_20261210a.sh` happens to
`cd "$ROOT/code"`, so `noise_table(NOISE_SOURCE_PATH)` would work in this exact launch,
but it is not robust. `d3_analysis.verify_sigma_against_noise_source()` does it properly:
`REPO / NOISE_SOURCE_PATH` plus a sha256 check against `NOISE_SOURCE_SHA256`
(`r1/c3/d3_analysis.py:491-500`). The re-issued fix should anchor the path to `REPO` and
verify `3d12ce05...` before use.

**N2. The note's STOP trigger list does not enumerate a launcher `KeyError`.** The quoted
sentence at note lines 229–230 is a consequence clause; the enumerated triggers at lines
225–228 are preflight/pin/worker/audit/cap/sealed-read/lease/failure-rate conditions.
The record's conclusion is still operationally correct (the stage cannot produce a table,
the scene is preserved, and the author-row requirement follows from the signed launcher
pin), but saying "the STOP paragraph applies" as if triggered is imprecise.

**N3. "consistent with the 2.52 h smoke projection" is loose.** The measured campaign
total is 3.218482943 h versus the note's 2.5224 h smoke projection, **+27.6%**. It is
still far below the 37.5 h bound, but the record should state the delta rather than imply
close agreement.

**N4. The job envelope and stage times are different clocks.** RECORD's 09:15:30Z /
09:41:26Z are the wrapper's `HPO_REF_PROD_START` / `HPO_REF_PROD_END`; `STOP.json`'s
stage times are 09:15:39Z / 09:41:11Z. Both are internally consistent, but the table
should say which clock it is reporting (the prod log that carries the envelope is one of
the missing captures, B1).

## What would make this acceptable

1. Commit `captures/cotenancy.log` and `captures/prod-20261210a.log` (force-add; they are
   ignored by `*.log`) and make `sha256sum -c captures/SHA256SUMS` return 0 with 13/13
   OK, or correct the manifest/Required-hashes table and the "13 captures" claim and
   disclose the evidence as host-only.
2. Narrow the label/evaluation wording to match the note ("no test/T1 label or sealed
   evaluation value"; training/validation labels and val metrics are used).
3. Split the preflight/smoke sentence.
4. When the fix is re-issued, anchor the noise path to `REPO` and verify
   `NOISE_SOURCE_SHA256`; clean the note's draft header.

The substantive STOP itself is supported: 252/252 campaigns, 5,040/5,040 worker
successes, 0 failures, 3.218482943 worker-hours, no audit/table/contrast, and the exact
`_sigma_table()` `KeyError: 'openml_climate'` root cause. The blocking issue is the
incomplete capture bundle, not the reported STOP result.

FINAL VERDICT (ROUND 1): NOT ACCEPTED

## Round 2 recheck

**Rechecked tip:** `ec52519f59742aae7eece61a7bdd9525006a565a`, the current
`compute-20261210-hpo-stop`. Its parent is `f6adf35539ed1f71ccc5a3054a1f18d1dc3eac38`
and that parent's parent is my Round 1 review commit
`c8d222da171c5643f6419ad22ddc43398db84f5d`. I used a fresh detached worktree
`.wt-review-hpo-stop-20261210-r2`; no host write, no job, no sealed/test data.

`ec52519f5` changes only `RECORD.md`, `captures/SHA256SUMS`,
`captures/cotenancy.log`, `captures/prod-20261210a.log` and
`captures/root-cause.txt` relative to Round 1 (2,384 insertions, 20 deletions). The
one-line follow-up from `f6adf3553` to `ec52519f5` changes only Option A to the
`REPO / NOISE_SOURCE_PATH` + hash-check wording.

### B1 — closed

`git ls-tree` now shows both logs in the commit. From a clean checkout of `ec52519f5`:

```text
STOP.json: OK
campaigns.json: OK
cotenancy.log: OK
plan.json: OK
preflight.json: OK
prod-20261210a.log: OK
prod-20261210a.rc: OK
run-SHA256SUMS.txt: OK
stage-SHA256SUMS.txt: OK
traceback.txt: OK
campaign-summary.json: OK
cotenancy-summary.json: OK
root-cause.txt: OK
```

`sha256sum -c SHA256SUMS` returns **rc 0**, **13/13 OK**. The two log hashes are the
Round 1 values (`a054158b…` and `0452833c…`); the changed `root-cause.txt` hash
`27ded412…` is updated in both `captures/SHA256SUMS` and the RECORD Required-hashes
table. Both logs are still matched by `.gitignore:*.log` but are now tracked
(force-added); `git ls-files` and `git ls-tree` confirm them. B1 is fixed.

### M1–M3 and N1–N4 — closure check

| Finding | Recheck against `ec52519f5` | Status |
|---|---|---|
| **M1** label/eval overclaim | RECORD lines 52–55 now say the campaign worker read the authorized T0 training/validation labels and validation metrics, computed no test or evaluation value, read no T1 label, and used no GPU. This matches the code path (`hpo_runner.py:141,150-152`; harness `benchmark.py` computes `val_auc`/`val_accuracy`) and the host summaries (`gpu_model: null`, `proposer_gpu_seconds: 0.0` for all 252). | Resolved; one wording nit remains (M1r). |
| **M2** preflight credited with campaign/audit paths | RECORD lines 79–81 now state the preflight started nothing (`worker_runs: 0`, `manager_calls: 0`), and that the 6301–6302 smoke exercised the campaign/audit paths; neither called `_sigma_table()`. This matches `preflight.json` and the smoke description. | Resolved. |
| **M3** note prose vs key block | RECORD lines 86–90 + Review response now disclose that the note's prose is a stale-prose inconsistency, that the launch used the signed key block, and that the PLAN row binds it. PLAN §10 10 Dec (a) line 1989 records the author's approval and line 1993 `R1-HPO-REF-STAGE` binds the signed note sha `b2c4fa1f…`. The note itself still says “draft authorization / approved: false / authorizes nothing” at lines 1–4 while its key block says `approved: true`, `signed_by: author`. The record now discloses this honestly; the note prose should be cleaned when it is re-issued (M3r). | Resolved by disclosure; note cleanup remains for the reissue. |
| **N1** cwd-dependent fix | Option A now says the fix reads `REPO / NOISE_SOURCE_PATH` after the pinned `NOISE_SOURCE_SHA256` check; `captures/root-cause.txt` contains the matching diff (`from r1.harness import REPO`, hash check, `noise_table(path)`). `hashlib` and `StageStop` are already imported in `hpo_stage.py`; `REPO` is the repo root. This matches `d3_analysis.verify_sigma_against_noise_source()` and is cwd-independent. | Resolved. |
| **N2** STOP paragraph claim | RECORD lines 86–90 now explicitly say the `KeyError` is not an enumerated STOP trigger, but that no table/contrast can be produced and the signed-launcher pin still requires an author row. This matches the note's lines 225–230. | Resolved. |
| **N3** projection comparison | RECORD lines 47–48 now state 3.2185 h is **27.6 % above** the 2.5224 h smoke projection and far below the 37.5 h bound. Arithmetic: 3.218482943 / 2.5224 − 1 = 27.60 %. | Resolved. |
| **N4** clock conventions | RECORD line 36 now labels the wrapper times (`09:15:30Z` / `09:41:26Z`) and the `STOP.json` stage times (`09:15:39Z` / `09:41:11Z`) separately. Both match the Round 1 host/read-back evidence. | Resolved. |

### Residual observations

- **M1r (minor wording):** “computed no test or evaluation value” is still broader than
  the evidence: the campaign computes and reads validation metrics (`val_auc`,
  `val_accuracy`), as the new sentence itself says. The precise wording is “no
  test-split or sealed evaluation value”; the current sentence is understandable in
  context but should be tightened.
- **M3r (nit):** the signed note on disk still contains the contradictory draft header.
  The record now discloses this and the key block/PLAN row are authoritative, but the
  reissued note should remove the stale “draft / approved: false / authorizes nothing”
  prose.
- **Process note:** `ec52519f5` still carries the Round 1 `REVIEW.md` (whose final line
  is `NOT ACCEPTED`), because the Round 2 update is on the review branch. The updated
  `REVIEW.md` must be merged or cherry-picked into the report branch before publication;
  otherwise the record's “final verdict ... in `REVIEW.md`” would point at the Round 1
  text.

No blocking issue remains: B1 is fixed 13/13, and M1–M3/N1–N4 are addressed in the text
against the evidence. The Round 1 substantive verification (252/5,040/0, 3.218482943
worker-hours, no audit/table/contrast, exact `_sigma_table()` `KeyError` root cause,
11,757/11,757 run checksum and 2/2 stage checksum) is unchanged.

FINAL VERDICT: ACCEPTED WITH MINORS
