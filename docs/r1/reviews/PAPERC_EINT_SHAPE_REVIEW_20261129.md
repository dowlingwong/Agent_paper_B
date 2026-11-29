# Independent tier-E review of the E-INT short shape measurement record

**Verdict: ACCEPTED WITH MINORS.** Task `compute/20261129-19` under
R1-PAPERC-EINT-DESIGN-CHECK (2). Reviewed record
`docs/r1/reports/paperc_eint_shape_20261129/` at record sha256
`ccbd1417453e6a1cd26c2f0ea57abd4ff312b1ca147beb1d8a46de26d5e3de7a` (`RECORD.md`); component
hashes `SELECTION.json` `527b298acfc760ea1d5e639e42172ccf064615f132ad09231403b44275c94694`
and `CONFIRMATION.json` `168a759177a44388ec0f52de27510f90b1805d7956dd40903c790ba3f40eb990`.
Design brief `41e6b39f6151ee4133c7155d3a5fa07b87d0f2e4e53529d8446b2b9018672925`; code
`517e1ebf9f8c270577cd9193ad52b7d4bb4289a0` (ACCEPTED WITH MINORS). Base
`origin/main` `8e47fd68d4cb99807f778fd4cb8c2994b5107514`.

## Scope and method

Read the full record: `RECORD.md`, `SELECTION.json`, `CONFIRMATION.json`, `BRIEF.md`,
`eint_stage_18cd4105.sh`, the staging receipt/freeze, and all 20 `result.json` files (16 sweep +
4 confirmations). Re-ran the seals, recomputed the selection arithmetic independently from the raw
peaks, cross-checked every receipt against `SELECTION.json`, `CONFIRMATION.json` and the RECORD
tables, re-ran the code tests and syntax checks, and verified the staging receipt against its
published counterpart. No GPU work was run.

## Verified

1. **All 20 receipts.** Every sweep and confirmation receipt is `status=complete` with the expected
   `context`, `packed` and `repeat`; 2 × 8,192 training targets (16,384) and `max_rows=4` per update;
   16 sweep receipts use the 18 GiB cap (`19,327,352,832` B), 4 confirmations the selected
   `2,348,810,240` B. Whole-process reserved peaks equal `max(init, update 1, update 2)` in all 20.
   Every receipt carries `paper_commit=18cd4105`, driver `2f99d330…`, brief `41e6b39f…`, staging
   `8979a730…`, `python_sha256=8a652c48…`, env freeze `796189c0…`, torch `2.6.0+cu124`, CUDA
   `12.4`, data manifest `ab7186d2…`, seed `61005`, the seeded initial-weights digest
   `ba04806d…`, validation-target digest `64dc14a0…`, and the same GPU UUID
   `GPU-f439cca8-bd1d-d5c6-d15e-bbfbc02c8154`. The target digests are
   `94fbf4a67e26…` (update 1) and `8e39a9dc…` (update 2) in all 20 receipts. Repeats agree exactly
   on peaks, update peaks and digests; every sweep peak is below 18 GiB; no OOM, no
   `MEASUREMENT_STOP.txt`, all 20 exit codes 0, and every attempt's `foreign-before.txt`/`after.txt`
   is empty. No inconsistent peak was found. The RECORD sweep/confirmation tables, the
   `SELECTION.json` receipt summaries and the `CONFIRMATION.json` `sweep_cells`/`cells` all match the
   raw `result.json` values (result sha256 prefixes in the RECORD tables also match).
2. **Selection arithmetic (differential-first, accepted).** Baseline peaks
   `648,019,968; 648,019,968`. At 2048, packed = unpacked = `3,296,722,944`; the lowest 64 MiB
   multiple at least 64 MiB above max(baselines, packed-B) is `3,422,552,064` B, not at least 64 MiB
   below the smaller unpacked-B peak, so **no separation**. At 1536, packed `2,260,729,856`,
   unpacked `2,468,347,904`; cap `2,348,810,240` B (2240 MiB) is at least 64 MiB below the smaller
   unpacked peak and at least 64 MiB above max(baselines, packed-B), so **separates**, and the
   selected B context is **1536**. At 1024, packed `1,440,743,424`, unpacked `1,451,229,184`; cap
   `1,543,503,872` B, no separation. The near-cap fallback is
   `ceil64(1.05 × 2,468,347,904) = 2,617,245,696` B (2496 MiB); its fit and 90 % conditions hold, but
   it was **not used** because a context separated. `common_cap_bytes = 2,348,810,240`,
   `common_cap_basis = "differential cap below the smaller unpacked-B peak"`. The RECORD, SELECTION
   and CONFIRMATION agree on these values.
