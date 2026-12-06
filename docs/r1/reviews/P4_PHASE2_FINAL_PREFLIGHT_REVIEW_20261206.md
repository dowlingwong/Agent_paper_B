# Independent tier-E review: P.4 phase 2 (A5) final Ada label-free preflight and post-`neg_inf` guard matrix

**Candidate.** Branch `compute-20261206-10-p4p2-final-preflight`, tip
`71fd1f1a800cfd8938447bdd60ad3555a81346ea` (parent `b3b9b610`), record
`docs/r1/reports/p4_phase2_final_preflight_20261206/`. Card
`origin/coord/coordinator:tasks/compute/20261206-10-p4-phase2-ada-preflight.md`. Base `origin/main`
`5f69f8fc2a9bff5be72bddfc3577c44440f563b5`; `origin/main` had not moved when this review was written.
**Method.** Fresh scratch clone, committed bytes only. I had no host access and opened no sealed payload or credential.
I did not re-run anything on Ada. Every check below uses the committed captures, the code at `a951e25c` and
published main.

## Verdict summary

The bound receipt `captures/final-preflight.json` is genuine for the intended caller and spec. It recomputes to
`b0e87eb7904f314281233be878f2a1ec242e8148d4ac14be8f453f69d18075df`. Each field that `_authorize` will later compare
matches published main. The 14-case matrix exercises the claimed accept and refuse paths on `a951e25c`. One case,
`evidence_unsigned_launch`, has its refusal reason checked only by the captured stderr. The driver itself does not
assert the reason. The capacity numbers match the phase-1 timing record and the priced roster. Both manifests verify,
and every listed file is committed. The remaining issues are evidence gaps and wording problems in the record. None of
them changes the receipt or the matrix outcome.

## Checks

### (1) Code pin, spec bytes, label-free, T1 flags, tail amendment

- **Code.** `a951e25c430c5626786829f87417dbf76c32fe60` is the intended pin. It is the `paper_commit` in the published
  `DATA_SPEC.json`, the proposed pin in `GRID_AND_PREFLIGHT.md`, the `paper_commit` of the unsigned stage note, and the
  base the desk-package review accepted at `0eee591c`. It is an ancestor of `origin/main`.
  `git diff --name-only a951e25c origin/main -- r1/` lists only `r1/scripts/qwen4_cifar_pilot.py` and
  `r1/tests/test_qwen4_cifar_pilot.py`. Neither is imported by `r1.c3.train.p4_phase2`. No later main commit touched
  `r1/c3/**` (including `types.py` and `serialize.py`), `docs/r1/PLAN.md` or any of the 12 protected authority paths.
  The neg_inf integration (`90de4f8e`, `0d9d07c6`, `7adb9b4b`) lies between the early guard code `957f4fe7` and
  `a951e25c`. It changes only `dataset.decode_g5_proposal` and the G.5 decode in `_table_and_receipt`, which is the
  data-build path. It does not touch the preflight or authority path.
- **Receipt self-evidence.** `preflight()` emits `paper_commit` from `git rev-parse HEAD`. `_authority` refuses a
  tracked-dirty checkout or a HEAD different from the spec pin. `spec_sha256` is the SHA-256 of the bytes actually read
  by `_json`. The receipt therefore shows that the call ran on a clean `a951e25c` checkout with spec bytes
  `a978eb5e…`, and that value equals `shasum` of the published `DATA_SPEC.json`.
- **Published authority.** I recomputed all 12 `protected_sha256` values against `a951e25c`, `5f69f8fc2` and
  `origin/main`, and all match. `pinned_plan_sha256 = published_plan_sha256 = 882fda67…` matches PLAN at all three.
  `source_label_tree_entry` matches `git ls-tree` (blob `8f517f7a`). The tail amendment `edcd696a…` is present in
  `protected_sha256` and equals the committed file. The guard's real receipt (`e2c5fd4c…`) has the same
  `protected_sha256`, plan hashes and `published_main`. Only `spec_sha256`, the probes and `tracking_main` differ.
- **T1 flags.** PLAN at `a951e25c` (and therefore at published main, given identical PLAN bytes) carries the
  `R1-T1-LABELS-UNSEAL` author row (line 1869). `t1_release_published`/`committed = true` is consistent.
- **Receipt probes.** `sweep1` `f06e37a9…` and `sweep2` `de95b218…` equal the SHA-256 of the committed
  `docs/r1/reports/release_20261122/RECEIPT_sweep1_traindev.json` and `RECEIPT_sweep2_traindev_v2.json`. Their
  partition digests `6a6327a3…` and `7487b627…` equal those receipts' `outputs`. `g5` `aa65bceb…` / `08db6e05…` equal the
  public `t1_traindev_neg_inf_20261206/summary.json`.
