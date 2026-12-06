# P.4 phase 2 — final Ada label-free preflight and post-`neg_inf` guard matrix (`compute/20261206-10`)

**for: coordinator**

**Task ID.** `compute/20261206-10` — P.4 phase 2 (A5) Ada label-free metadata preflight
(card `origin/coord/coordinator:tasks/compute/20261206-10-p4-phase2-ada-preflight.md`).
**Base SHA.** `origin/main` `5f69f8fc2a9bff5be72bddfc3577c44440f563b5`; queue
`origin/coord/coordinator` `321393d888941983c9a5221f6c7e12d23a8870c0`. **Label.** `ENGINEERING_ONLY`.

## Result (five lines)

- **PASS.** The bound final Ada preflight ran at code `a951e25c430c5626786829f87417dbf76c32fe60` with
  `DATA_SPEC.json` `a978eb5efeb3e432b2ab1885f558cc26d1a90f95d385a6308fdf42d49c8f1cfb`: exit 0, empty
  stderr, `opened_label_files: 0`, exact `paper_commit` and `spec_sha256`, all three receipt probes,
  `t1_release_published = true` and `t1_release_committed = true`.
- **Guard after `neg_inf` integration PASS, 14/14** on the same code, wall 46.8 s: one published-origin
  accept, additions-only PLAN append accept, metadata-only synthetic probe accept, and eleven refusals
  (changed pinned PLAN line, classification, freeze, split, source label tree entry, failed fetch,
  checkout mismatch, changed receipt bytes, wrong stage, wrong outputs, evidence before the signed
  launch row). At run time every refusal reason was asserted except `evidence_unsigned_launch`, whose
  reason is in the captured stderr; the committed driver now asserts that needle too (m2, Addendum;
  the matrix was not rerun).
- **Capacity.** Combined serialised prompt is bounded at `MAX_TOKENS = 1024` less
  `FRAMING_RESERVE = 128`, i.e. 896 prompt tokens per example under every pool tokenizer. The phase-1
  timing record measured on this card gives 1.164/1.172 s per step (0.8B) and 5.584/5.801 s (4B) with
  24,135/25,374 MiB allocated (0.8B) and 12,384/14,428 MiB (4B); all four arms fit the 48 GB card.
- **No label, partition, evaluation file, model or tokenizer was opened.** The capture card was empty
  at start and end (5 MiB context, no compute process); the lease was held for the whole pass.
- **Independent review pending.** This record, the final receipt and the 14-case matrix are the
  evidence the phase-2 authorization's `phase2_second_guard_preflight_sha256` will bind.

## Final preflight (job `p4p2-final-preflight-20261206`)

Host `ucrtasl` (Ada), account `zli538`, card 2 `GPU-f439cca8-bd1d-d5c6-d15e-bbfbc02c8154`
(RTX 6000 Ada 48 GB), runtime `/data1/zli538/paperb_p4_20261127/venv/bin/python` Python 3.12.10.
The run used a clean checkout of `a951e25c` in `/data1/zli538/paperb_p4_phase2_20261206/paper`;
published main at the call was `5f69f8fc2`.

| Field | Value |
|---|---|
| `schema` | `trackp_p4_phase2_guard_preflight/v1` |
| `paper_commit` | `a951e25c430c5626786829f87417dbf76c32fe60` |
| `spec_sha256` | `a978eb5efeb3e432b2ab1885f558cc26d1a90f95d385a6308fdf42d49c8f1cfb` |
| `published_main` | `5f69f8fc2a9bff5be72bddfc3577c44440f563b5` |
| `tracking_main` | `282b85745cf33c79e43d7fd505de0ec7ae799535` |
| `pinned_plan_sha256` / `published_plan_sha256` | `882fda6798af8176f538f68554d29b0144d6a8525b6d090b86eae56749cd2fae` / same |
| `opened_label_files` | `0` (a literal emitted by `preflight()`, not a counter; the label-free claim rests on the code path and the staged inputs, see Addendum m1) |
| `t1_release_published` / `t1_release_committed` | `true` / `true` |
| receipt probes `sweep1`,`sweep2`,`g5` | `f06e37a9…`/`6a6327a3…`, `de95b218…`/`7487b627…`, `aa65bceb…`/`08db6e05…` |
| tail amendment `edcd696a2f170f8859b62b89e492a527bda2520824bd4e071587056dfb57fd1d` | present in `protected_sha256` |

