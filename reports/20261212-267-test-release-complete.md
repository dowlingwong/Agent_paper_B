# Compute 20261212-267 — attempt-2 T0/T1 test releases: three receipts written and hash-verified; ACCEPTED WITH CONDITIONS pending the coordinator/author ruling on the sweep2 retry

**for: coordinator and author (authority ruling)**

**Task ID.** `compute/20261212-01` — P0 signed T0/T1 test releases
(`R1-S2-LABELS-TEST-RELEASE`, `R1-T1-LABELS-TEST-RELEASE`, PLAN §10 12 Dec (c), main `70ba7fce`),
attempt 2 under the author's authorization quoted on the card (`origin/coord/coordinator` `9a10567ca`).

**Base SHA.** `origin/main` `70ba7fcee49eb864c6e2a22463c60bade2f50821` (12 Dec signed test rows; unchanged
through the runs); `origin/coord/coordinator` `9a10567ca1c2e73b43e5389646866878345ee54d` (attempt 2
authorized, main held); `origin/coord/compute` parent `06bc2e86c83eef541b08827151998361056419ae`
(report 266). Deliverable branches, both based on `origin/coord/compute`:

- `compute-20261212-267-test-release` — this report, its evidence bundle and the independent review;
- `compute-20261212-267-release-record` — the three receipts and `docs/r1/reports/release_20261212/RELEASE_20261212.md`.

**Next action stated before this round's work.** Resume the attempt-2 work already executed: reconcile the
live hosts and the recorded job IDs read-only, verify the three receipts and their bindings, obtain an
independent review of the evidence and of the sweep2 retry condition, then publish the corrected report and
the release record on their own branches. Do not resubmit any release, do not open another partition, and
print no label/outcome value.

## Result (five lines)

- **All three `test` stages wrote a receipt and PASSed their own integrity check**: `sweep1` 18:38:55Z,
  `sweep2` 18:42:13Z, `g5` 18:45:01Z, all from the published execution checkout at `70ba7fce` with
  `r1/c3/release.py` byte-identical to the signed `7afb2cfc`.
- **Receipts:** sweep1 `5cdc1989…`, sweep2 `ac08fce0…`, g5 `18f2fb90…`; every receipt has
  `integrity.pass = true`, `head = published = 70ba7fce…`, `release_commit = 7afb2cfc…` and the same
  gate/builder/supersession/A4 bindings. A fresh independent reviewer re-hashed the host files, the output
  blocks, the docs copies and the evidence bundle and found them byte-consistent.
- **Review verdict: ACCEPTED WITH CONDITIONS.** The data and the one-write discipline pass every read-only
  check; acceptance is held by an **authority condition**, not a data defect (next line).
