# Independent tier-E review: T1 train/dev release rerun STOP (`compute/20261205-04`)

This file holds the round-1 review of `0ded70a85` exactly as pushed on `review-20261205-04-t1-rerun-stop` @ `3a96cb37`, with its verdict line relabelled, followed by a delta recheck of r2 (`cd51bcb2f`). It has a different filename from Compute's own reviewer's file so the two do not conflict.

## Round 1 (candidate `0ded70a85`)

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

Round-1 verdict: NOT ACCEPTED @ 0ded70a85a007b5f6055f790da8dda305f96fccd

## Delta recheck of r2 (`0ded70a85..cd51bcb2f`)

**Scope.** I reviewed one commit, `cd51bcb2f755d7adba4a5728242e56def405484b`. It changes three files:
`STOP_RECORD.md` (+55/−23), `MANIFEST.sha256`, and a new `attempt-a2/preflight-checks.txt`. No code changed, and the
other captures are byte-identical. The r2 `MANIFEST.sha256` verifies all nine files in place.

`preflight-checks.txt` is a read-only reproduction made after the attempt, on the same checkout, at
`2026-12-05T22:28:31Z`. It shows:
- HEAD = `origin/main` = `ab10e2dc…`, with no tracked changes;
- package `13badbba…` and C15 manifest `ba44d787…`;
- `diff_rc=0` against `a481d13c`;
- a unique sealed-reader row hashing to `bf62e64d…`.

Each of these matches my round-1 recomputation. The file is labelled as a reproduction and not as part of a2, which
is correct.

### Disposition of round-1 findings

| Finding | r2 status | Notes |
|---|---|---|
| **B1** sealed-access claims and wrong log | **Resolved** | Details below |
| **M1** remedy implies a signature-only amendment | **Open** | Details below |
| **m1** diagnostics read: files, method, "permitted" | **Partly resolved** | "permitted" is gone, and r2 says the counts were "read separately from `diagnostics.json` metadata", with the refusal itself coming from the sealed ledgers. It still names no paths (sealed `sealed_g5/…/attempt-N/diagnostics.json` or a runs-tree copy) and no method (a direct JSON read outside `SealedTree`, not access-logged). It still cites no authority for the read and asks for no coordinator ratification. |
| **m2** only `mlab_cifar10` was opened | **Resolved** | r2 says the first sorted roster node was the only node opened, that "the six train/dev reader entries above are the only sealed reads", and that the other counts come from a separate metadata read. |
| **n1** 61 / 1,680 total | **Open** | It is not added. The total is still derivable from the TSV. |
| **n2** `DRIVER_EXIT` line missing from the a2 log | **Open** | Not explained. |

