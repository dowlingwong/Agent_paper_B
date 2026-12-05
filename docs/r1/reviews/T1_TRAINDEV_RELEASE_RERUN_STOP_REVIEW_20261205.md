# Tier-E review: T1 train/dev release rerun STOP (`compute/20261205-04`)

**Candidate.** Branch `compute-20261205-04-t1-release`, tip `0ded70a85a007b5f6055f790da8dda305f96fccd`, one commit
over published `main` `ab10e2dc9d0e8866b3835f0b86b265f627d4f23b` (an ancestor). It adds nine files under
`docs/r1/reports/t1_traindev_release_rerun_20261205/`: `STOP_RECORD.md`, `MANIFEST.sha256`, `divergence-counts.tsv`,
and `attempt-a1/` and `attempt-a2/` (`run.sh`, `execution.log`, `status.txt`). No code changed.

**Reviewer scope.** I worked in a fresh clone and used committed bytes only. I read the frozen code at the base:
`sweep2/t1_tasl/g5_assemble.py`, `g5_tasl.py`, `g5_seal.py`, `g5_addendum.py`, `g5_job.py`,
`r1/c3/train/serialize_t1.py`, `r1/c3/offline_eval.py`, `r1/c3/rules.py` and `r1/c3/labels.py`. I also read PLAN §10,
the release package, the task card on `coord/coordinator` `6938c5ac5` and earlier reviews. I had no access to TASL-2
and I opened no sealed payload. This review contains no label, audit or evaluation value. The only counts in it are
the campaign-divergence counts that the candidate itself publishes.

## Verdict summary

The STOP itself is correct. The frozen assembly refuses at its signed `refuse` reading, nothing was written and
nothing was released. The preflight claims and hashes agree with the committed captures, and attempt a1 is correctly
described as a driver failure that produced no evidence.

However, the record's sealed-access account is wrong. It says the assembly stopped "before any access-logged outcome
read" and that no outcome was decoded. In the frozen code the `refuse` STOP is raised in `node_rows`, which runs only
after `read_node` has opened the first node's sealed ledgers, plans and audit chunks through the access-logged
`SealedTree`. As evidence of "unchanged" sealed access, the record cites the job code's runs-tree log. That is the
wrong log: `SealedTree` writes to the sealed tree's own `ACCESS_LOG.jsonl`. The record also implies that a note-only
amendment would unblock the rerun. That route is closed by the frozen code's bindings.

## Findings

### BLOCKING

**B1. The sealed-access claims contradict the frozen code, and the cited access log is the wrong one.**
`STOP_RECORD.md` §"The refusal" says: "stopped at its signed-reading gate before any access-logged outcome read". It
also says: "**Sealed access:** `runs/c3_t1_labels_20261128/_access_log.jsonl` is unchanged … No campaign, audit,
label or evaluation outcome was decoded."

The code shows otherwise. The trace runs `assemble` → `_derive_runs` → `derive` (`g5_assemble.py:655–720`):
1. The readings check passes at line 665. `refuse` is valid with a signed note.
2. `noise_by_node`, `tail_law` and `sealed_run_checks` run.
3. For each node in `sorted(noise)`, the code calls `sealed_node`, then `read_node`, then `node_rows`. The first node
   is `mlab_cifar10`.

`read_node` (lines 424–450) calls `tree.ledgers(...)`, `tree.plan(...)` and `tree.chunk_rows(...)` for both waves.
Each call is `SealedTree._open` (`g5_seal.py:588–615`). That method checks the purpose lock, verifies the receipt and
appends one line to `SealedTree.root / ACCESS_LOG` *before* reading. Here `root = worker.sealed_root/run_id`, which is
`/home/dowling/r1_tracks/t1_tasl/sealed_g5/c3_t1_labels_20261128/ACCESS_LOG.jsonl`. It then extracts the campaign
ledgers, which hold the per-step campaign values, and the chunk rows. `reduce_rows` cuts the chunk rows to the
label-seed rows after validating the mixed chunk.

Only after that does `node_rows` (lines 576–585) iterate the ledger entries. It raises the `refuse` STOP at the first
`discarded_divergent` entry. Before that entry, `group_label` may already have computed the labels of earlier audited
groups in memory.

The refuse STOP exists only at that point. No `refuse` check runs before `read_node`. The private `work/assembly.log`
is 217 bytes, which is exactly the length of the fixed message at lines 583–585 plus a newline. The 85-byte
readings-check message at line 667 is the only other readings STOP. So the size corroborates that the run reached
`node_rows` for `mlab_cifar10` with `read_node` already complete.