`final-preflight.json` sha256 `b0e87eb7904f314281233be878f2a1ec242e8148d4ac14be8f453f69d18075df`;
`final-preflight.stderr` 0 bytes; `status.txt` `EXIT=0`. The session exited after completion; the
20-minute CLI limit ended the prior round before its `submitted` event, and the job was reconciled
from the live run directory, not resubmitted.

## Guard matrix after `neg_inf` integration (job `p4p2-final-guard-20261206`)

Driver: a copy of the accepted early-pass driver
(`docs/r1/reports/p4_p2_labelfree_20261130/preflight.py`) with the pre-release-only case replaced by
`evidence_unsigned_launch` and the task id changed; the matrix cases and fixtures are otherwise
unchanged. It ran on the same code and card under `gpu2.lock`, in a fresh capture directory.

| Case | rc | Observed diagnostic |
|---|---:|---|
| `published_origin` | 0 | published = tracking = `5f69f8fc2`; receipt complete |
| `plan_append` | 0 | published `e6526398e`, tracking stays `a951e25c`; pinned PLAN unchanged |
| `plan_changed` | 2 | `removed or changed a pinned P.4 PLAN line: docs/r1/PLAN.md` |
| `classification_changed` | 2 | `differs from evidence authority: results/r1/evidence/C3_sweep_classification_20261028.json` |
| `freeze_changed` | 2 | `differs from evidence authority: docs/r1/authorizations/C3_SWEEP1_LABEL_FREEZE_20261124.md` |
| `split_changed` | 2 | `differs from evidence authority: r1/c3/splits/c3_p3_split_v2.json` |
| `source_label_changed` | 2 | `P.4 source label block differs from the signed freeze in the checkout or published main` |
| `unreachable_origin` | 2 | `P.4 could not fetch published origin/main` |
| `checkout_mismatch` | 2 | `phase-2 checkout differs from the pinned commit` |
| `synthetic_receipts` | 0 | probes `g5`,`sweep1`,`sweep2`; `opened_label_files: 0`; partition bodies absent |
| `receipt_bytes_changed` | 2 | `sweep1: altered or out-of-scope train/dev receipt` |
| `receipt_wrong_stage` | 2 | `g5: altered or out-of-scope train/dev receipt` |
| `receipt_wrong_outputs` | 2 | `g5: altered or out-of-scope train/dev receipt` |
| `evidence_unsigned_launch` | 2 | `exact signed P.4 phase-2 launch row is missing`; output not created |

`RESULT PASS cases=14 receipt=e2c5fd4c5c4d945b3232910e62360a77588e341100723dbbb80d477a42dd697b
wall=46.8s`. The evidence refusal is the expected post-release behavior: T1 is now published, and the
next gate is the unsigned phase-2 launch row. No output was created.

## Capacity (existing metadata, no data read)

- **Combined prompt/token bound.** `r1/c3/train/types.py` `MAX_TOKENS = 1024` and
  `r1/c3/train/serialize.py` `FRAMING_RESERVE = 128` bound every serialised prompt to 896 tokens under
  every tokenizer in the pool. The frozen T1 prompt path (`R1-T1-A5-DECISIONS`) uses the same bound;
  the longest recorded synthetic T1 prompt was 3,287 characters before the token check and drops
  history first. Exact per-row token counts are emitted by the data build, not by this metadata-only
  pass.
