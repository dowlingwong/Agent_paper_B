# T1 release inputs — four G.5 addendum run-final seals (Compute record)

**Task.** `compute/20261202-03` (T1 release inputs Compute can collect; standing card, no new card
was published after `compute/20261203-03`). The merged checklist
`docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md` names Compute as the supplier of the
four addendum run receipt digests, K = 10 evidence, closed server spans and settled remote claims
(row "Run seals, K lock and proposer/remote final"). The four addendum **node** seals and attempt
ledgers were already recorded (`docs/r1/reports/g5_t1_release_inputs_addendum_1_20261203/`,
`…_addendum_3_20261203/`, `…_addendum_4_20261203/`, and the addendum-2 STOP record), but the
addendum **run-level** seal (`<run>/_run/`) had never been made: 0/4.

This record supplies those four run-level receipt digests. It runs the signed `seal_run`
procedure once per addendum from that addendum's own launch checkout. It does not open, aggregate
or release a label or evaluation value, and it changes no signed note, spec, pin or verdict.

- **Base.** `origin/main` `456ecbc3eb145488374b9b5b1c2ff6fa578d87d7` (the Forest Cover
  release-input receipt and Paper C A/A preparation STOP are merged).
- **Queue base.** `origin/coord/coordinator` `e9782abfe` (no new Compute card after
  `compute/20261203-03`).
- **Report base.** `origin/coord/compute` `3284dd87a` (round 20261203-22).
- **Deliverable branch.** `compute-20261203-07-addenda-run-final`, cut from `456ecbc3e`.
- **Publication to `main` is the coordinator's.**

## Result (five lines)

- **PASS — all four addendum run seals now exist and verify.** Addenda 1–4 each have a
  `_run/SEAL_RECEIPT.json` whose `files` map re-verifies with no missing and no extra file:
  `0608e89646fb8a65d67d4b58e61d86b33c9801c883105833eb972e60f09bd1e0`,
  `795494f3f009e709ad14be0a28756a5ed6b10d7c28024315a27a850073e849c5`,
  `9c3518218866ed05475f28427d92901f9b940a8194bd8bec08e028c26354a79b`,
  `bf828e0c73b8bd4a6507119274fc05453f8a16ae2e9accfe8e7b8de707febabe`.
- **K = 10 is recorded for all four runs.** Addenda 1 and 3 carry a run-level `_k_lock.json`
  (`K: 10`, `K_row: null`); addenda 2 and 4 stopped in `campaigns-wave1` before any audit phase and
  have no run-level K lock, but their sealed `job_record.json` carries `K: 10` (as do all 13 job
  records across the four addenda).
- **Server spans and remote claims settle.** Six registered server-span receipts cover the four
  runs, each with a `stopped_utc` and `span_seconds`; `closed: false` throughout is the normal
  clean-SIGINT path (`closed: true` is the `close-server` recovery path, as the addendum-4 review
  established). No run has an open claim or a `_remote` claim file; `check_remote_final` returned
  `None` for all four (no TASL-7 audit chunk was claimed).
- **No job, no move, no re-seal.** The commands are `seal-run` on four already-ended runs; they
  copied run-level metadata into a new `_run/` directory. No evidence job was submitted, no file was
  moved, and no existing seal was rewritten (`_run.partial` is absent for all four).
- **This closes the run-seal row only.** It does not supply the P11 C15 assembly/release coverage,
  the frozen tails amendment, the exact-package review or the author's `R1-T1-LABELS-UNSEAL` row.
  Those remain the T1 release steps.

## Finished deliverable — four addendum run seals

