# local/20261210-01 — P0 A4 and the offline gate: amendment, authorization, supplementary freeze, release checks

Author-approved work order (10 Dec, runbook §2 on main 76533ec88). D.3b and Step5 are closed. Governing rows: R1-A4-STAGED-FREEZE,
R1-BX-D9, R1-POSTFREEZE-READS-CHOICES, R1-STAGE-APPROVAL, R1-STEP-ORDER. **No test or evaluation label is read in this task.**

Deliver on task branches, each for independent review:
1. **A4 preregistration amendment draft** (A4 = Track X pick, zero-shot, isotonic-calibrated): what is frozen, the calibration data
   (authorized train/dev only), checker, record format, and the omission path if A4 is not frozen before release.
2. **A4 authorization draft** for the supplementary freeze (inputs, compute needed and where, outputs, hashes), for the author's signature.
3. **Executable supplementary freeze**: an A4-only arms-frozen assembler/checker in the style of `docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md`
   (0d15df33 checker), dry-run on development data; state exactly which step needs Compute (inference/calibration host).
4. **Test-release binding**: `r1/c3/release.py` currently binds one arms-frozen record (L136/L165). Extend the test-release row grammar
   to bind both records (A3+A5 record 4818c70b… and the A4 supplementary record), or the signed A4 omission; plus a **release
   prerequisite checker** that lists and verifies every precondition (both records or omission, units 3–5 bound or omitted, unit-5 chain
   check committed, gate code pins) and refuses otherwise. Tests; full suite base vs tip.
**Prerequisite owners:** Local — items 1–4; Coordinator — reviews, bring the A4 amendment/authorization, the supplementary-freeze confirm
and the signed test/evaluation release to the author; Author — those signatures; Compute — A4 inference/calibration run if needed, then
the single preregistered gate read after release. Report blockers with the owner named; continue local/20261210-02 meanwhile.

## Update 10 Dec (coordinator) — A4 drafts review NOT ACCEPTED (883aebbd); split
Text fixes T1–T8 and the code-pin supersession draft moved to **Writer** (writer/20261210-04) so the track moves while Local is capped.
Local keeps the code, per the review's items 3–6: (3) A4 batch runner (roster bound to the 6,658 IDs + table digests; sealed/unlisted
refusals; release-state guard; server on leased UUID + all-card PID check; client with `cache_prompt: false`, thinking off, temperature 0,
seed 0, cap, `finish_reason` recorded, effective-settings check; inert/fallback/truncation handling; per-call journal); (4) dev PRE-SELECT
scorer, isotonic fit, prediction writer, completion receipt, runtime/inputs manifests, dev replay check; (5) supplementary record
assembler + checker in a **new module** (arms_freeze.py untouched) with synthetic refusal fixtures; (6) release.py two-record + omission
grammar, A4 binding/refusal in the secondary reader, synthetic tests for both routes + a late-attach attempt. Note B4: any release.py change
trips `G5_TAILS_CODE_PINS` — the signed pin-supersession amendment must land with it. Full suite base vs tip; tier-E review per item.

## S3 sequencing (A4 recheck 510f1a3a) — binding for Local and Compute
Every partition read (train/dev too) passes `_g5_tails_prereg`, which compares the committed `release.py` to `5b5f6d4f…`. So: develop the
release.py two-record/omission change on its own branch; it merges to main only with or after the published signed code-pin
supersession. Until then A4 PRE-SELECT/calibration, C1 and any other train/dev reader run on a commit whose release.py is byte-identical
to `5b5f6d4f…`. Put the new A4 checker in its own module (to be pinned as `a4_supplementary_sha256`).


## PUSH RULE (coordinator, 10 Dec 13:00) — read first
Two Local rounds ended on the 180-min timeout with A4/C1 commits only local (a4-gate-release-path-v2 540e7a09, c1-unit5 d23cbb2a). From
now on: **push every commit to its task branch immediately**, and post a checkpoint report on coord/local at least every 60 minutes
(task, branch tip, tests, review state, next). First action this round: push the existing local commits of
`local-20261210-01-a4-gate-release-path-v2` and `local-20261210-02-c1-unit5`, and report.

## Coordinator review NOT ACCEPTED @ ab439328 (`review-20261210-a4-code-claude` @ e05e0ab6) — fix B1–B5, m1–m5; branch split (b)
- **B1:** the free-memory floor max(34 GiB, peak + 4 GiB) is an **admission** check before the A4 server loads (R1-A4-DECISIONS (4)); after
  load and at pre-seal check isolation only. Realistic fixture: a 49,140 MiB card.