- **Fit capacity.** Phase-1 timing on the same card and runtime: mean step 1.1640 / 1.1718 s
  (`kev-0.8b` / `qwen3.5-0.8b-base`) and 5.5843 / 5.8007 s (`kev-4b` / `qwen3.5-4b-base`). At the
  grid's 605 pooled steps that is about 704-709 s and 3,378-3,510 s of training per full fit.
- **Memory capacity.** Phase-1 peaks: 24,134.96 / 25,374.28 MiB allocated and 24,432 / 25,764 MiB
  reserved for the 0.8B bases; 12,383.99 / 14,428.19 MiB allocated and 12,626 / 15,450 MiB reserved
  for the 4B bases (checkpointing on). Sampler device peaks were 25,939 / 27,271 / 14,135 / 16,959
  MiB. All fit one 48 GB card; the combined path adds rows, not sequence length, so these bounds hold.
  Source: `docs/r1/reports/trackp_p4_p5_timing_20261128/P4_P5_TIMING_20261128.md`, sha256
  `24e0d7137ec29421966d70541e0448e96e6d269287d3ac1baf1f91d634e86bbc`.

## Tests and checks

- `final-preflight.json` parses; `stderr` empty; `status.txt` `EXIT=0`.
- `cd captures/final-guard-20261206 && sha256sum -c SHA256SUMS.txt`: **70/70 OK**.
- The guard driver's own verdict re-checks every case rc and the refused-case set; it exited 0.
- The card and runbook require no new production code in this pass, so no `r1/tests` change is
  introduced. The phase-2 caller, spec and protected files are byte-identical to published main.

## Required hashes

| Artefact | sha256 |
|---|---|
| `captures/final-preflight.json` | `b0e87eb7904f314281233be878f2a1ec242e8148d4ac14be8f453f69d18075df` |
| guard `preflight_record.json` | `700a8de2e861355f95b6868cabe9ee3fc7bc28df194c3362ab3583c1db92f054` |
| guard `SHA256SUMS.txt` (70 files) | `c2106d535aa8bcb7a557489f856a35a59614bc4f8ffbe3ed5772e57205f1ae1f` |
| guard `host_receipt.json` | `6a71e759f9a199ac41a35ab43f26061bc3d49da65fa34774dc6fb47b0de45061` |
| guard `real_preflight_receipt_sha256` | `e2c5fd4c5c4d945b3232910e62360a77588e341100723dbbb80d477a42dd697b` |
| `DATA_SPEC.json` (published) | `a978eb5efeb3e432b2ab1885f558cc26d1a90f95d385a6308fdf42d49c8f1cfb` |
| phase-1 timing record | `24e0d7137ec29421966d70541e0448e96e6d269287d3ac1baf1f91d634e86bbc` |

## Decided alone

Took empty card 2 under `gpu2.lock` (CPUs 0-7, no overlap with the Exp 3 servers on cards 5/6 and
pilot on 7); reran the guard matrix after `neg_inf` integration with the pre-release-only case adapted
to the released-T1 state; used existing measured phase-1 timing for the capacity bounds rather than a
new synthetic model probe, because the card allows existing metadata and no training was authorized.

## What happens next

1. Independent Tier-E review of this record, the final receipt and the 14-case matrix.
2. On acceptance, the coordinator records `phase2_second_guard_preflight_sha256 =
   b0e87eb7904f314281233be878f2a1ec242e8148d4ac14be8f453f69d18075df` in the phase-2
   authorization. Cite the guard matrix only in prose (`captures/final-guard-20261206/preflight_record.json`
   `700a8de2…` or `SHA256SUMS.txt` `c2106d53…`); the guard receipt `e2c5fd4c…` must not replace this value
   or be added as a second receipt key. Then bring the priced stage note to the author.
3. No formal data build or training is authorized by this record.

## Attempt history

| Attempt | Job | Outcome |
|---|---|---|
| final preflight | `p4p2-final-preflight-20261206` | PASS, exit 0, 18:01-18:03Z; prior round ended at the 20-minute CLI limit before recording `submitted` |
| guard matrix | `p4p2-final-guard-20261206` | PASS 14/14, exit 0, 46.8 s, 18:09-18:11Z |