| Addendum | Run ID | Node | Node receipt sha256 | Run receipt sha256 |
|---|---|---|---|---|
| 1 | `c3_t1_labels_20261128_addendum_1` | `mlgym_titanic` | `ba43c0084aba6ec2528f08f173f99cc66b233c21d14d3f15682cf699186c2080` | `0608e89646fb8a65d67d4b58e61d86b33c9801c883105833eb972e60f09bd1e0` |
| 2 | `c3_t1_labels_20261128_addendum_2` | `mlgym_metamaze` | `97c26b1eb3310720a31eef4e13fb72d91733ecfa66c49420053a9bfb94fde7a6` | `795494f3f009e709ad14be0a28756a5ed6b10d7c28024315a27a850073e849c5` |
| 3 | `c3_t1_labels_20261128_addendum_3` | `gc7rc_etth1` | `7bbc159e974a7177908b94b9f4f99247c9543777bea42389e71b8c5fbfacac1c` | `9c3518218866ed05475f28427d92901f9b940a8194bd8bec08e028c26354a79b` |
| 4 | `c3_t1_labels_20261128_addendum_4` | `gc7rc_forestcover` | `2d38e782f7a86447eabb554fc3812746dc3df102cc2ed103d7d12472e1ff118c` | `bf828e0c73b8bd4a6507119274fc05453f8a16ae2e9accfe8e7b8de707febabe` |

Every run receipt has `schema: g5_tasl_seal_receipt/1`, `label: EVIDENCE`,
`seal_mode: procedural`, `kind: run`, `not_run: []`, `remote_final: null`, `spec_sha256` equal to
the bound addendum spec and `addendum_note_sha256` equal to the published note. The run receipts
were sealed on TASL-2 at `18:03:30Z` (1), `18:03:34Z` (2), `18:03:37Z` (3) and `18:03:39Z` (4) on
2026-12-03.

### Bound spec and note digests

| Addendum | Bound spec sha256 | Published note sha256 |
|---|---|---|
| 1 | `2b68a4f40212acbc30a84867486e07ae6485efd4134a4cb778392f2e9f50ad5b` | `c30dc6573427863855ba1bce180cbdbab37fec1fb1ca30df13899e72823441e7` |
| 2 | `4112e44995dedf1136d1c926c57c9d9bd052a07be339cd0d93a134e070d0f85d` | `093780b66438e44c8aa73883fb6c93779b65d01f599e84e55fc207d9a5497824` |
| 3 | `6c3323cae31c1f4e9433412143538dc3045323364f7b29b8d77c003464592758` | `903eb07a42affdd6f660847388ef3b318da3b50e62d0aed4a4ce8cfe05e1093b` |
| 4 | `2834327aac53e5172cef3dce4aafd4f646903c0c3f4af7dc86adfbc7551b1a78` | `085126933b9cc013f159d76ba7010f9d11acaf9252704554eabea6f8923f0e12` |

### Run-level files and K = 10

| Addendum | `<run>/_run/` copied | `_k_lock.json` | Job records |
|---|---|---|---|
| 1 | `_access_log.jsonl`, `_k_lock.json`, `refusals.tar`, `logs.tar`, `server_spans.tar`, `remote.tar` | `K: 10`, `K_row: null`, `utc 2026-12-01T19:07:49Z`, sha256 `35b14a05817bda7df425bca3faf11d8d00a0e5b313c9a5396bf481a0168b7932` | 7/7 `K: 10`, `engine_rc 0`, no STOP |
| 2 | `logs.tar`, `server_spans.tar` | absent (stopped in `campaigns-wave1` before the audit phase) | 1/1 `K: 10`, `engine_rc 0`, `stop_class: timing` |
| 3 | `_access_log.jsonl`, `_k_lock.json`, `logs.tar`, `server_spans.tar`, `remote.tar` | `K: 10`, `K_row: null`, `utc 2026-12-03T05:07:18Z`, sha256 `cec3430f63e7597c7106fbd0268c859bc24a4702e267f1e7095735c24a291f40` | 4/4 `K: 10`, `engine_rc 0`, no STOP |
| 4 | `logs.tar`, `server_spans.tar` | absent (stopped in `campaigns-wave1` before the audit phase) | 1/1 `K: 10`, `engine_rc 0`, `stop_class: timing` |