`runs/<run_id>/_access_log.jsonl` is the job code's own log (`g5_job`). The assembly never writes it. It only reads it
and requires it to equal the sealed copy (`sealed_run_checks`, lines 645–649). That log is unchanged by construction,
so it shows nothing about sealed reads.

**Authority.** I find no breach. R1-G5-T1-TRAINDEV-SEALED-READER (cell `bf62e64d…`) authorises this pinned assembly
path. It permits the access-logged reader to validate the mixed chunk and to hold the protected label-seed
intermediate. No value left the process.

**Required correction.** Replace the sentences quoted above with an accurate account:
- The assembly opened `mlab_cifar10`'s sealed campaign ledgers, plans and audit chunks for both waves under purpose
  `assembly traindev:`, and decoded them in-process.
- Evaluation-seed values stayed inside `reduce_rows`.
- The STOP followed in `node_rows`. Nothing was written, returned or published.

Report the sealed `ACCESS_LOG.jsonl` as metadata: size and sha256 before and after, the number of lines appended
(I expect two ledger lines, two plan lines and one per chunk), and their purposes and UTC window. Then confirm that
`g5_seal.check_access_log` still passes on it. I could not check the host side. Compute or Local must read that log's
metadata on TASL-2.

### MAJOR

**M1. "What happens next" scopes the remedy wrongly: a signed note amendment alone cannot change the reading.**
The record says the author must "publish it in the signed G.5 reading", after which Compute reruns. In the frozen code
the choice comes from the spec. `table_readings_line(spec)` (`g5_tasl.py:1471–1475`) renders the line from
`key_values.t1_table_readings.campaign_divergent_delta_hat` in `g5_tasl_spec.json`. That field reads `refuse` at
`7dcc5815…`. `bind_readings` (`g5_assemble.py:231–255`) STOPs unless the note's line equals that rendered line *and*
the note's `spec_sha256` equals the current spec's sha256.

Changing the spec does not help either. `sealed_node` (lines 413–416) STOPs if any sealed job record's `spec_sha256`
differs from the spec in use. Every sealed record of the seven main nodes carries `7dcc5815…`.

The Titanic addendum is locked the same way:
- `g5_addendum.bind` copies the base `key_values` into the addendum.
- `published()` requires the base note and spec on main at the exact sha256 the addendum spec cites (`4000c1db…`,
  `7dcc5815…`).
- The Titanic sealed records bind the addendum spec and note sha256 (`SE.addendum_binding`).

So none of the three edits (note only, note plus spec, or editing in place) gets past the frozen code. A reading other
than `refuse` needs an executable change that is reviewed, covered by C15 and signed. The section "Readings and
amendment scope" below gives the full scope. The record should say this, so that the coordinator does not route a
note-only signature.

### MINOR

**m1. The per-campaign divergence counts were read outside the reviewed reader, and the record does not say where
from or under what authority.**
`diagnostics.json` is one of the sealed attempt files (`g5_seal.ATTEMPT_FILES`). Under the procedural seal it sits in
clear inside the receipted attempt directories under `sealed_g5/…`. `SealedTree` does not cover it: its kinds are
ledgers, plan and chunk. A direct read is therefore not access-logged and not one of "the reviewed pinned … assembly,
release and integrity paths" that the sealed-reader cell authorises.

What was read is limited. `divergent_in_campaign`, `timed_out` and `proposals` are counts the campaign job computed
(`g5_job.py:497–512`), using the same `discarded_divergent` predicate as `node_rows`. They are campaign-level, not
audit or evaluation outcomes. The signed `table_open` reading opens campaign values with R1-T1-LABELS-UNSEAL. So I do
not treat this as a leak, and I count the 16+1 aggregate rows as acceptable to publish.

There is a precedent: the 2 Dec release-inputs record (`collect_seals.py`) read `diagnostics.json`, but only its
`stop`/`stop_class` fields. The record should:
- name the exact files read (sealed or runs-tree paths) and the method;
- drop the word "permitted", or cite the authority for it;
- let the coordinator ratify the read.

**m2. The record does not say that the assembly reached only one node.**
Only `mlab_cifar10` was opened. The other four affected nodes, and the zero-count nodes, are known only from
`diagnostics.json`. The record should say this, so that no reader takes the table as assembly output.

### NIT

**n1.** "Five of the seven supplied main nodes" is correct: `mlab_cifar10`, `mlab_ogbn_arxiv`, `mlgym_cifar10`,
`mlgym_fmnist` and `mlgym_houseprice`. Adding the main-run total, 61 of 1,680 proposals from the TSV, would help the
amendment decision.

**n2.** The a2 `execution.log` ends at `=== BLOCK 2 ===`. That is expected, because the `DRIVER_EXIT` line is printed
by the trap outside `tee` and is captured in `status.txt`. One sentence in the record would save readers the puzzle.