## Addendum (post-review m1–m3; evidence only, no rerun)

The independent review (`docs/r1/reviews/P4_PHASE2_FINAL_PREFLIGHT_REVIEW_20261206.md`,
ACCEPTED WITH MINORS @ `71fd1f1a`) asked for three closings. This addendum supplies them;
the bound receipt `b0e87eb7…` and the 14-case matrix result are unchanged.

### m1 — the bound run's own execution evidence (committed)

The final-preflight session exited after completion, so the shell wrapper was not retained.
The command below is reconstructed from `guard_driver.py` `Preflight.preflight_cmd()` and
is consistent with the captured stdout JSON (`b0e87eb7…`), the 0-byte stderr and
`status.txt` `EXIT=0`; it is labelled reconstructed, not asserted byte-for-byte.

| Evidence | Committed at | Size | SHA-256 |
|---|---|---:|---|
| `final-preflight.stderr` | `captures/final-20261206/final-preflight.stderr` | 0 B | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `status.txt` | `captures/final-20261206/status.txt` | 7 B | `418a5c17f33c70e99b0cc0a07fce69191489cfedc94164bfa903785777c5bd4b` |
| reconstructed command | `captures/final-20261206/COMMAND.txt` | — | `2b9274d8c83736f3bca77aac85464fcd496c4cbee762ba3ef5e0c8c6b82a11f0` |
| staging listing (names and sizes only) | `captures/final-20261206/staged-inputs.txt` | 164 B | `9f05def3d1f804e1f1b5a590ad07ef8da4e40ea744ada8df2c9abb35bf91c0b9` |
| Ada paths of the spec, receipt, checkout, runtime, harness, lock and guard | `captures/final-20261206/PATHS.txt` | — | `46240cdb86e31fdfd016dad7ad386105d3d664f08c07b6b0b01da2fcea7b2030` |

The staging area held only the three `traindev/RECEIPT.json` files (6,532 / 2,684 / 2,720
bytes) — no partition body. `opened_label_files: 0` is a literal emitted by
`preflight()`, not a counter; the label-free claim rests on the reviewed code path (which
opens only specs, the three receipt metadata files, git objects of the 12 authorities,
PLAN and `gate.py`) and on this staging listing, not on that field.

### m2 — `evidence_unsigned_launch` now asserts its reason (record only, not rerun)

The run used driver `guard_driver.used.py` (`91bf3cb6…`), preserved byte-identical. The
committed `guard_driver.py` (`68a09e0a…`) differs only by: the task id/docstring header,
`preflight_final.py` in the usage line, the needle
`exact signed P.4 phase-2 launch row is missing` for `evidence_unsigned_launch`, and the
stale "before the T1 refusal" comment. The captured stderr already contains exactly that
reason; the matrix was **not** rerun (record-only closing, no new evidence claim), so the
14-case result continues to rest on the run-time driver and its captures.

### m3 — driver and guard-matrix citations

| Object | SHA-256 |
|---|---|
| exact run driver, preserved as `guard_driver.used.py` | `91bf3cb6d3eedd53cb5fb62f0443bc41649cffd6a11b00330038cae69ff9883a` |
| committed driver with the m2 needle | `68a09e0ae73bfeb861d44d96addf4088d7ccf967a0f9d46b6642ae97f23ab6bc` |
| guard `preflight_record.json` | `700a8de2e861355f95b6868cabe9ee3fc7bc28df194c3362ab3583c1db92f054` |
| guard `SHA256SUMS.txt` (70 files, 70/70 OK) | `c2106d535aa8bcb7a557489f856a35a59614bc4f8ffbe3ed5772e57205f1ae1f` |

The record manifest was regenerated after these additions; it covers every committed file
except itself. The guard capture seal `SHA256SUMS.txt` is untouched at 70/70.
