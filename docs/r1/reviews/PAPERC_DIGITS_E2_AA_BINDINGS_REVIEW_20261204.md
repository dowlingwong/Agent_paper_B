# Independent tier-E review of the digits E2 A/A adapter and unsigned bindings

Code-Commit: 075af61f0e2732e4773144df5d065dcfc0a4177f
Spec-SHA256: b6985e0db0810c2d53983956ebd48c4feebcd8665a351cdd483d23437b6dd687
Verdict: ACCEPTED

The exact acceptance applies to desk implementation and the inert preflight route
at candidate tip `7840e31c04afe31b303316618bff585fef008558`. The two independent
review outputs follow. Acceptance does not cover the signed launch or actual host
admission. Local's test results are reported with the task delivery.

## Initial independent review

**Verdict: NOT ACCEPTED** for local/20261204-02. Candidate tip `a9c0bc5db85fd876d5bc772988990661ef39d8fc`, code commit `834612e1a52ca19c5074d5c26d3421f78e10ca0f`, spec `docs/r1/proposals/PAPERC_DIGITS_E2_AA_SPEC_DRAFT_20261204.json` SHA-256 `5a9edb586bbc2206c94f270d01e2d2bf1ebdf2744da7938539cf9bc5450152f2`.

**Limits of this review.** This session blocked git commands and reads of the git directory. I could not confirm the commit identities, diff the two commits, or recompute any SHA-256. I reviewed the files in this worktree and checked the pins written inside the committed spec against the code constants and the PLAN row. The harness source (`a3fedbbd…`) is not in this worktree, so I could not check its behaviour. I made no edits, launches, SSH or network calls.

## What matches R1-PAPERC-AA-REFERENCE-A and the stage draft
- **Seeds and draw:** reference roots are `[54060, 54072)` with prefix `pc-digits-e2-aa-v11`. The draw uses key 60111, NumPy 2.4.4 and PCG64. The D26 digest `0be88c7e…9026` matches the draft, and seeds are checked for collisions against the registry, the a03 keys, D.3 and Measure B (`e2_aa.py:35-100`). The draw needs all 12 roots, never adds a root, and returns `None` (defer) on a shortage (`e2_aa.py:103-116`).
- **Separate ceilings:** two charge journals, 960/252 for references and 960/240 for continuations, matching `LIMITS` and the spec. The spec's limits are re-checked before any dispatch (`e2_aa_run.py:327`, `:341`, `:357`).
- **Fresh, non-nesting roots:** checked at `e2_aa_run.py:320-325`. Each root directory is created without overwrite, and new files are opened in exclusive-create mode (`xb`).
- **First action:** uses the recorded decision on the already-charged state, with zero calls and zero runs. The action mask and keep prior are re-checked before the record is committed (`e2_aa.py:220-252`).
- **Suffix parity:** each manager call's trial, revision, D26 seed and prompt hash are compared through the end (`e2_aa_run.py:280`). Worker charges, terminal reason and terminal config are also compared, and metrics are compared as binary64 bytes, so the sign of zero counts (`:214-256`, `:282-295`). Remaining caps carry over from the snapshot's counters (`:85-86`, `:102-124`).
- **Spec and authority:** spec bytes must equal `render()` at a clean HEAD. A separate signed note, the launch row with the note and spec hashes, and review and preflight records with the exact Code-Commit, Spec-SHA256 and ACCEPTED lines are all checked before dispatch, along with the pins against published bytes (`:61-67`, `:384-421`). The spec's `paper_commit` is `834612e1`. Its pins for a03 (`4faa25a3…`), the stage draft (`2d9c55a8…`), `e2_aa.py` (`856f7670…`) and `e2_aa_run.py` (`fee2ae4f…`) agree with the code constants and the PLAN row.

## Blocking findings
1. **There is no inert preflight path.** The author row, step (3), requires Compute to run an inert preflight. `authorize()` also requires a preflight record containing `Attempt-ID: 20261204T0000Z-aa01` (`e2_aa_run.py:409-417`). But `main()` only offers `--render`, `--check-spec` (no window or runtime checks) and `--run-signed` (`:477-493`). The a03 runner's `--preflight` rejects this schema (`e2_pilot_run.py:237`). Compute would have to improvise an unreviewed preflight.
   **Fix:** add a non-collection `--preflight` mode. It should do `bind`, the host and clean-harness checks, one `window()`, `worker_runtime` and the starting-config hash, and create no attempt roots.