## Checks that pass (item 2)

- `MANIFEST.sha256` verifies all eight committed files in place. Every hash in the "Evidence hashes" table that can be
  checked from committed bytes matches:
  - package `13badbba…`
  - C15 manifest `ba44d787…`, whose seven executables all verify at the base
  - tails amendment `edcd696a…`
  - split v2 `4dd46796…`
  - freeze `d2e70fe4…`
  - spec `7dcc5815…`, note `4000c1db…`, Titanic addendum `2b68a4f4…`
  - PLAN cells `bf62e64d…` (sealed reader) and `554cb59a…` (train/dev), recomputed with `release.author_rows`
- `git diff a481d13c..ab10e2dc` over the four executable trees, with the five spec exclusions, is empty. That matches
  the "corrected executable-diff preflight: clean" claim.
- The a2 log shows HEAD = `origin/main` = base, a clean tree, the release row JSON, and eight `node-spec preflight
  PASS` lines for the closed eight-node roster. The driver follows the package plus the RELEASE_DELTA substitutions
  named in the card.
- **Attempt a1.** `diff a1/run.sh a2/run.sh` shows only the driver path and the added
  `T1_RELEASE_WORK="$WORK"; export T1_RELEASE_WORK`. The a1 log ends with the `set -u` unbound-variable error at line
  105, `mkdir -m 700 "$T1_RELEASE_WORK"`, after Block 1.5 passed, with `DRIVER_EXIT=1`. No assembly command was
  reached, so calling a1 a driver failure with no evidence is correct.
- **Nothing private is published.** There are no raw STOP text, no values, and no per-split label-kind counts. The
  STOP message is in any case fixed code text with no values in it.
- The TSV agrees with the record's table. The AR control row is correctly marked as outside the roster.

## Readings and amendment scope (item 3)

### What the three readings do in the frozen code

These are in `g5_assemble.node_rows`, lines 573–586, which apply only to `dec == "discarded_divergent"`, an executed
proposal whose campaign run diverged. Timed-out proposals are counted separately in diagnostics. All 16 roster
campaign waves record `timed_out = 0`.

- **`refuse`** (signed). The assembly STOPs at the first such entry in sorted node and wave order, after that node's
  sealed reads (B1). Nothing is written. One campaign-divergent proposal anywhere in the eight-node roster blocks the
  whole release.
- **`neg_inf`.**
  - **Table:** the row is tabled with `delta_hat = -inf`. `proposals.jsonl` is written with `json.dumps` default
    `allow_nan`, which emits `-Infinity`. That is not standard JSON, but Python's `json.loads` accepts it.
  - **Labels:** the proposal keeps its audit-group label row (`audit` or `divergent` kind) in the label block, and it
    is counted in `counts.divergent_in_campaign`.
  - **Gate/eval:** `offline_eval.decisions` → `rules.decide`. `keep(-inf)` is always False, while `execute` depends
    only on the prior. So the proposal is an executed-never-kept case: utility −g if executed, and the rho baseline
    executes it and never keeps it. This reproduces the campaign's "never kept".
  - **SFT/A5:** `serialize_t1.history_line_t1` renders it as `(diff); no valid metric` without reading the value.
  - **Caveat:** any consumer that re-serialises rows with `allow_nan=False`, or parses strictly, must be checked
    before choosing this option.
- **`leave_out`** (the T0 precedent).
  - **Table:** no table row is written. The `continue` comes before `labels.append`, so there is no label row for
    that proposal either. The group's label can still serve other members.
  - **Counts:** the proposal is counted in `counts.excluded.discarded_divergent` and in `divergent_in_campaign`. It
    stays in the audit plan and chunks.
  - **SFT/A5:** later history renders that step as `(no tabled proposal); no valid metric`.
  - **Gate/eval:** the gate input never sees the proposal. Execution cost is therefore never charged for proposals
    that diverged, which is a mild selection effect.
  - **Training set:** loses those rows (61 of 1,680 main proposals here).

### How a change would have to be authorised, and every binding it touches

`bind_readings` accepts a non-`refuse` reading only through a note that meets four conditions:
- it is on published main byte-identically;
- it reads `approved: true`;
- its `spec_sha256` binds the current spec;
- its `t1_table_readings` line equals the line rendered *from the spec*.

The spec's sha256 is frozen into every sealed record (M1). So under the frozen code there is no signature-only path.
These are the bindings that a change would touch.