**B1 is resolved.** r2 now states the correct sequence: in `derive()`, `read_node()` runs before `node_rows()`, so the
assembly opened `mlab_cifar10`'s sealed campaign ledgers, plans and audit rows for both waves, and `node_rows()` then
refused at the first `discarded_divergent`. It names the reader's real log,
`sealed_g5/c3_t1_labels_20261128/ACCESS_LOG.jsonl`: six entries, 4,267 bytes, mtime 14:22:09 −0800 (22:22:09Z, inside
a2's 22:22:06–22:22:09Z window), sha256 `fc9427b6…`, purpose `assembly traindev:`, lock row `R1-T1-LABELS-UNSEAL`. It
says the reads were decoded in-process and that nothing was tabled, returned, printed or published. It keeps the
job-code log, labelled correctly as not the reader log. The Result paragraph no longer claims "no sealed outcome
decoded".

Six is the count the frozen code predicts for this node. The 2 Dec release-inputs record `seals.json` shows
`mlab_cifar10` has one audit chunk per wave, so the reads are two ledger opens, two plan opens and two chunk opens.
Purpose and lock row are what `g5_seal.check_access_log` requires for a train/dev purpose. I could not read the host
log myself.

**M1 is open.** "What happens next" is unchanged apart from the review-status paragraph. Item 1 still says "This is a
signed-reading decision, not an engineering fix … publish it in the signed G.5 reading". Item 2 still says "After a
signed amendment is published, Compute reruns". As round 1 showed, a signed note cannot change the reading in the
frozen code:
- `bind_readings` requires the note line to equal the line rendered from the spec field
  `key_values.t1_table_readings.campaign_divergent_delta_hat`;
- every sealed main record binds the spec sha256 `7dcc5815…`;
- the Titanic addendum binds the base note and spec by sha256.

A reading other than `refuse` therefore needs a reviewed, C15-covered and signed executable change. Keeping `refuse`
instead needs a new train/dev row for a narrower roster. The r2 "Revisions" section says "M1 addressed with
`attempt-a2/preflight-checks.txt`", but that refers to a different review's M1 (see n3). This review's M1 is not
addressed.

### Residual and new items

- **M1 (MAJOR, open).** Replace "What happens next" items 1–2. Say that the frozen assembly takes the reading from
  the spec and that the spec sha256 is sealed. Say that `neg_inf` or `leave_out` therefore needs a reviewed executable
  change with new C15 coverage (including a campaign-divergent positive case), a revised release package and PLAN
  author rows (amending R1-G5-SIGNATURE S8), or else a roster-narrowing train/dev row under `refuse`. The section
  "Readings and amendment scope" above lists the bindings. Alternatively, drop the remedy wording and defer the scope
  to the coordinator. Either way, the record must not call it a signature-only decision.
- **m1 (MINOR, partly open).** Name the `diagnostics.json` files read and how they were read, and leave the
  ratification to the coordinator.
- **m3 (MINOR, new).** Make the before/after state of the reader log explicit. r2 gives the log's state after a2
  (six entries) and calls them "the only sealed reads". It does not say that the log was absent or empty before a2,
  or give the six entries' UTC range. Both facts follow from the evidence: six equals this attempt's expected count,
  the mtime falls inside the a2 window, the 4 Dec STOP stopped before `read_node`, and a1 never reached the assembly.
  Still, one sentence such as "absent before a2; all six entries are a2's, UTC 22:22:0x" would close it.
- **n1, n2 (NIT, open)** as in round 1.
- **n3 (NIT, new).** The "Revisions" section and the "Review status" paragraph say "r2 corrects B1 and the two
  minors" and "M1/M2 addressed". Those labels mix this review's B1 with another review's M1/M2. This review's M1 is
  the amendment scope, and its m1/m2 are the diagnostics read and the single-node scope. Name the review each label
  comes from.

### Delta verdict

The blocking sealed-access error is corrected accurately. The record's STOP facts, hashes and containment statement
can now be relied on. The MAJOR finding stays open: the next-steps text still describes a signature-only decision that
the frozen code cannot honour, and that text is what the coordinator would route. That is a text-only fix in
`STOP_RECORD.md` §"What happens next". With M1 fixed and the minors addressed or explicitly deferred, I expect to
accept with minors.

Round-2 verdict: NOT ACCEPTED @ cd51bcb2f755d7adba4a5728242e56def405484b

## Delta recheck of r3 (`cd51bcb2f..14c131062`)

**Scope.** I reviewed one commit, `14c131062de28dd67862b8d42d872c45e2292408`. It is text-only: `STOP_RECORD.md`
(+83/−32) and its line in `MANIFEST.sha256`. No other file changed. The r3 manifest verifies all nine files in place.

### Disposition of open findings

| Finding | r3 status | Notes |
|---|---|---|
| **M1** amendment scope | **Resolved** | Details below |
| **m1** diagnostics read | **Resolved** (ratification is the coordinator's) | r3 names the method: a direct JSON metadata read of the receipted attempt files, outside the access-logged reader. It names the 17 paths: 14 main files `sealed_g5/c3_t1_labels_20261128/<node>/campaigns-wave{1,2}/attempt-1/diagnostics.json`, 2 Titanic files under `sealed_g5/c3_t1_labels_20261128_addendum_1/…`, and 1 AR-control file. It names the only fields taken: `divergent_in_campaign`, `timed_out`, `proposals`. It says the read is left to the coordinator to ratify. The Titanic path matches the code: `g5_addendum.bind` inherits the base `worker.sealed_root`, and `sealed_run` = sealed_root/run_id. Seventeen files equals the 17 TSV rows. |
| **m3** reader log before/after | **Resolved** | r3 says the log held no entries from this release before a2, that a1 never reached the assembly, and that the 4 Dec attempt stopped before `read_node`. It says all six entries are a2's, UTC 22:22:08Z–22:22:09Z, inside a2's window. A six-entry total fits one ledger, one plan and one chunk open per wave for `mlab_cifar10`. |
| **n1** total | **Resolved** | "61 campaign-divergent proposals out of 1,680 (3.6 %)" matches the TSV (61/1,680 = 3.63 %). |
| **n2** `DRIVER_EXIT` | **Resolved** | r3 explains that the line comes from the exit trap, printed outside `tee`, and is captured in `status.txt`. That matches `attempt-a2/run.sh`. |
| **n3** revision labels | **Resolved** | "Revisions" now credits each item to its review: B1, m1, m2, n1 and n2 to this review at `3a96cb37`; M1 and M2 to the Compute-side review `9fcafddcc`; M1 (amendment scope), m3 and n3 to this delta recheck at `a555cc42`. The Compute-side review exists at `9fcafddcc5716af2fd7af9056039016c03b491fa`, and its r2 verdict is ACCEPTED WITH MINORS, as r3 states. |

**M1 is resolved.** "What happens next" is rewritten and now matches the frozen code:
- `bind_readings` requires the note line to equal the line rendered from
  `key_values.t1_table_readings.campaign_divergent_delta_hat`, which is `refuse` in spec `7dcc5815…`;
- `sealed_node` checks the spec sha256 sealed in every main job record;
- the Titanic addendum binds the base note and spec by sha256;
- so a note-only, note-plus-spec or in-place edit cannot pass.

The route it gives for `neg_inf`/`leave_out` is a reviewed executable change, with `bind_readings` and
`verify_evidence` both consulting a separately signed readings amendment. That route also needs new C15 coverage (a
campaign-divergent positive case plus a `refuse` control), a revised release package, and PLAN rows amending
R1-G5-SIGNATURE S8. The alternative is a narrower-roster train/dev row under `refuse`. r3 correctly names
`mlab_imdb`, `mlgym_breakout_minatar` and `mlgym_titanic` as the zero-count nodes, and explains why the current cell
and the driver require the closed eight-node roster. Nothing now presents this as a signature-only decision.

### Remaining items (none blocking)

- **m1-r (MINOR, routing).** Ratifying the direct `diagnostics.json` read is a coordinator action. r3 discloses it
  accurately, and I count its content (campaign-level counts) as non-outcome metadata under the signed `table_open`
  reading. Record the ratification when the record is published.
- **v1 (MINOR, verification limit).** The reader-log facts come from the host and not from committed bytes: six
  entries, 4,267 bytes, sha256 `fc9427b6…`, UTC 22:22:08–09Z, and "none before a2". I confirmed only that they
  agree with the code path and the committed records. A Local check of that log's metadata on TASL-2 would close
  this.
- **n4 (NIT).** "pending in `AUTHOR.md`" does not say where that file lives. It is on `coord/coordinator`, not on
  `main`. The branch could be named.

### Delta verdict

B1 and M1 are resolved, and so are the round-1 and round-2 minors and nits. The STOP record is now accurate on the
refusal site, the sealed reads and their log, the separate metadata read, and the amendment scope. It is sanitized,
and its hashes verify. The remaining items are a coordinator ratification, a host-side metadata check and one nit.

FINAL VERDICT: ACCEPTED WITH MINORS @ 14c131062de28dd67862b8d42d872c45e2292408
