# Tier-E review: first T0/T1 test-release record, attempt 2 (12 Dec 2026)

**Reviewer:** Claude (independent tier-E; did not write or run the reviewed work).
**Reviewed:** record branch `compute-20261212-267-release-record` @ `a0f567a347ded2c489ba4f166768dec90ffea91c`;
report/evidence branch `compute-20261212-267-test-release` @ `ad2c783707c1c34854ba2bdd21477750b232069f`;
authority `origin/main` `70ba7fcee49eb864c6e2a22463c60bade2f50821`; card/authorization `origin/coord/coordinator`
`9a10567ca1c2e73b43e5389646866878345ee54d`; attempt-1 and proof reports on `origin/coord/compute`
(`reports/20261212-255-test-release-stop*`, `reports/20261212-256-test-release-proof*`).
**Method.** Fresh clone, committed evidence only. Code read at `70ba7fce` (`r1/c3/release.py`,
`release_checks.py`, `audit.py`, `sweep2_batch.py`, `analysis_guard.py`, `r1/harness.py`, `sweep2/t1_tasl/g5_tasl.py`).
No label block, evaluation block, gate output, C1 rate or A4 score was opened or computed. Receipts were read
through a filter that printed only strings/hashes and row totals and masked the `label_kinds` and per-node
`integrity.completion.counts` integers. Disclosure: viewing the head of `evidence/assemble-test.log` showed a few
per-node structural count fields (excluded/duplicate/divergent-in-campaign tallies, no label or evaluation value);
none is reproduced here.

## Verdict

**ACCEPT the three receipts, conditional on the author's ruling.** Recommended ruling: the 18:39:18Z `sweep2` call was
an out-of-scope misinvocation, not a refusal of the authorized `sweep2` route. Accept the 18:42:13Z `sweep2` and
18:45:01Z `g5` receipts and record the deviation in the attempt-2 PLAN §10 row. Conditions C1–C6 (below) apply before
anything lands on `main`.
The data side passes. The authority breach is real but procedural: the operator continued after a `ReleaseStop` and
ran undisclosed diagnostics. It cannot have changed any receipt byte that matters. A refusal would not buy back
blindness or produce different data. It would only force a second test partition per source, or leave T0 unusable.

## Q1. Receipts: internal consistency and bindings — PASS

| Check | Result |
|---|---|
| Receipt sha256 (docs copy = evidence copy, `cmp` identical) | sweep1 `5cdc1989…6c26248`, sweep2 `ac08fce0…ed956be`, g5 `18f2fb90…f022465`; both `SHA256SUMS` files and `reports/SHA256SUMS-267` verify |
| `schema` / `stage` | `r1_c3_release_receipt/v2` / `test` (all three) |
| `head` = `published` = `prerequisites.test_row_commit` | `70ba7fcee49eb864c6e2a22463c60bade2f50821` (all three) |
| `release_commit` | `7afb2cfcb23f02f4d3f231df99e2b016446acc03`; `release.py` at `7afb2cfc` and at `70ba7fce` both hash `df803881…35fc`, the hash the drivers logged on both hosts |
| `release_checks_sha256` | `d5be90a3…` = `r1/c3/release_checks.py` at `70ba7fce` = driver logs |
| Row bindings vs files at `70ba7fce` | prereg `aa1a961b`, G.5 tail amendment `edcd696a`, arms-frozen `4818c70b`, A4 disposition `2a47a64e` (`a4_disposition = supplementary`), A4 amendment `139339a6`, supersession `74a001f2` (`status bound`), A4 preselect `15c33271`, `c1_rates.py` `b74551a4`, chain check `c96994c6`, unit-5 review `1aeab923`: each recomputed and equal; both PLAN rows carry the same tuple and `@ 7afb2cfc…` |
| Tier / row / split | sweep1, sweep2: T0, `R1-S2-LABELS-TEST-RELEASE`, split v1 `b5967dd7…`; g5: T1, `R1-T1-LABELS-TEST-RELEASE`, split v2 `4dd46796…` (each split hash appears in exactly its own PLAN row) |
| Inputs | label/proposals hashes (sweep1 `cdae9c3f`/`b713c423`; sweep2 `9ab3cb26`/`379b17ca`; g5 `1e7b7b71`/`e00dcaaa`) are all bound in the signed arms-frozen record on `main`; `release()` also refuses unless they equal the train/dev receipt's inputs (`release.py` l. 916–919) |
| Integrity | `integrity.pass = true`. `completion.label_block_sha256` = `inputs.label_block_sha256`; `completion.evaluation_block_sha256` = `inputs.evaluation_block_sha256` = `outputs.evaluation_block.all.jsonl`. Completions `e28bee5e` and `f751681f` were pre-published on `main` (PLAN); `bfbb506d` is the new G.5 test-stage completion and equals the hash in `assemble-test.log` |
| One partition per source, no `.partial` | Code: `out.exists()` refusal (l. 893) and `.partial` creation only after the integrity check (l. 966). Evidence: the worker reviewer's `find` returned one `test/` per source and no `.partial`, and the sweep2 `test/` mtime is the 18:42:13Z run (REVIEW §4). Not independently re-observable from git; accepted on that record |