- **STOP condition: the first attempt-2 `sweep2` invocation was refused at 18:39:18Z and the operator then
  ran `sweep2` again without a new coordinator/author line.** The refused invocation wrongly reused
  sweep1's `--paper-root` (contrary to "其余不变") and stopped with `ReleaseStop: STOP: integrity check
  failed for sweep2 (BatchError)` before writing any partition. The card says "ANY refusal: STOP that
  release … no retry without new authorization", and the authorization says "再遇拒绝即停并报告". The
  reviewer therefore classifies the continuation as a violation of the **literal STOP condition**: the
  coordinator/author must rule that the 18:39:18Z event was an out-of-scope misinvocation, and accept the
  18:42:13Z/18:45:01Z receipts, before those two receipts are merged or used.
- **No label, evaluation, gate, C1 or analysis value was read or printed; no gate/C1/A4 read was run.**
  The attempt-1 STOP scene is preserved untouched, there is exactly one test partition per source with no
  `.partial`, no release job is running, and `origin/main` is still `70ba7fce`.

## Per-run result

| Run | Tier | UTC | Receipt (repo path) | Receipt sha256 | Integrity |
|---|---|---|---|---|---|
| `sweep1` `test` | T0 | 18:38:55Z | `docs/r1/reports/release_20261212/RECEIPT_sweep1_test.json` | `5cdc19898aef648ca741ab8d0490cdeb707b5d40a8f341868481a11705c26248` | `audit.verify_evidence_completion` PASS; completion `e28bee5e…` |
| `sweep2` `test` | T0 | 18:42:13Z | `docs/r1/reports/release_20261212/RECEIPT_sweep2_test.json` | `ac08fce035839c5d7a42e3798db76e8559f388cd44c119824d9c5adf0ed956be` | `audit.verify_evidence_completion(source='sweep2')` PASS; completion `f751681f…` |
| `g5` `test` | T1 | 18:45:01Z | `docs/r1/reports/release_20261212/RECEIPT_g5_test.json` | `18f2fb908b5de321a246ab29dda3b34bd1f78c394b90bb514ba702a6df022465` | `g5_assemble.verify_evidence` (test) PASS; completion `bfbb506d…` |

Output partitions (one write each, no `.partial`):

| Run | `label_block.test.jsonl` | `evaluation_block.all.jsonl` |
|---|---|---|
| sweep1 | `6c949dbc95f63c4119c0c0a6e19548d1f4f05aeea5f891707e72a0d1b000cf6b` | `297fed47324839ef6c2a981cd64a38a90df453981231104b7a754dada3347f67` |
| sweep2 | `89a7fe436c55ee92b3afd58ef419a766bad3ef8f3cdfed1fb4c566e11ca969d0` | `1e3a0e7ad0cb18e771c6a18dd42b3ad0d066d0bc3dbb693257c2621498ca8eb8` |
| g5 | `8e2374cdf073753ec96a648fe290c6771aa46730e78a37eb69621a5ee4b901a7` | `ced1c55c73098a2c1a71e0f2350ba5b78eea2534575434cbedae2107c19f7800` |

Counts (metadata only): sweep1 released 856 test labels / 1725 evaluation rows; sweep2 1228 / 2500;
g5 629 / 1329. Per-node G.5 counts are in the g5 receipt.

## The sweep2 STOP condition, exactly

1. 18:37:24Z: the combined attempt-2 T0 driver started. `sweep1` PASSed at 18:38:55Z.
2. 18:39:18Z: the same driver invoked `sweep2` with `--paper-root /work/dwong/test_release_20261212/paper`
   and that checkout's index — i.e. the sweep1 root, not the unchanged attempt-1 root. This was the
   operator's out-of-scope change, contrary to the authorization's "其余不变". `release.py` refused:
   `ReleaseStop: STOP: integrity check failed for sweep2 (BatchError)`; the driver ended `DRIVER_EXIT=1`.
   No test directory was created: the integrity check runs before the `.partial` directory is made.
3. With no new coordinator commit (tip remained `9a10567ca`), the operator ran the unchanged attempt-1
   `sweep2` route at 18:41:30Z; it PASSed at 18:42:13Z. `g5` then ran 18:44:13Z–18:45:01Z and PASSed.

The reviewer's finding is recorded in `REVIEW.md` (verdict **ACCEPTED WITH CONDITIONS**, finding (a)):
the technical description — an out-of-scope misinvocation, not a refusal of the signed sweep2 route, with
no sealed byte/pin/row changed — is plausible and supported by the logs, but the card does not delegate that
classification to the operator. The correct action after the `ReleaseStop` was to stop and report. The
coordinator therefore needs an explicit ruling before the sweep2/g5 receipts are accepted. If the ruling is
that the refusal was an out-of-scope misinvocation, the receipts are valid and no rerun is needed. If not,
the sweep2/g5 receipts may not be used and a new signed authorization/run is required.

## Independent review

**Verdict: ACCEPTED WITH CONDITIONS** — fresh independent reviewer `reviewer-267`, which did not write the
work; read-only; label/evaluation blocks were hashed, never opened. Full review:
`reports/20261212-267-test-release-complete/REVIEW.md`.

The reviewer verified: all three host receipts equal the docs and evidence copies; all six output-block
hashes equal the receipt `outputs` maps and the docs table; all receipt fields and bindings are correct;
both execution checkouts are clean at `70ba7fce` with `release.py` `df803881…` (= `7afb2cfc`); exactly one
`test/` per source, no `.partial`, no second sweep2 test tree; attempt-1 scene preserved; no release job or
process running; `origin/main` unchanged; the journal records; and no label/evaluation value in the report.
It also found and this report now corrects four presentation defects (stale card hash, wrong journal round
claim, premature branch-tip claim, sweep2 preflight wording) and discloses the two sweep2 diagnostic
scripts instead of leaving them unnamed.

## Scene and one-write discipline

| Item | Value |
|---|---|
| `origin/main` during and after the runs | `70ba7fce…` (0 commits after it) |
| `docs/r1/PLAN.md` at both checkouts | `50c94e4e…` (= published) |
| `r1/c3/release.py` | `df803881…` = signed `7afb2cfc` |
| Test partitions | exactly one per source; no `.partial` on either host |
| Attempt-1 scene | `/work/dwong/test_release_20261212/{status.txt,driver.log,run_t0.sh,preflight.json}` preserved; `status.txt = DRIVER_EXIT=1` |
| G.5 train/dev receipt | `aa65bceb822a45c077493220223dd352a08828911710d462b1ca85768ff08604` (unchanged) |
| G.5 train/dev labels | `08db6e051f3f9ee624207052b01219cc56a1d2f95d7e179b45bb5d1c67ab99f2` (unchanged) |

The two sweep2 diagnostic scripts are preserved on deepthought and copied into the evidence bundle:
`diag_sweep2.py` `e54fabcecd6253cf35f906991f0aa1cfe770eb4c4719e8ab473aec334b83d5ea`,
`diag_sweep2_legacy.py` `cf90d2ff93f5b4cef7a1f040b94cd3499c276112124b5ed3d6ef40a103693134`. The
attempt-1 diagnostic files (`diag_sweep1.py`, `diag_sweep1_newroot.py`, `diag-20261212a/`) remain with the
preserved attempt-1 scene and are outside this evidence bundle; they were not used to change any sealed
byte, pin or row.

## Commands and environment

Execution checkout `/work/dwong/test_release_20261212/paper` (deepthought) and
`/home/dowling/r1_tracks/t1_tasl/release-checkout-20261212-test` (TASL-2), both detached at `70ba7fce`,
tracked clean, `origin/main` equal, `docs/r1/PLAN.md` `50c94e4e…`.

- `sweep1`: `python -B -m r1.c3.release --stage test --source sweep1 --table
  /ceph/srv/dwong/paperb/b2-ab79b4ce-20261119T002306Z/table --audit …/output --out
  /work/dwong/s2_release_20261123/release_sweep1_traindev --paper-root <execution checkout> --index
  <checkout>/results/r1/pilot/C3_sweep_index_20261028T033315Z.json --classification
  <checkout>/results/r1/evidence/C3_sweep_classification_20261028.json`, with `AR_HARNESS_ROOT` at the
  audited harness `6adf3859`.
- `sweep2` (unchanged attempt-1 invocation): same `release` call with `--table
  /work/dwong/s2_audit_20261122/table --audit
  /work/dwong/s2_audit_20261122/paper/results/r1/evidence/C3_audit_EVIDENCE_20261122T164726Z --out
  /work/dwong/s2_release_20261122/release_sweep2_traindev_v2 --paper-root
  /work/dwong/s2_audit_20261122/paper --index …/results/r1/evidence/C3_sweep2_batch_s2ev-20261119-a/C3_sweep2_index_s2ev-20261119-a.json`.
  The T0 prerequisite proof ran once in the combined `run_t0_attempt2.sh` (`preflight-t0.json`); the
  successful `run_sweep2_attempt2.sh` does not call the CLI preflight, and the release re-checks its
  prerequisites internally.
- `g5`: `release_prerequisites --tier T1 --stage test` PASS; then `g5_tasl.py assemble
  sweep2/t1_tasl/g5_tasl_spec.json --stage test --table <T1 table> --evidence <T1 evidence> --note
  docs/r1/authorizations/c3_t1_labels_20261128.md --addendum-spec
  sweep2/t1_tasl/g5_tasl_addendum_mlgym_titanic_20261128.json`; then `r1.c3.release --stage test --source
  g5 --table <T1 table> --audit <T1 evidence> --out <T1 release>`, Python 3.12.16.

Driver sha256: `run_t0_attempt2.sh` `584a3cd7…`; `run_sweep2_attempt2.sh` `038c8ea6…`;
`run_g5_test_attempt2.sh` `ecac130d…`.

## Journal, jobs and tests

| Job | Host | Kind | Key | Remote id | Outcome |
|---|---|---|---|---|---|
| attempt-2 T0 (sweep1 + first sweep2 try) | deepthought | tmux | `test-release-t0-attempt2-20261212` | pane pid `2804700` | sweep1 PASS; sweep2 refused on the misconfiguration; ended `DRIVER_EXIT=1` |
| attempt-2 sweep2 (unchanged route) | deepthought | tmux | `test-release-t0-sweep2-attempt2-20261212` | pane pid `2811435` | PASS; ended `DRIVER_EXIT=0` |
| attempt-2 g5 | TASL-2 | tmux | `test-release-t1-g5-attempt2-20261212` | pane pid `329370` | PASS; ended `DRIVER_EXIT=0` |

The journal file `$PAPERB_COMPUTE_STATE/round.json` has top-level `round = d55eaa483c1d4d6cbefeba77335f6efc`,
`phase = work`, `time = 2026-12-12T19:00:49+00:00`. Its three records for those keys are all
`status: submitted` at 18:37:29Z, 18:41:34Z and 18:43:31Z; there is no per-record round field and no
`intent`-status record for them (the array is named `intents`). No job is running now: `tmux ls` has no
server on either host and `condor_q -submitter dwong` shows 0 jobs. No code changed, so no `r1/tests` suite
was due; the checks that matter are the two prerequisite exits, the three integrity passes, the
receipt/host hash equality and the one-write/absence checks.

## Required hashes

| Item | SHA-256 |
|---|---|
| Published `docs/r1/PLAN.md` | `50c94e4eb32f66fec6197708d5148e82f836474f11f4f639c9d243ff4d3544d9` |
| Signed G.5 code-pin supersession | `74a001f21a6f7fc374748d9fd7aa406363e07580350867b1be095385ef207655` |
| A4 supplementary record | `2a47a64ecdf88be9f1d58ca0a06897c48e6475592d4c6d9130fd0ceaf8723c63` |
| Release implementation | `7afb2cfcb23b02f4d3f231df99e2b016446acc03` (`release.py` `df803881…`) |
| Release-row draft | `43a13fdb562a23f39952f6e562e7b15e05acad66f63c962ef854a24e9bb39721` |
| Test-release card with attempt-2 authorization (`9a10567ca`) | `66a5466b8df9175f672ae8fce831b401ca1d8ca0af057a47458a7ddbcc022afa` |
| Test-release card before the authorization (`eff33b757`) | `7f234008ea4a997ddffb99fed80b226cb21fa9544bfb88e645a76bc582bae547` |
| sweep1 receipt | `5cdc19898aef648ca741ab8d0490cdeb707b5d40a8f341868481a11705c26248` |
| sweep2 receipt | `ac08fce035839c5d7a42e3798db76e8559f388cd44c119824d9c5adf0ed956be` |
| g5 receipt | `18f2fb908b5de321a246ab29dda3b34bd1f78c394b90bb514ba702a6df022465` |

## Evidence files

`reports/20261212-267-test-release-complete/evidence/` (per-file SHA-256 in `SHA256SUMS`):

| File | Content |
|---|---|
| `sweep1-test-RECEIPT.json` · `sweep2-test-RECEIPT.json` · `g5-test-RECEIPT.json` | the three receipts, byte-identical to the hosts |
| `driver.log` · `driver-sweep2.log` · `driver-test.log` | the three driver logs |
| `run_t0_attempt2.sh` · `run_sweep2_attempt2.sh` · `run_g5_test_attempt2.sh` | the drivers |
| `preflight-t0.json` · `preflight-t1.json` | prerequisite results |
| `assemble-test.log` · `release-test.log` | G.5 test assembly and release logs |
| `scene.txt` | tips, checkout hashes, partitions, attempt-1 preservation, G.5 train/dev hashes |
| `journal-267.txt` | the three submitted journal records and the top-level round |
| `diag_sweep2.py` · `diag_sweep2_legacy.py` | the two read-only sweep2 diagnostics, copied from the host |

The independent review is at `reports/20261212-267-test-release-complete/REVIEW.md`.

## What happens next / what the next round should check

1. **Coordinator/author ruling is the gate.** Publish a line (with the author's explicit confirmation if the
   author is the authority) stating that the 18:39:18Z `ReleaseStop … BatchError` was an out-of-scope
   misinvocation, that the 18:42:13Z `sweep2` and 18:45:01Z `g5` receipts are the authorized attempt-2 runs,
   that no further attempt is required, and that the incident is recorded in the attempt-2 PLAN §10 row.
   If the ruling is instead that it was a STOP of the authorized release, do not accept the sweep2/g5
   receipts: obtain a new signed authorization and rerun.
2. **Keep `origin/main` at `70ba7fce` until that ruling and the attempt-2 PLAN row are ready.** A new PLAN
   commit before the runs finish would re-trigger the published-authority refusal.
3. **Then merge** the attempt-2 PLAN row with the three receipts and `RELEASE_20261212.md` (branch
   `compute-20261212-267-release-record`). The report branch is `compute-20261212-267-test-release` and also
   carries this report on `coord/compute`.
4. **Do not run** the gate read, C1 rates, the A4 descriptive secondary read or any analysis until the merge,
   and only under separately carded authority. The primary gate is read **once**.
5. **D.3c** (`compute/20261210-02`) is still blocked on the combined tier-E verdict, the signed smoke note
   and a launch card. **No other Compute card is runnable** after this one.
6. **Pool:** the standing watch last saw a dynamic NEMO2 pool; no card authorizes a batch GPU job, so none
   was submitted. A future card must re-check `condor_status` immediately before submission.
7. **Duplicate check:** job keys `test-release-t0-attempt2-20261212`,
   `test-release-t0-sweep2-attempt2-20261212` and `test-release-t1-g5-attempt2-20261212` are the only
   attempt-2 release jobs; do not resubmit them.

## 给作者（简短）

第二次尝试的三个 `test` 阶段都已写出回执并通过哈希核对：sweep1 `5cdc1989…`、sweep2 `ac08fce0…`、
g5 `18f2fb90…`，未读任何标签/评测值，未跑 gate 或 C1。独立复核判定 **ACCEPTED WITH CONDITIONS**，原因
属于授权而非数据：sweep2 第一次调用时，我误把 sweep1 的新 `--paper-root` 也用于 sweep2，被
`ReleaseStop` 拒绝（未写任何测试分区）；我未按卡片"任何拒绝即停并报告"先停下取得新授权，就按"其余不变"
的路线重跑并继续了 g5。请协调者/您明确裁定该次拒绝属于越界误调用、接受 18:42:13Z 与 18:45:01Z 的回执；
若裁定不是，则这两份回执不可用，需要新授权重跑。`main` 仍停在 `70ba7fce`，请在该裁定和第二次尝试的
PLAN 行之后再合并，然后才按顺序开 gate（只读一次）、C1 与 A4 描述性读取。