- **B2:** drop the top-level `/props.default_generation_settings` comparison; verify argv, the request body, per-reply evidence
  (`finish_reason`, empty `reasoning_content`, usage) and `n_ctx`/`total_slots` as `endpoint_guard` does; store `/props` verbatim; fixture =
  the committed real capture `d3a_driverfix_20261129/captures/success/props.json`.
- **B3:** an admission refusal leaves the attempt unused (A5 rule) — admission before `attempt-NN/` is created.
- **B4:** inert = no-op only (`AF.is_noop`, as the signed rule layer and A5); duplicates get a model call and enter calibration,
  PRE-SELECT and replay.
- **B5:** PRE-SELECT scores all labelled rows of the PRE-DUP primary dev population incl. inert rows (as A3/A5), via
  `B.primary_dev_population` (no extra node filter).
- m1 remove the "1-Lipschitz" claim; m2 cross-check authorization model/server/template/floor vs manifest runtime and pin 2959c1b0… /
  1d01aca7…; m3 require q8_0 K/V flags; m4 bind `--preflight-peak-mib` to the measured preflight receipt; m5 realistic host fixtures.
- **Split (coordinator choice (b), S3):** put `a4_contract` / `a4_freeze` / `a4_run` (+ tests) on a branch with the ORIGINAL release.py
  (5b5f6d4f) — this is what merges to main and runs A4. Keep the release.py two-record/omission change + `release_prerequisites.py` on a
  separate branch that lands only with the signed G.5 code-pin supersession, before any test release.
Then full suite base vs tip on the runner branch and a fresh re-review. Next after acceptance: Compute values-free Ada preflight (peak →
admission floor, max reply length → max_tokens ≥ 2×, template, /props), roster digest from the A5 inputs/host tables, train/dev dry-run,
then the run authorization to the author.

## Runner re-review ACCEPTED WITH MINORS @ c33271d9 (`review-20261210-a4-code-claude` @ 8d35f00e); release branch staged only
Before the runner merges: **n1** add a reviewed `measure` step that emits `r1_c3_a4_preflight_measurement/v1` (track the server PID's max
memory over model load + fixed synthetic or train/dev prompts at the signed cap; this receipt sets the admission floor and is bound by the
note); **n2** commit a matched full-suite comparison for the runner tip (zero new failures); n3/n4 optional (n4: pass the record's split
digest for the sweep2 source). Report the new tip; the coordinator re-checks only those changes and merges the runner to main.
The release branch (e2575bb2) is NOT for merge: it needs a full tier-E review at the code-pin supersession implementation tip (it reworks
the partition-read lock: historical receipt checks, `prereg_frozen(expected_builder_sha256=…)` early return, `for_lock`).

## A4 runner MERGED to main 9236d17c7 (coordinator suite SAME-FAILURE-IDS; release.py 5b5f6d4f unchanged)
Compute (card below) does the values-free Ada work; Local supports. Release split e2575bb2 stays held for the supersession.

## A4 build-inputs STOP (compute 197) — fix the runner's JSON reader (top priority for Local)
The signed sweep-2 feature table (379b17ca…, bound by the amendment and the confirmed record) contains `NaN` literals; the runner's
`_strict_jsonl` rejects non-finite constants, so `build-inputs` stops before any label read. The table bytes must not change. Fix the
reader to accept exactly what the A3/A5 readers accept for these tables (e.g. allow NaN/Infinity tokens where the feature schema allows
missing values; keep strictness for every other file and refuse NaN in IDs/keys/labels), with tests on a fixture containing NaN; verify the
table hash is still checked on the raw bytes. Tier-E review of the delta; full suite; the coordinator re-merges and Compute retries
`build-inputs` from the new code commit (the signed A4 code_commit binding moves with it — say what changes in the draft authorization).
Also note: run Compute steps from a detached checkout of the exact signed code_commit (attempt a refused on main HEAD — expected).