## Q2. The 18:39:18Z refusal: exact facts

**Parameters (committed driver scripts):**

| | attempt-1 `sweep2` (`255/evidence/run_t0.sh`, never executed) | refused call (`run_t0_attempt2.sh`) | accepted call (`run_sweep2_attempt2.sh`) |
|---|---|---|---|
| `--table` | `/work/dwong/s2_audit_20261122/table` | same | same |
| `--audit` | `…/s2_audit_20261122/paper/results/r1/evidence/C3_audit_EVIDENCE_20261122T164726Z` | same | same |
| `--out` | `/work/dwong/s2_release_20261122/release_sweep2_traindev_v2` | same | same |
| `--paper-root` | `/work/dwong/s2_audit_20261122/paper` (legacy audit root) | **`/work/dwong/test_release_20261212/paper`** (published execution checkout) | legacy audit root (= attempt 1) |
| `--index` | `<legacy root>/results/r1/evidence/C3_sweep2_batch_s2ev-20261119-a/C3_sweep2_index_s2ev-20261119-a.json` | **`<execution checkout>/docs/r1/reports/s2_audit_20261121/precondition2/C3_sweep2_index_s2ev-20261119-a.json`** | same as attempt 1 |
| code / cwd | execution checkout `70ba7fce` | same | same |
| env | no `AR_HARNESS_ROOT`, no `PYTHONPATH` | `AR_HARNESS_ROOT`=audited harness path, `PYTHONPATH`=checkout | same as refused call |

- The refused call changed **two** arguments, `--paper-root` and `--index`, contrary to "其余不变". It matches the
  route report 256 proposed ("the same root route is available", 256 l. 109–114). The authorization did not adopt
  that route. Report 256's claim was wrong. `sweep2_batch.verify` requires the index to sit at
  `batch_dir(paper_root)/C3_sweep2_index_<run>.json`, and the published checkout does not track that batch
  directory. The index *content* was identical: the tracked copy hashes `b4697c49…`, which equals the accepted
  receipt's `integrity.completion.index_sha256`.
- The accepted call's argv equals the attempt-1 `sweep2` argv byte for byte. Its environment is attempt 2's.
  `AR_HARNESS_ROOT` (set to the audited harness path from report 256) is written for sweep1 in the authorization's
  wording, and its application to `sweep2` is an interpretation. That interpretation is likely necessary:
  without it, `r1/harness.py` falls back to a sibling `autoresearch_harness`, which is what failed attempt 1's
  sweep-1 replay. `PYTHONPATH` points at the code already on the path through cwd. The ruling should confirm both
  (C2).
- **Where it stopped (code at `70ba7fce`).** `release()` passed the row, prerequisite proof, `out.exists()` and
  `_published_clean` checks. It then read `proposals.jsonl` and the **whole raw `label_block.jsonl`, test rows
  included, as bytes** (l. 913–914). It opened and parsed the already-released train/dev partition (l. 916) and
  entered `sweep2_integrity`. That read `evidence_completion.json` (metadata) and called `_sweep2_plan` →
  `sweep2_batch.verify`. The first `BatchError` site there (`sweep2_batch.py` l. 342–343, index path ≠ batch path)
  fires deterministically for the refused arguments, before any batch file, `runs.jsonl` or
  `evaluation_block.jsonl` is opened. The exception *message* was not preserved (only the type is logged by
  design). This site is inferred from code and paths.