The run seal copies only files that exist in the working run root. Addenda 2 and 4 have no
`_access_log.jsonl`, `_k_lock.json`, `_refusals/` or `_remote/` because their only attempt stopped
during `campaigns-wave1`; their sealed `job_record.json` carries `K: 10` (the diagnostics files have no
`K` field). The
node receipts were already recorded by the T1 release-input ledgers; this record re-verified each
one before sealing.

### Server spans and remote claims

| Addendum | Server receipt(s) | pid | started → stopped | span (s) | `closed` |
|---|---|---|---|---|---|
| 1 | `server-1`, `server-2` | 3511764, 3589077 | `2026-12-01T17:51:57Z`→`2026-12-02T01:26:15Z`; `2026-12-02T08:19:17Z`→`2026-12-03T02:47:43Z` | 27,258.0; 66,506.0 | false |
| 2 | `server-1` | 3687147 | `2026-12-03T02:49:49Z`→`2026-12-03T04:18:14Z` | 5,305.0 | false |
| 3 | `server-1`, `server-2` | 3697491, 3711013 | `2026-12-03T04:22:04Z`→`2026-12-03T05:05:30Z`; `2026-12-03T06:28:02Z`→`2026-12-03T07:57:07Z` | 2,606.0; 5,345.0 | false |
| 4 | `server-1` | 3736340 | `2026-12-03T10:55:34Z`→`2026-12-03T16:24:56Z` | 19,762.0 | false |

All six spans have a registered `stopped_utc` and a positive `span_seconds` and were sealed by
`g5_seal` on TASL-7; the run seals tar them as `server_spans.tar`. `closed: false` is the normal
clean-SIGINT path, as the independent addendum-4 review recorded; `closed: true` would mean the
`close-server` recovery path after a crash. The six proposer spans total 126,782.0 s = 35.2172 h
(reporting only; not worker GPU-hours). No run has an open TASL-7 claim: `_remote/claims` is empty
in all four run roots, and `check_remote_final` returned `None`, so no `final.json` registration is
required.

### Cumulative G.5 meter

The G.5 worker GPU-hour meter is unchanged by a run seal. The last published cumulative value is
`351,568.2 + 19,527.8 = 371,096.0` worker GPU-s = `103.0822` GPU-h = `24.25 %` of the 425 GPU-h
reporting threshold (addendum-4 record). No GPU-hour threshold is reached here.

## Method and commands

Each addendum was sealed from its own launch checkout on TASL-2 with the reviewed G.5 code and the
`torch312` interpreter:

```sh
cd /home/dowling/r1_tracks/t1_tasl/paper_g5_add<N>_20261201/sweep2/t1_tasl
/home/dowling/r1_tracks/t1_tasl/envs/torch312/bin/python g5_tasl.py seal-run <addendum spec>.json
```

- **Pre-check first (read-only):** `precheck.py` loaded the bound spec (`g5_addendum.bind`, which
  re-reads the published note and base records from `origin/main`), refused an existing
  `_run`/`_run.partial`, verified the sealed node receipt, and ran `check_seal_mode` and
  `check_remote_final`. All four passed before anything was staged; the pre-check JSONs are in this
  package. These are **pre-seal snapshots** (`run_seal_exists: false`); re-running
  `precheck.py` after the seals is expected to refuse with "a run seal or partial already exists",
  which is the guard working, not a mismatch.
- **Seal:** `g5_seal.seal_run` verified every node seal against its receipt and the addendum binding
  (spec and note digests), then staged `_run.partial`, wrote `SEAL_RECEIPT.json`, and renamed it to
  `_run`. The seal is append-only: it copied run-level metadata from the working run root and did
  not modify the node seals, attempt seals or payloads.
- **Post-check (read-only):** `verify_seals.py` re-ran `verify_sealed` on the node and run receipts
  and reported the receipt digests; `collect_run_final.py` re-read the run-level metadata and job
  records. Their JSON outputs are in this package.