2. **The window check is weaker than a03's accepted basis.** `window()` calls `runtime_guard` directly (`e2_aa_run.py:451-465`) and drops a03's `RecoverableRoute` checks (`e2_pilot_run.py:135-163`). Those checked the watcher heartbeat age (under 10 s), that the route generation never goes backwards, and the hold deadline. A hung watcher that still shows "ready" would admit dispatch, which puts Paper B's priority at risk. Transport loss is also no longer turned into `WindowClosed` (compare `e2_pilot_run.py:513-516`).
   **Fix:** wrap `window()` in `RecoverableRoute` or the same checks, and map `transport_lost` to `WindowClosed`.
3. **A fidelity mismatch cannot be told apart from a resource loss.** Every exception writes `"status": "restore unevaluated"` with verdict `STOP` (`e2_aa_run.py:368-379`). The draft (§A) and the author row treat a resource loss or shortage as *unevaluated*, but a parity divergence as a *fidelity STOP for author disposition*.
   **Fix:** classify `WindowClosed`, `BudgetExhausted` and infrastructure errors as unevaluated, and parity failures in `replay`/`compare_suffix` as fidelity mismatches. Use a dedicated exception, because `ProtocolMismatch` is a subclass of `ValueError`. Record the root, trial, step and mismatch class as structured fields.
4. **Tests fall short of what the draft requires** (`paperC/tests/test_e2_aa.py`). The draft (§"Executable pin outstanding") asks for inert fixtures covering wrong prefix, cursor and mask, charge refusal, partial paths and terminal mismatch. None of these negative cases exist.
   - `replay()`, `reference()`, `GuardedBackends`, `_snapshot_binding` and the discarded first action (the `_restore_editable_state` branch) are never run. The fixture only produces `kept` decisions (`:147`).
   - The only test backed by the real harness (`:67-153`) is skipped unless `AR_HARNESS_ROOT` is set. No committed record shows it ran at the pin.
   - Charge refusal is only tested on the bare journal (`:188-200`). Nothing tests a refusal flowing through the guarded manager or worker into STOP and sealed accounting.

## Non-blocking findings
5. **Snapshots are not re-verified before restore.** `replay` reads `out/sealed_reference/...` without checking it against that seal's `SEAL_RECEIPT.json` (`e2_aa_run.py:259-262`). The binding hashes only `manifest.json` (`e2_aa.py:170`, `e2_aa_run.py:206`), so whether layer bytes are protected depends on harness `read_snapshot`, which I could not check.
6. **`compare_suffix` gaps:**
   - `parsed_metrics: None` raises `AttributeError`, and identical non-finite values raise instead of comparing as explicit no-measurement states (`:225-227`). The harness normally writes `{}`, so the risk is low.
   - `extra` fields and `llm_call` fields read with `.get` pass when missing on both sides, although the draft says a missing required field fails.
   - The restored ledger's prefix rows are never compared with the reference.
7. **Module origin not checked.** `bind()` does not check that `r1.c3.audit` and `features` load from the pinned checkout, as a03 does (`e2_pilot_run.py:230`).
8. **No guard against verification or audit runs on keep.** `continue_e2` does not assert `snapshot.verify_runs == 0`. A nonzero value would let the reference run verification charges on keep that the replay skips.
9. **No per-root charge reconciliation at seal.** a03 split completed from partial charges (`reconcile`); here `stage_summary.json` holds totals only.
10. **Possible replay failure before the first replay.** `replay` builds a real `LocalWorker` on a `workspace` directory that doesn't exist yet, before `continue_e2` checks `into.exists()` (`e2_aa_run.py:268-274`). If the constructor creates or requires that directory, every replay fails after the reference budget is spent. This path is untested.

**Required before re-review:** findings 1–4, with 5 and 6 recommended. Then a new code commit, a re-rendered spec with a new SHA-256, and a committed record of the harness-pinned test run.

## Independent recheck

**Code-Commit: 075af61f0e2732e4773144df5d065dcfc0a4177f**
**Spec-SHA256: b6985e0db0810c2d53983956ebd48c4feebcd8665a351cdd483d23437b6dd687**
**Verdict: ACCEPTED** (desk implementation and inert preflight route only)

I reviewed the code by reading it and with read-only Git. I did not run any tests, and there was no shell dispatch, SSH, network access or edits. The 7/7 harness pass at a3fedbbd is from your report; I did not reproduce it.