## NaN-reader review NOT ACCEPTED @ 0d89bf89 (`review-20261210-a4-code-claude` @ b2fa040a) — one more fix
**B1:** the Sweep 1 table (d0048567…, same c3_features/v3 featurizer) is still read with `_strict_jsonl` in `build_inputs`
(a4_run.py:1203/1206) and `load_signed_manifest` (:1387) → the next build-inputs will STOP on it. Read it with `_feature_table_jsonl` and a
`sweep1` schema equal to the Sweep 2 nullable set, in both places; keep proposal_id, node and the two hash fields strict; regression test.
Minor: in `build_inputs`, check the raw-byte SHA-256 before parsing (swap the two lines). Compute (values-free) should confirm every Sweep 1
row's `node` is in `t0_nodes` (the out-of-scope check would refuse e.g. openml_wdbc). Report the new tip; the coordinator re-checks only
that change, then merges.

## Compute 201: the Sweep 1 table has 653 `openml_wdbc` rows (sensitivity node, not in t0_nodes) → coordinator decision
The signed A4 population is the 6,658 primary IDs (no Sweep 1 rows, seven t0_nodes); `openml_wdbc` is the PAPER_B_PLAN §2 sensitivity node
and is outside it. So the reader must **explicitly skip** Sweep 1 rows whose node is not in `primary["t0_nodes"]` (count them and record
the count + node names in the inputs manifest), instead of refusing; rows of the seven t0 nodes stay fully checked (duplicates, schema,
NaN-nullable fields, strict IDs/hashes). 494 lines carry NaN → the nullable sweep1 schema is required. Implement with the B1 fix in one
delta, regression tests (a fixture with an out-of-scope node row), and state the rule in the draft authorization. The coordinator's
reviewer re-checks this delta.

## PRIORITY REMINDER (coordinator, 11 Dec 04:00)
The A4 Sweep 1 reader fix (B1 NaN-nullable sweep1 schema + explicit skip of non-t0 nodes, hash-before-parse) is P0 and comes BEFORE
D.3c units (P1). D.3c C1 was delivered first — fine, but do the A4 fix next, push it, and report; it blocks the A4 Ada preflight.

## CORRECTION of the coordinator's 11 Dec rule (review 8ba9f547 @ b41e16ed: NOT ACCEPTED, B2)
My "skip non-t0 Sweep 1 rows" rule was wrong: the signed 6,658-ID population includes `openml_wdbc` (A5 predict-only PROTOCOL.md:12–13:
eight T0 nodes incl. the WDBC sensitivity row + eight G.5 nodes), the gate builds a wdbc_sensitivity run, and ARMS-WDBC A says A3 trains
and selects on all eight T0 nodes plus T1; the seven-node `t0_nodes` is the evaluation set only. **New rule:** use the eight T0 nodes
(`p3_split.T0_NODES` / `gate_input_builder.ALL_T0`) for the A4 arm population, the Sweep 1 repeat keys and PRE-SELECT, exactly as A3/A5;
accept WDBC rows in Sweep 1 and Sweep 2 (nothing skipped; `sweep1_excluded_nodes` empty or removed); PRE-SELECT expected nodes = all eight
T0 + T1; keep the seven-node set only where evaluation uses it. Keep the nullable-NaN reader and hash-before-parse. Tests; matched full
suite; report the tip for a recheck of just this change.

## Next A4 blocker (compute 206, values-free) — `metric` in the signed tables
Counts confirmed: Sweep 2 5,012 rows incl. 616 openml_wdbc; Sweep 2 ∪ G.5 = 6,658 unique IDs, ID-set digest 9ebc6139… = the A5 roster
digest; NaN only as numeric feature values (Sweep 1 780, Sweep 2 2,204, G.5 0); no numeric ±Infinity; G.5 has 61 *string* "-Infinity"
values in `delta_hat`. **Blocker:** `metric` is in `FORBIDDEN_TABLE_FIELDS` (a4_run.py) and is present in every Sweep 1/Sweep 2 row, so
build-inputs STOPs at the first row. Coordinator decision (engineering, no scope change): the reader must **project the rows to the
allowed fields before the forbidden-field check** — drop `metric` (and any other forbidden field) at load, record which fields were
dropped and their counts in the inputs manifest, and assert by test that no dropped field can reach the features, prompt, PRE-SELECT or
calibration; the table hash stays checked on the raw bytes. Confirm the G.5 string "-Infinity" in `delta_hat` is handled exactly as A3/A5
handle it (or that delta_hat is not an A4 input). Push, tests, matched full suite; coordinator recheck of just this delta.