- **No payload opened.** The collectors read `SEAL_RECEIPT.json`, `job_record.json` metadata,
  `_k_lock.json`, `_access_log.jsonl` bytes (hashed, not parsed for values), `_server_spans/*.json`
  and the `_remote` claim filenames only. No `out.tar`, campaign ledger, audit row, label or
  evaluation value was opened.

## Review

Independent review is on the separate branch `compute-20261203-07-addenda-run-final-review`
(verdict and review sha256 reported with the final tip on `coord/compute`). This record is written
by the agent that ran the seals; the reviewer did not.

## Tests

No `r1/` code changed. The only committed code is three read-only collectors
(`precheck.py`, `verify_seals.py`, `collect_run_final.py`), each re-run on TASL-2 against the live
sealed tree. The evidence check is the in-place `verify_sealed` re-verification of eight receipts
(four node, four run) and the reproduction of the committed JSON, not an `r1/tests` change.

## What this closes and what it does not

- **Closes** the checklist's "Four addendum run receipt digests" part of the run-seal row, with
  K = 10 evidence, server spans and settled remote claims. Checklist row: "Run seals, K lock and
  proposer/remote final".
- **Does not supply** the addendum `_run` seals for any run that is not addendum 1–4; it does not
  touch the main run's `_run` seal (`c3_t1_labels_20261128/_run`, already sealed 1 Dec 22:53Z).
- **Does not supply** P11 C15 assembly/release coverage, the frozen tails amendment
  (`R1-G5-TAILS-PREREG-AMEND`), the exact-package review or the `R1-T1-LABELS-UNSEAL` row. Those
  remain the T1 release steps and are not implied by this seal.
- It does not choose any STOP disposition. Addendum 2 (`mlgym_metamaze`) is excluded by
  `R1-G5-METAMAZE-EXCLUDED`; addendum 3 (`gc7rc_etth1`) is excluded by its G5-DIV A node STOP;
  addendum 4 (`gc7rc_forestcover`) has a timing STOP with the author's A/B/C open (A recommended).

## Queue and next

| Item | State | Owner / dependency |
|---|---|---|
| Four addendum run-final seals | **done in this unit** (0/4 → 4/4 `_run` seals) | Compute |
| P11 C15 final-roster assembly/release coverage | **blocked**: needs an authorized synthetic or label-free rehearsal; the existing authority does not establish one | Compute / coordinator + author disposition |
| Frozen tails amendment, exact-package review, `R1-T1-LABELS-UNSEAL` | blocked on the above | Local / coordinator / author |
| P.4 phase 2, A3/A5, arms freeze, D.3b | blocked on the T1 release or arms freeze | Compute / Local |
| Forest Cover A/B/C | **decision needed** (A recommended) | author / coordinator |
| Pool watch (`cluster/20261126-03`) | recurring, read-only | Compute |

No new Compute card was published after `compute/20261203-03`; the queue was fetched again before
this record. The next runnable Compute item is the P11 C15 assembly/release coverage, which is
blocked on the rehearsal authority described in the checklist. The pool watch was run read-only
this round (hosts and pool state are in the round report on `coord/compute`).

## Decided alone

- Treated the four addendum run-level seals as a T1 release input under the standing
  `compute/20261202-03` card and the merged checklist row, because no new Compute card existed and
  the checklist names Compute as the supplier. This is the same framing the addendum-4 ledger used.
- Ran `seal-run` rather than only reporting 0/4: the run-level seal is the signed G.5 procedure's
  final step, the addenda are ended, every node is sealed and the pre-check passed. This is a
  first-time seal, not a re-seal; no existing receipt was rewritten.
- Recorded `closed: false` as the normal clean-SIGINT path (not as an open span), following the
  addendum-4 review's reading of `g5_seal.close_server`.
- Did not run `assemble`, `release`, any label read, or any P11 rehearsal; those need their own
  authority.