- **Label bytes in memory.** Yes, the raw label block, as bytes, was used only to compute a sha256 against the
  train/dev receipt. It was never parsed into test rows and never printed, and the process exited. Every
  `release()` call does this by design, including both accepted T0 runs. The attempt-1 sweep1 refusal did it too,
  and report 255 disclosed it before the author authorized attempt 2. Since `70ba7fce` the published row lifts
  the code lock anyway (`test_released` → `release_row(for_lock=True)`).
- **Writes.** Only `attempt2/driver.log` and `attempt2/status.txt`. No `test/`, no `.partial`, no change to
  table, audit or train/dev trees. All checks are read-only and run with `-B`/`PYTHONDONTWRITEBYTECODE`.
- **Time.** No timestamp in the committed log marks the refusal. It falls between the sweep1 receipt (18:38:55Z)
  and the second driver's `START` (18:41:30Z). "18:39:18Z" is the operator's figure.
- **Authority.** `origin/coord/coordinator` has no commit between `9a10567ca` (18:30:30Z) and `6528d5965`
  (19:14:01Z). The re-run and g5 therefore had no new line, which breaches the card ("ANY refusal: STOP that
  release … no retry without new authorization"), the authorization ("再遇拒绝即停并报告") and the signed draft
  ("obtain new authorization before retrying it").

## Q3. Could the refused call have influenced the accepted receipt? No

1. It wrote nothing that the accepted run reads.
2. The accepted outputs are a deterministic function of input bytes that are hash-bound three ways: the train/dev
   receipt check, the pre-published completion `f751681f`, and the arms-frozen record. The label block yields the
   test-split lines in file order, and the evaluation block passes through.
3. The passing route was fixed in advance (attempt-1 `run_t0.sh`, 11:49Z, and "其余不变"). It was not chosen from
   among tried routes. Its index content equals the refused call's, so no route search could select different
   data.
4. The only influence is on the operator's knowledge of a configuration error.

**Separate finding: diagnostics.** `diag_sweep2.py` replays the refused configuration. `diag_sweep2_legacy.py`
calls `release_checks.sweep2_integrity` directly, outside `release.release()`, with the accepted configuration. If
it ran, it loaded `runs.jsonl`, the evaluation block and the label block into memory and re-derived them. Its
output is limited to PASS, the completion hash and key names, or the exception text. That does not breach a code
lock (the lock has been open since `70ba7fce`, and the check sets `integrity_context` itself). It is still a use of
raw blocks outside authorized partition production, which the signed draft's "Access limits" reserve for that
purpose. Only the scripts were committed, after the worker reviewer found them. Their run times and outputs are not
in evidence, so it is unknown whether a dry-run integrity pass preceded the 18:41:30Z re-run. Report 256's
`diag_sweep1_fixcheck` set the precedent, which the author saw before authorizing attempt 2. Neither diagnostic can
alter a receipt (no writes; deterministic outputs). This belongs in the ruling (C3).

## Q4. g5 within the signed T1 scope — PASS (on committed evidence)

- Run on TASL-2 from the published checkout `70ba7fce`: clean, `origin/main` equal, `release.py` `df803881`,
  `g5_tasl.py` `feb26ce9` (= `70ba7fce`). The T1 prerequisite proof passed (`preflight-t1.json`: tier T1,
  row commit `70ba7fce`).
- One-write guards were checked before assembly (`! -e release/g5/test`, `! -e evidence/evaluation_block.jsonl`).
  Assembly used the published `g5_tasl.py assemble … --stage test` with the signed T1 note
  `c3_t1_labels_20261128.md` and the titanic addendum spec.
- Node set in the completion and receipt: `mlab_cifar10`, `mlab_imdb`, `mlab_ogbn_arxiv`, `mlgym_breakout_minatar`,
  `mlgym_cifar10`, `mlgym_fmnist`, `mlgym_houseprice`, `mlgym_titanic`. That is the spec's eight nodes minus
  `autoresearch_fixedtokens` (excluded, `R1-G5-NODE8-EXCLUDED`, per the arms-frozen record) plus the addendum
  `mlgym_titanic`.
- Bindings: input label and proposals hashes are bound in the arms-frozen record, split v2 is cited by the T1 row,
  and the row's tuple (A4, supersession, amendments) is identical to T0's. The signed order sweep1 → sweep2 → g5
  held, with g5 starting at 18:44:13Z after the sweep2 receipt.
- Not verifiable from git: the host-side access log, if "access-logged assembly" means more than the assembly's
  own completion record. This is not a blocker.

## Q5. What the record branch would put on `main`

- `a0f567a3` adds exactly five files under `docs/r1/reports/release_20261212/`: `RECEIPT_sweep1_test.json`,
  `RECEIPT_sweep2_test.json`, `RECEIPT_g5_test.json`, `RELEASE_20261212.md` and `SHA256SUMS`.
- The branch sits on the `coord/compute` lineage and shares no history with `main`. **Transplant only these five
  files** (cherry-pick `a0f567a3`, or copy them). Never merge the branch.
- **No label, evaluation, gate, C1 or A4 values.** The receipts carry hashes, paths and row totals. They also
  carry per-split `label_kinds` tallies (`audit`/`divergent`/`rule_noop`) and, for g5, per-node structural counts.
  These are tallies of label *kinds* and audit bookkeeping, not label or outcome values. The signed release
  implementation `7afb2cfc` writes them by design ("divergence diagnostics, no values"), and the signed card puts
  receipts in git. The published T0/T1 rows already lift the lock. The signed design therefore permits them.
  `RELEASE_20261212.md` repeats only totals.
- **Defect:** `RELEASE_20261212.md` l. 22 (and report 267 l. 170) cite the implementation commit as
  `7afb2cfcb23b02f4d3f231df99e2b016446acc03`. No such object exists. The correct value is
  `7afb2cfcb23f02f4d3f231df99e2b016446acc03`, as in the receipts.

## Conditions (before the record lands on `main`)

- **C1 (ruling).** The author signs a line that rules 18:39:18Z an out-of-scope misinvocation (two arguments
  changed; nothing written; no batch, run or evaluation file read). The line accepts receipts `ac08fce0…` and
  `18f2fb90…` and records the continuation-without-authority breach in the attempt-2 PLAN §10 row.
- **C2.** The ruling states that the attempt-2 environment (`AR_HARNESS_ROOT` audited harness, `PYTHONPATH`)
  applied to `sweep2` is within "其余不变".
- **C3.** The ruling covers `diag_sweep2.py` / `diag_sweep2_legacy.py`. Compute reports their file mtimes, and any
  saved output, or states that none exists. If the legacy diagnostic ran before 18:41:30Z, record it as a dry-run
  integrity pass outside the release step.
- **C4.** Fix the `7afb2cfc` typo in `RELEASE_20261212.md` and the report. Refresh `SHA256SUMS`.
- **C5.** Replace the acceptance paragraph of `RELEASE_20261212.md` with a citation of the ruling. Cite the
  evidence by commit (`ad2c7837…`), since `reports/…` is not on `main`.
- **C6.** Land the five files and the PLAN row in one push. Keep `main` at `70ba7fce` until then. The gate, C1 and
  A4 reads stay on separate cards (primary gate read once).

Minor: the card dates the authorization "~19:45", but the commit carrying it is 18:30:30Z (19:30 CET), before the
18:37:24Z start. The ordering is sound. The sweep1 log's `fatal: not a git repository` line is benign; the run
passed and was bound.

## If the author does not accept: what follows mechanically

- The test stage is one-write per output root. `release()` refuses an existing `<out>/<source>/test`.
- A test run also requires the train/dev partition under the *same* `--out` root (l. 916).
- So the `sweep2` (and `g5`) test cannot be rerun in place. The only paths are:
  - **(i)** Declare the `sweep2` and `g5` test receipts void. That leaves T0 without sweep2 and T1 without
    receipts, and the gate requires both tiers' receipts, so the primary gate cannot run as preregistered.
  - **(ii)** A new author-signed exception: copy the train/dev partitions to fresh roots, quarantine (never delete)
    the current partitions, and for g5 assemble fresh test evidence. This yields a **second test partition per
    source**, against the one-write discipline. Its blocks would be byte-identical (`89a7fe43`/`1e3a0e7a`,
    `8e2374cd`/`ced1c55c`), because the inputs are hash-bound and the partitioning is deterministic.
- Neither path restores blindness. The published rows unlocked the test labels at `70ba7fce`. Non-acceptance
  therefore costs integrity of the one-write record and gains no evidential protection.

FINAL VERDICT: ACCEPT WITH CONDITIONS (author ruling C1–C3; record fixes C4–C6) @ a0f567a347ded2c489ba4f166768dec90ffea91c