## Bindings
- HEAD is `7840e31c…`. The spec file's hash matches `b6985e0d…`.
- Since 075af61f, the only change is the spec's own `paper_commit` field, which moved from 834612e1 to 075af61f. The code is unchanged.
- All 12 hashes pinned in the spec match the files in the tree, including `e2_aa.py` (`4b418c9c…`) and `e2_aa_run.py` (`40e8f2af…`). The spec file is not pinned to itself, so the self-reference is consistent.
- **Operator note:** `bind()` requires a clean checkout whose HEAD equals `paper_commit`. Preflight must therefore run from a detached 075af61f checkout, with the 7840e31c spec bytes supplied by path from outside that tree.

## Prior blockers: all closed
1. **Inert host preflight.** `--preflight` (`e2_aa_run.py:535-540`) runs `bind`, skips `authorize`, then checks the host, the clean harness, the node metric, the worker probe, NumPy 2.4.4, the starting-config hash, canonical parents and unused attempt paths, and reads one admission window. It returns `dispatch: False` and takes no lock, creates no directories, writes no journal and makes no manager or worker call. This matches the a03 preflight (`e2_pilot_run.py:652-661`). The worker probe uses `-B`, so it writes no bytecode.
2. **Watcher and transport recovery.** The runner now uses the shared `RecoverableRoute` (heartbeat check, generation that can't go backwards, 20 s hold limit). It calls `ready()` before and after each durable reservation, and `check_reply(generation)` after each reply. A lost transport (with `transport_max_attempts=1`) becomes `WindowClosed` and is never retried. The old rule that any non-`ready` state was fatal is gone. A revoked state is still refused, because `SAME_HOST_SCHEMA` is one of the `REISSUE_SCHEMAS`.
3. **Fidelity STOP classification.** `FidelityMismatch(step, field)` covers the E2 mask, the first action and keep prior, the restored ledger prefix, the suffix fields, binary64 metrics, structured edits, keep rules, the event projection, the D26/prompt stream, the worker charge sequence, and the terminal reason and configuration. `STOP.json` records `FIDELITY_STOP` for these and `RESTORE_UNEVALUATED` for anything else, such as a window, budget, binding or seal failure.
4. **Bound-adapter negative fixtures.** The fixture now covers a real `reference()`, `replay()` at cuts 1 and 20, three tampered bindings refused at zero charge, a zero CPU cap refused after exactly 1 manager charge, and a tampered terminal config raising `FidelityMismatch` at zero charge.

## Other points you asked me to check
- **Reference seal:** `verify_seal(sealed_reference)` is checked against the selection receipt before every replay (`:419`). Reading ledgers from `sealed_reference/` is allowed, because `refuse_sealed` only blocks `r1_sealed`.
- **Structured edits:** `features._row_edit` reads `extra.manager.structured_edit`, which is the actual nested layout. A valid row with no edit is refused.
- **Binary64 and invalid rows:** valid rows compare every metric as binary64, and a non-finite value raises an error. Invalid rows compare only finite int or float values, and bool is excluded. Signed zero is detected.
- **Fixed continue:** `e2_mask` requires the action `continue`, 0 manager calls and `mask["continue"]`.
- **Separate partial accounting:** `PhaseCharges.by_root` records the counter change in a `finally` block. A reservation whose write failed still counts as spent, and a refused one counts as 0. `root_charges` marks each root as complete or not, per phase.
- **Actual guarded backend:** `continue_e2` calls the real `run_real_campaign` with the guarded manager and worker. `bind` also now checks that `r1.c3.audit` and `r1.c3.features` load from the executable checkout.

## Non-blocking notes
- **Step labels are approximate.** The prompt-stream check runs before `compare_suffix`. A metric divergence at trial t is therefore reported at t+1, and worker-charge and terminal mismatches report the cut or the last trial. The STOP class is still correct.
- **Tampered `action_mask`** is reported as `FidelityMismatch` rather than as an integrity failure. In a real run, the seal check before each replay catches the tampering first.
- **Invalid-row metrics:** if one side has NaN and the other has inf, both are dropped and the rows compare equal. Status and failure category are still compared.
- **Fixture gaps:** there is no test for the `execute_cohort` STOP class, for transport loss becoming `WindowClosed`, for recovery from a route hold in the A/A path, or for preflight making no writes.

This verdict does not cover the signed launch, the published note and author rows, or the r1/tests base and tip run you have underway.