3. **Equal-feasibility finding.** `confirm-B` completed at `2,317,352,960` B, `31,457,280` B (30 MiB)
   below the `2,348,810,240` B cap; `confirm-A+B` completed at `2,260,729,856` B. All four
   confirmations completed (`CONFIRMATION_COMPLETE.txt`: `four confirmations attempted; oom=0`;
   `oom-cases.txt` empty; `CONFIRMATION.json` `all_four_complete=true`,
   `differential_criterion_held=false`, `near_cap_run=false`). The differential prediction (unpacked
   B above the cap, packed A+B below) did not hold; the record correctly reports this as the brief's
   equal-feasibility limitation, not a STOP, with no demonstrated packing-dependent feasibility
   boundary. No near-cap census, no validation-loss evaluation and no four-cell/census outcome is
   claimed.
4. **Binding and seals.** `stage-20261129-d/binding-receipt.json` sha256 `8979a730…` is
   byte-identical to the published `stage-20261129-a` receipt (`cmp` PASS), as is its
   `env-freeze.txt`; `eint_stage_18cd4105.sh` is the staging block with the commit check adapted to
   `18cd4105`. The brief is `41e6b39f…`, the driver `2f99d330…` (matches the reviewed code).
   `shasum -a 256 -c SHA256SUMS` returns rc 0 in all three phase directories: sweep **278 OK /
   0 FAILED**, confirmations **75 OK / 0 FAILED**, staging **2 OK / 0 FAILED**; all 20 attempt
   directories carry their own `SHA256SUMS`. The sweep update-1 digest `94fbf4a6…` matches the
   published smoke's update-1 digest.
5. **Code and tests.** `PYTHONPATH=paperC/src ../../.venv/bin/python -m pytest -q
   paperC/tests/test_eint_shape.py paperC/tests/test_eint_shape_launcher.py` → **14 passed** (4.5 s).
   `bash -n paperC/scripts/eint_shape_run.sh` and `python3 -m py_compile` on the probe/selector pass;
   `git diff --check` is clean.

## Blocking findings

None. The record's data, selection arithmetic, equal-feasibility interpretation, binding, seals and
tests are consistent.

## Non-blocking minors

1. **Validation wording.** `RECORD.md:17` (“no validation stream was run”) and `:164` (“no validation
   read”) conflict with `RECORD.md:30` (“Validation targets … recomputed by every attempt”) and with
   the probe: the validation stream is read to recompute the 65,536-target staging digest (the
   `validation_target_sha256` in every receipt), but no validation loss/evaluation is run. Reword to
   “no validation loss/evaluation was run; the validation target digest was recomputed for the
   staging check.”
2. **Wall totals.** `RECORD.md:67` gives `72.0497` s and `:99-100` `16.7479` s, the sums of the
   4-decimal per-cell walls (the `CONFIRMATION.json` totals are the same); the unrounded
   `result.json` sums are `72.049788` s and `16.747980` s (72.0498/16.7480 at 4 dp). This is a
   0.0001 s rounding artifact, not a measurement difference.
3. **GPU total.** `RECORD.md:32` gives `total 50,786,009,088` bytes (torch `memory_total_bytes`)
   while `gpu.txt` records `49140 MiB` (nvidia-smi); the two sensors differ and the RECORD does not
   distinguish them. Add both or state which is which.
4. **External card claim.** `RECORD.md:131-132` (“D.3a stayed on card 7 and P.4 was idle
   throughout”) is a record assertion; the sealed receipts evidence only the card 2 lease, UUID,
   driver and empty-card checks. The coordinator can cross-check the D.3a ledger separately.
5. **Old spec artifact.** `RECORD.md:37` notes the old spec's `model.source_sha256` (`ea55dae9…`)
   still names `fc4a504d`. The measurement binds `18cd4105` through the `result.json`
   `paper_commit`/`source_sha256` (`f244f690…`/`621fe4c3…`), the driver/brief/binding hashes and the
   byte-identical staging receipt; optionally add the measured `source_sha256` values to the
   Bindings table so the note is self-contained.
6. **Publication state.** The record directory and this review file are untracked in the worktree at
   review time; the RECORD says “No `main` push: publication belongs to the coordinator.” They must
   be committed/published by the coordinator; this is a publication step, not a record defect.

## Record hashes reviewed

| Item | sha256 |
|---|---|
| `RECORD.md` | `ccbd1417453e6a1cd26c2f0ea57abd4ff312b1ca147beb1d8a46de26d5e3de7a` |
| `SELECTION.json` | `527b298acfc760ea1d5e639e42172ccf064615f132ad09231403b44275c94694` |
| `CONFIRMATION.json` | `168a759177a44388ec0f52de27510f90b1805d7956dd40903c790ba3f40eb990` |
| `stage-20261129-d/binding-receipt.json` | `8979a730636a5b638e24fa576eac9917c382b94b06a1f06da48112fd0197f6dc` |
| `BRIEF.md` | `41e6b39f6151ee4133c7155d3a5fa07b87d0f2e4e53529d8446b2b9018672925` |
| driver (`eint_shape_probe.py`) | `2f99d33075edff3e78bdf1dcb56741dd85df5c00cdd69b35227e86b0ead40ad1` |

The reviewed record is accepted with the wordings above; no measurement, peak or digest is
contradicted by the raw receipts.