**Bindings that a spec or note edit would break. These cannot be re-signed around:**
- `sweep2/t1_tasl/g5_tasl_spec.json` `7dcc5815…`: the field `key_values.t1_table_readings.campaign_divergent_delta_hat`.
- Its sha256 is in every sealed main job record, checked by `sealed_node`.
- The main note `docs/r1/authorizations/c3_t1_labels_20261128.md` `4000c1db…`: its `t1_table_readings` line (ends
  `refuse`) and `spec_sha256`.
- Addendum specs ×4, which cite `base_g5_note … 4000c1db…` and `base_g5_spec … 7dcc5815…`. Their own sha256 values
  (Titanic `2b68a4f4…`) are bound by addendum notes 1–4 and by the Titanic sealed records.
- Addendum notes 1–4 (`c30dc657…`, `093780b6…`, `903eb07a…`, `08512693…`), which cite the base note and spec sha256.

**Bindings that cite the note or spec sha256 and would need revising under any route that changes those files:**
- The release package `T1_TRAINDEV_RELEASE_BINDINGS_DRAFT_20261130.md` (`13badbba…`), "Published inputs" table.
- PLAN §10 "4 December 2026 (a)", which cites the package sha256.
- C15 metadata `docs/r1/proposals/g5_p11_c15_20261203/METADATA_SHA256SUMS`.
- `docs/r1/reports/g5_p11_c15_rehearsal_20261204/roster.json`.

These records also cite the hashes but are historical and need not change: `g5_launch_base_20261128`,
`g5_s13_locks_20261201`, the 4 Dec STOP record and its review, and the D.3a records.

**Bindings that a code route changes. This is the only feasible route if the author wants `neg_inf` or `leave_out`
for these five nodes:** add a reviewed mechanism by which `bind_readings` takes the choice from a separately signed
readings amendment. That amendment would be a new authorisation file plus a PLAN author row. The spec, note, addenda
and seals all stay untouched, and `build.json` `readings` would cite the amendment. `verify_evidence` repeats
`bind_readings` from `build["readings"]["note"]`, so the release integrity path needs the same change.

That route touches:
- `g5_assemble.py` and/or `g5_tasl.py`, so the C15 candidate manifest `ba44d787…` and FIX_BASE `a481d13c` must be
  replaced.
- R1-G5-P11-C15-RECOVERAGE, which needs new C15 coverage. That coverage must include a positive case with a
  `discarded_divergent` entry under the chosen reading, plus a `refuse` control. The accepted C15 positive cases
  passed under `refuse`, so their fixtures had no such entry.
- A revised release package (new sha256). It replaces `13badbba…`, which the 4 Dec PLAN row and the sealed-reader
  cell's "reviewed pinned … paths" depend on.
- A PLAN author row that amends R1-G5-SIGNATURE (cell `45303d8d…`) S8 (`refuse`), and the matching §11 S8 row of the
  G.5 draft.
- R1-T1-LABELS-UNSEAL (`554cb59a…`), which pins `release.py` @ `8af98215` and the eight summaries. It is unaffected
  unless `release.py` changes.

**Alternative: keep `refuse`.** Only nodes with zero campaign-divergent proposals could be released: `mlab_imdb`,
`mlgym_breakout_minatar` and `mlgym_titanic`. That narrows the roster, which needs a new train/dev row: the cell
names the eight summaries, and the driver requires the closed eight-node roster. That is also a Level 2 decision.

### Could the refusal have been predicted, and did an earlier review miss it?

The `refuse` reading was signed before the campaigns ran. It was recommended in the 3b-2 code review (23 Nov:
"`refuse` is the right default … the author decides"), signed as S8 in R1-G5-SIGNATURE (26 Nov) and in the note
(28 Nov). The exact counts were not published for the main run before 4 Dec. The 2 Dec release-inputs record publishes
only the `diagnostics.json` sha256 values and their `stop` fields.

The risk was foreseeable from published metadata, though:
- `refuse` is all-or-nothing over 1,680 main proposals.
- The published Forest Cover diagnostics (3 Dec) show `divergent_in_campaign` 6 in a single campaign wave.
- The same counts sat in the main run's `diagnostics.json`, and Compute read them in minutes today.

No earlier review checked the signed reading against the release path before the 4 Dec signature:
- the G.5 final-render review (28 Nov);
- the release-package and signing-batch review (4 Dec);
- the C15 coverage reviews (4–5 Dec);
- the 4 Dec STOP review.

C15 passed its positive cases under `refuse`, which implies its fixtures held no campaign-divergent proposal. The 4 Dec
STOP review also verified the same runs-tree `_access_log.jsonl` as evidence that "no sealed-reader open was
appended". That was harmless there, because that STOP preceded `read_node`, but it is the wrong log, and the error
carried into this record (B1).

FINAL VERDICT: NOT ACCEPTED @ 0ded70a85a007b5f6055f790da8dda305f96fccd