- **Label-free.** The code path shows the run read no labels. The receipt field alone does not show it (see MINOR-1).
  `preflight()` reads only the spec, the three `RECEIPT.json` files (`_receipt` reads `outputs` digests but never opens
  or hashes the partition), git objects of the 12 authorities, PLAN and `gate.py`. It reads the source label block only
  as an `ls-tree` entry. `refuse_sealed` guards every `_json` path.

### (2) Guard matrix after `neg_inf` integration (driver read in full)

Against the accepted early driver `p4_p2_labelfree_20261130/preflight.py`, `guard_driver.py` (sha256 `91bf3cb6…`)
differs in 7 hunks only: the docstring, the task id, and case 6. All 14 `case.json` files equal the `cases` entries in
`preflight_record.json`. All stdout, stderr and receipt hashes recompute. Each real-checkout case ran on `paper_real` at
`a951e25c` with the pinned venv and `-B`.

- **Accepts are not vacuous.** `published_origin` checks schema, label, code, `opened_label_files`, the spec-hash format,
  `published_main` ancestry, non-empty `protected_sha256` and the exact source tree entry. `plan_append` requires
  `published_main == mutant` (`e6526398…`, the isolated origin's appended-PLAN commit), `tracking_main == CODE` and
  differing plan hashes. This shows the fetch really saw the mutated origin. `synthetic_receipts` requires all three
  probes with 64-hex partition digests and checks that no partition body exists on disk.
- **The protected-authority, fetch and checkout refusals are not vacuous.** Each one uses a fresh clone whose isolated
  origin advanced by one mutant commit. The driver checks that the tracking ref did not move before the call. Each
  refusal requires rc 2 and a path-specific substring in the stderr tail. The captured stderr for every case matches the
  asserted reason.
- **The receipt refusals can be attributed by construction.** Each synthetic world differs from the positive world in
  one respect. `receipt_bytes_changed` appends a byte after the spec pins the hash. `receipt_wrong_stage` and
  `receipt_wrong_outputs` re-pin the hash, so only `stage`, or only the extra `outputs` key, can fail. All three share
  the substring `altered or out-of-scope train/dev receipt`, so each is attributable only by this differential
  construction.
- **`evidence_unsigned_launch` has no reason assertion in the driver.** The driver calls `self.expect(got, 2, "")`.
  `expect` skips the substring check when the needle is empty, and the final verdict checks only rc. Any rc-2 STOP would
  have passed. The captured stderr is exactly `STOP: exact signed P.4 phase-2 launch row is missing`. That is the
  correct post-release gate: it comes after `t1_release_published` and the origin check in `_authorize`. The outcome is
  therefore right, but the driver did not check it (MINOR-2).
- **Coverage notes, not defects.** No case targets the tail amendment specifically. A change to it would hit the same
  `_verify_published` loop that the classification, freeze and split cases exercise. The `neg_inf` decode path cannot
  be reached in metadata-only mode. The signed readings amendment `6c7c2156…` is not in `p4_phase2.AUTHORITY` and is not
  compared by `_authorize`, so the stage note binds it in text only (MINOR-5).

### (3) Capacity and price

- `MAX_TOKENS = 1024` (`types.py:28`) and `FRAMING_RESERVE = 128` (`serialize.py:39`) give the 896-token bound.
  `serialize_t1` imports and applies the same bound (`budget = max_tokens - FRAMING_RESERVE`). Both are unchanged since
  `a951e25c`.
- Step times 1.1640, 1.1718, 5.5843 and 5.8007 s, allocated peaks 24,134.96, 25,374.28, 12,383.99 and 14,428.19 MiB,
  reserved peaks 24,432, 25,764, 12,626 and 15,450 MiB, and sampler peaks 25,939, 27,271, 14,135 and 16,959 MiB all
  match `P4_P5_TIMING_20261128.md` (sha256 `24e0d713…` recomputes). The record's 704–709 s and 3,378–3,510 s at 605
  steps also check out.
- Price: steps per fit are `5·ceil(1930/16) = 605` and `5·ceil(1337/16) = 420`. The full grid comes to 35.1319 h, the
  324 folds to 155.4413 h and the 72 learning-curve jobs (80+160+315 steps) to 12.6818 h. The total is 203.2549 h, and
  ×1.25 gives 254.0686 h. That reproduces 203.25 and 254.07. With the 4-decimal measured means instead of the rounded
  rates, the totals would be 203.48 and 254.35 (+0.1 %), which is immaterial.
- The 48 GB fit holds as measured. The worst-case-length claim is an inference (MINOR-4).

### (4) Receipt the note will bind

`phase2_second_guard_preflight_sha256` must be
**`b0e87eb7904f314281233be878f2a1ec242e8148d4ac14be8f453f69d18075df`**, and it recomputes. The value is
unambiguous in the code. `_authorize` compares this one key to the SHA-256 of the file passed as `--preflight-receipt`,
and that file must also carry `spec_sha256 = a978eb5e…`, the three probes, the 12 protected hashes and the pinned PLAN
hash. The guard's `e2c5fd4c…` receipt (empty spec, no probes) would fail that check, so it must not go in this field.
See MINOR-3 on the record's "(and the guard receipt)" wording and on the Ada path.

### (5) Manifests and commit completeness

- `MANIFEST.sha256` verifies **74/74** at the tip. It had 73 entries at `b3b9b610`, and `71fd1f1a` appended
  `guard_driver.py`. `captures/final-guard-20261206/SHA256SUMS.txt` verifies **70/70**. Its own hash `c2106d53…` and
  the `preflight_record.json` (`700a8de2…`) and `host_receipt.json` (`6a71e759…`) hashes match the RECORD.
- `git ls-files` lists 75 paths under the record, which equals the 74 manifest entries plus `MANIFEST.sha256`. There are
  no untracked extras. `git check-ignore --no-index` reports no ignored path, so no force-add was needed.
- The RECORD cites files for the bound run that are not committed: `final-preflight.stderr` and `status.txt`
  (MINOR-1).

## Findings

### BLOCKING

None.

### MAJOR

None.

### MINOR

1. **The bound run's execution evidence is asserted, not committed.** The record states that the final-preflight job
   had exit 0, 0-byte stderr, the pinned Python and runtime SHA, card 2 and the lease. The handoff required these
   ("Report runtime SHA, GPU and lease"). The committed `host_receipt.json` belongs to the guard job, which started at
   18:09:52Z after the final preflight ended at about 18:03Z. Neither `final-preflight.stderr` nor `status.txt` is
   committed, and neither is the exact wrapper or command. The early pass committed `launch_d.sh`. The spec path on Ada
   and the `$CAP` path that holds the bound receipt are not stated either. A complete JSON receipt can only come from
   the success path of `main()`, so rc 0 is effectively implied. Also, `opened_label_files: 0` is a literal constant in
   `preflight()`, not a counter. The label-free claim therefore rests on code inspection (done above), not on that
   field, and the record should say so. There is also no committed listing of the release-root staging area showing
   only the three `RECEIPT.json` files. Fix: commit the 0-byte stderr, `status.txt`, the wrapper or command and a
   staging listing (names and sizes only), and state the Ada paths of `SPEC` and `final-preflight.json`.
2. **`evidence_unsigned_launch` has no reason assertion.** `guard_driver.py` calls `self.expect(got, 2, "")`, so the
   reason check is skipped, and the RECORD's "Every refusal was for its asserted reason" overstates this case. The
   captured stderr shows the correct reason, so the result stands. Before the driver is reused, set the needle to
   `exact signed P.4 phase-2 launch row is missing`. Also fix the stale comment "before the T1 refusal" and the
   docstring header (`compute/20261130-16`, `preflight.py`).
3. **The binding instruction is ambiguous and the receipt's provenance is thin.** RECORD "What happens next" step 2 says
   to record `b0e87eb7…` "(and the guard receipt)" in the authorization. The note's key block has no field for a guard
   receipt. If one is added, the guard receipt must not replace `b0e87eb7…`, and the new key must not collide with an
   existing one, because `_key_block` refuses duplicate keys. Cite the guard matrix (`preflight_record.json`
   `700a8de2…` or `SHA256SUMS.txt` `c2106d53…`) in prose only. Separately, the RECORD does not name `guard_driver.py`
   or its hash, and the run-time `host_receipt.json` does not record the driver's hash. The claim that it is the
   "exact driver used" therefore rests on its consistency with the outputs: the task string, schema, case set and
   messages all match.
4. **The capacity at worst-case length is inferred, not measured.** The phase-1 probe ran sweep-1 v3 prompts on
   synthetic labels. The record gives no token lengths for those prompts. Phase 2 adds sweep-2 and T1 prompts, which
   are bounded by the same 896 tokens but may be longer on average. So "adds rows, not sequence length, so these bounds
   hold" is true of the bound but not shown for step time or peak memory at 896 tokens. The headroom is large: 0.8B at
   25.4 of 48 GB with checkpointing off, and 4B at 14.4 GB. The handoff allows existing metadata, and the grid already
   requires re-estimating from the actual roster. Carry this caveat into the note's price and threshold.
5. **The signed `neg_inf` readings amendment is not protected by the receipt.** `g5_readings_amendment_sha256`
   `6c7c2156…` (it recomputes) appears in the stage note. It is not in `p4_phase2.AUTHORITY` or the receipt's
   `protected_sha256`, and `_authorize` does not compare it. Only the tail amendment is guarded. This lies outside
   compute's card, but the coordinator and author should know that this binding is textual unless the launcher review
   adds a check.

### NIT

1. `tracking_main` in the bound receipt is `282b8574…`, the checkout's stale local ref, while
   `published_main = 5f69f8fc2`. `_verify_published` fetches with `--refmap=` and does not move local refs, and
   `_authorize` does not compare `tracking_main`. It is harmless, but the RECORD shows the value without explaining it.
2. The RECORD gives no source for "the longest recorded synthetic T1 prompt was 3,287 characters".
3. The note's `spec_sha256` key means the launch spec, while the receipt's `spec_sha256` means the data spec. Use a
   distinct label in prose to avoid confusing the two.
4. Neither candidate commit carries a body or attribution lines. `71fd1f1a` has an empty body.

## (6) What the unsigned stage note still needs before it goes to the author

The draft's key block parses cleanly under `r1.c3.audit._key_block` today: 17 keys, no duplicates. The fields still to
fill or change are:

1. `phase2_second_guard_preflight_sha256` →
   `b0e87eb7904f314281233be878f2a1ec242e8148d4ac14be8f453f69d18075df`. This is the only receipt key. Keep the Ada copy
   of `final-preflight.json` byte-identical, because it is the future `--preflight-receipt`.
2. `project_signed_launch_commit` → the commit of the phase-2 training launcher once it has been reviewed. The launcher
   must wire the weighted loader, the fit grid and per-suite reporting and pass its own review. **If that review moves
   the caller off `a951e25c`, then `paper_commit`, the data spec and this preflight must all be regenerated, and this
   receipt is void.**
3. `spec_sha256` → the exact reviewed launch-spec bytes.
4. `run_id` → the reserved final launch id.
5. `stage_reporting_threshold_gpu_hours` → the coordinator's proposed threshold for the author's decision. The grid
   requires the proposal to come with the note. Base it on the priced roster, 468 jobs at 203.25 step GPU-h or
   254.07 GPU-h with the 25 % allowance, show device-hours and occupancy separately, and attach the MINOR-4 caveat.
6. `approved: false` → `true`, and `signed_by` → the author, both at signature only.
7. Outside the key block, the code requires the following before the note can be used:
   - The signed note must be published on main as `docs/r1/authorizations/trackp_p4_phase2_YYYYMMDD.md` (the pattern
     `_authorize` accepts).
   - Exactly one PLAN row `R1-P4-PHASE2-A5-LAUNCH` must carry that path and the note's sha256 in the exact wording.
   - The coordinator must confirm the signer route, the launch parent and the signature verification, as the draft says.
   - The note must state, or link, the costed exact fit roster and the disclosed autoresearch leave-one-suite-out STOP.
   - The 12 protected files and the pinned PLAN lines must stay byte-identical until the build. `_authorize`
     re-compares them against this receipt.
   - Any added prose line of the form `word: …` becomes a key, and a duplicate key makes the note unparseable.

## Checks run

- `shasum -a 256 -c MANIFEST.sha256` gave 74/74 OK, and `shasum -a 256 -c SHA256SUMS.txt` gave 70/70 OK.
- I compared `git ls-files` with the manifest (75 = 74 + 1) and ran `git check-ignore --no-index`, which reported
  nothing.
- I recomputed all 12 protected hashes, the PLAN hash and the source tree entry at `a951e25c`, `5f69f8fc2` and
  `origin/main`.
- I recomputed the probe hashes against the committed T0 receipts and the G.5 summary.
- I diffed `a951e25c..origin/main` on `r1/`, and `957f4fe7..a951e25c` on the P.4 code.
- I diffed the driver against the accepted early driver and cross-checked case stdout, stderr and receipt hashes.
- I re-derived the priced roster arithmetic.
- I parsed the draft note with `_key_block`. A full `_spec` import failed in the scratch environment because `scipy`
  is missing. The desk review had already run that parser at `a951e25c`.

FINAL VERDICT: ACCEPTED WITH MINORS @ 71fd1f1a800cfd8938447bdd60ad3555a81346ea