## Next A4 blocker (compute 210) — split v1/v2 equality is stricter than the signed contract
build-inputs (fresh full checkout of 0a050c22 on Ada) STOPped in `_validate_receipt` before any label read: the signed sweep-2 train/dev
receipt de95b218… records split_sha256 b5967dd7… (P3 split v1) while the confirmed primary record pins split_file 4dd46796… (v2); a4_run
requires exact equality. `r1/c3/p3_split.py` states both split files stay admissible wherever a split file is pinned ("v1 is v2 restricted to
the v1 nodes … keeps its meaning"). Fix: accept the receipt's split if it is one of the admissible P3 split files (v1 or v2) exactly as
A3/A5 (`arms_freeze`) do, and check the T0 assignments are identical; also carry n4 (pass the record's split digest for Sweep 2/Sweep 1).
Tests incl. a v1-receipt fixture; matched full suite; coordinator recheck of just this delta. Before finishing, grep a4_run/a4_freeze for any
other exact-equality check against the primary record that A3/A5 treat as an admissible set, and report them together.

## build-inputs PASSED (compute 215; manifest ab6d8239…, 6,658, roster 9ebc6139, dropped fields exactly as expected) — next blocker: `tr` file operand (P0, do first)
`measure` STOPped before any model call: a4_run.py runs `tr "\0" "\n" /proc/<pid>/cmdline` with the file as an operand; GNU tr takes no file
operand (exit 1 "extra operand"). Four sites: a4_run.py ~746, ~750 (`_measurement_identity` cmdline/environ), ~914 (`_recheck_isolation`
environ), ~1017 (`preflight` cmdline). Fix: read `/proc/<pid>/cmdline` and `/proc/<pid>/environ` directly in Python (bytes split on NUL; no
subprocess), with a test using a real NUL-separated fixture and a test that fails on the old operand form. Grep the whole A4 runner for any
other shell command built with operand assumptions (tr/ps/nvidia-smi/ss/lsof) and report. Tests, matched suite, coordinator recheck.

## A4 Ada measure/admit/preflight PASSED (compute 218) — one paperwork blocker: the accepted review binding for faaf7cc4
measure peak 21,676 MiB; admit 39,418 MiB free vs floor 34,816 MiB; preflight PASS (n_ctx 32768, total_slots 1, listener = server PID,
server_args 6963c435…); ≈0.10 GPU-h; no prediction/label read. build-inputs at faaf7cc4 STOPs: "A4 review commit lacks one accepted binding
to the exact execution code commit" — the merged review `A4_PROC_READER_REVIEW_20261211.md` deferred its structured accepted binding until
the matched full suite cleared. **It has cleared:** coordinator full suite base vs merge, 0 new failures (main 1353f8fb); Linux focused 94/94
(compute 217); coordinator Claude review ACCEPTED WITH MINORS (`review-20261210-a4-code-claude` @ 13c8750c). Add, as the worker
reviewer, a review-only descendant commit carrying the one structured accepted binding to faaf7cc4da6b86451a91990bc2e87c572451a408 in the
exact form the runner's F.verify_code_review_commits expects (no code byte changed); push; report the commit. The coordinator merges it to
main; Compute then rebuilds inputs at faaf7cc4 and runs the dry-run.

## (coordinator, 11 Dec 14:00) The A4 review-binding commit is being produced by the coordinator's reviewer — Local: no action on it.

## A4 run-authorization review NOT ACCEPTED @ writer 60a52a35 (`review-20261210-a4-code-claude` @ 4f295e71) — B1 runner fix (P0, do FIRST)
The note is correct, but `predict`/`replay`/`score` cannot run under ANY published note: `load_authorized_inputs` uses one `--repo-root`
for two incompatible checks — `check_run_authorization` reads the note via `release._committed` (HEAD must be a main commit after the note),
while `load_signed_manifest` → `_verify_code_commits(..., head=code_commit)` (a4_run.py ~1067–1072, ~1435) requires HEAD == faaf7cc4.
Fix: read authority files (PLAN, note, amendment, record) from the published main checkout given as `--repo-root`; verify the executing
code from its own checkout (repo of `Path(__file__)` HEAD == code_commit, or A4 module bytes equal code_commit's); check ancestry and the
review-only rule without `head`; add an end-to-end test that publishes a synthetic note AFTER the execution commit and runs
load_authorized_inputs → predict admission (and replay/score). New execution commit → then (coordinator) a new review-only binding,
(Compute) a values-free build-inputs rebuild; the note's code_commit, code_review_commit and inputs_manifest_sha256 change; everything else
stays. Push, tests, matched suite, report.
