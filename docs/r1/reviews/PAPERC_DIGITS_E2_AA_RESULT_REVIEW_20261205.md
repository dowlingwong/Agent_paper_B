# Review — Paper C digits E2 A/A restore: launch record and sealed result (compute/20261205-02)

**Reviewer.** Independent tier-E reviewer, fresh clone of `dowlingwong/Agent_paper_B`, committed bytes only.
No host access, no sealed payload or credential opened beyond what the branch commits.

**Candidate.** `compute-20261205-02-paperc-aa-result` @ `446ccc709ae50763fe9a086b831b877bddc3aff4`;
merge-base with `origin/main` = `96c50f3c9c7cb9d86c29ae891c9cf46fdc7818d7` (the published main the run
launched against). Four commits: `6ae96e55` (launch record), `5417ef2b` (force-add launch captures),
`4f0bd56e` (sealed result), `446ccc70` (wording). All 55 changed paths are under
`docs/r1/reports/paperc_aa_restore_20261205/`; nothing outside the report directory changes.

**Authority checked against.** Signed note `docs/r1/authorizations/paperc_digits_e2_aa_restore_20261204.md`;
PLAN §10 `R1-PAPERC-AA-RESTORE-LAUNCH` at `96c50f3c` (PLAN.md line 1875); spec
`docs/r1/proposals/PAPERC_DIGITS_E2_AA_SPEC_DRAFT_20261204.json`; runner `paperC/src/paperc/e2_aa_run.py`
and `paperC/src/paperc/e2_aa.py` at `075af61f` (with `e2_pilot.py` / `e2_pilot_run.py` / `r1/c3/audit.py` at
the same commit for `N`, `W`, `AttemptCharges`, `canonical`, `_published_bytes_ref`); preparation draft
`PAPERC_DIGITS_E2_AA_RESTORE_AUTHORIZATION_DRAFT_20261203.md`.

## Summary

The run itself checks out: it ran under the signed note, the selection is reproducible, the PASS is what the
runner's rule produces, and spend stays inside every ceiling. I recomputed the roster draw from the committed
eligibility under NumPy 2.4.4 and got the sealed selection exactly. I rebuilt **both charge ledgers and
`authorization.json` byte for byte** from the runner's record format. Their sha256 values equal the digests in
the final seal receipt, so the 240/252 + 110/110 charges and the runner's acceptance of note `73cb4434…` are
confirmed independently, not only through `stage_summary.json`.

I am not accepting the evidence package as committed. `CAPTURES_SHA256SUMS` lists 54 files, but only 51 are
in the tree, so `sha256sum -c` fails for 3. The record says the manifest verifies 54/54 and that the two charge
ledgers were copied in. One missing file, the post-run `final/driver.log`, is the only source for the run-phase
timeline and for the cleanup claims in §6. It cannot be recovered from anything committed. The fix is the same
force-add Compute already made for the launch captures in `5417ef2b`. Once that is done and nothing else
changes, I expect this to be acceptable with the minors below.

## Findings

### BLOCKING

None. No ceiling is overrun (see Check 2), and nothing decides a Paper C comparison.

### MAJOR

**M1. The captures manifest does not verify from the branch tree, and the record says it does.**
`SEALED_RESULT.md:109-113` ("including … both charge ledgers …"; "`CAPTURES_SHA256SUMS` covers **54/54** files
… and verifies from `captures/`"). Running `shasum -a 256 -c CAPTURES_SHA256SUMS` from `captures/` gives
**51 OK, 3 FAILED open**:

| Listed path | Listed sha256 | Why absent |
|---|---|---|
| `final/driver.log` | `8ba16c110298fd54c6368ee8f63f5baae56bc1b2d72ed29b675cc95bbd31b88d` | `.gitignore:3` `*.log` |
| `sealed/reference/charges.jsonl` | `104537a67188e851a846f2dee1e9395fef5ceba4dd506e32e4e697bf08b90efa` | `.gitignore:49` `*.jsonl` |
| `sealed/continuation/charges.jsonl` | `b7610bceba085d4f380912ae6491b3e2f28c6752b1a9a8035b62f09f46c8b67c` | `.gitignore:49` `*.jsonl` |

What this costs:
- **The two ledgers can be recovered.** I regenerated both from `AttemptCharges.reserve`'s canonical
  record (`{"charge","operation","root"}`, sorted keys, compact, `\n`), in the runner's dispatch order. They
  hash exactly to the two digests above, and those equal the final receipt's `reference/charges.jsonl`,
  `sealed_reference/charges.jsonl` and `continuation/charges.jsonl` entries. The ledger content claims in
  `SEALED_RESULT.md:62-65` are therefore confirmed, but only because the format happens to be fully
  determined. The files themselves are still missing.
- **`final/driver.log` cannot be recovered.** The committed `captures/driver.log` is the 18:03Z launch
  snapshot and ends at `--- signed restore 2026-12-05T18:01:48Z ---` (line 42). These claims rest only on the
  missing file:
  - the run-phase times in `SEALED_RESULT.md:39-41`: last continuation 18:59Z, final seal 19:03Z,
    `AA_RESTORE_DONE rc=0` 19:03:58Z and `AA_RESTORE_EXIT` 19:04:02Z. The 18:59Z value was introduced in
    `446ccc70`.
  - the cleanup claims in `SEALED_RESULT.md:101-104`: no `dwong` server, watcher or runner process remains;
    `gpu0.lock` is not held; card 0 returns 0 MiB. `captures/final/` contains only `gpu_apps_after.txt`, which
    shows no card-0 compute process, plus `port_after.txt`, `attempt_roots_after.txt`,
    `post_run_inventory.txt` and `run_signed.rc`. None of these shows lock state, card-0 memory or a process
    list.

**Required:** force-add the three files with exactly the listed bytes, so `sha256sum -c CAPTURES_SHA256SUMS`
passes 54/54. Make no other change. If `final/driver.log` cannot be produced with those bytes, remove it from
the manifest in a new commit. Then reword §2 and §6 so each claim is backed by a committed capture, or is
labelled as observed but not captured.

### MINOR

**m1. One continuation dispatched nothing, and the record does not say so.** `SEALED_RESULT.md:44`
("12 / 12 complete, one per root") and §3 (lines 54-58). Selection point `54070:20` is the last eligible trial
(`W = 20`), so the inherited remaining budget is zero. The final receipt confirms this:
`continuation/…s54070/prompt_calls.json` has sha256 `37517e5f…` = sha256(`"[]\n"`), and
`stage_summary.json` `root_charges.continuation` has **no `s54070` entry**, so 11 roots sum to 110. That
continuation's PASS therefore covers only restore: the mask, the first action/keep prior, the
ledger prefix plus the recorded row 20, the terminal reason, and the terminal config. It has no suffix
manager or worker stream. This is lawful under the note ("at most 12 continuations, with inherited remaining
budgets"), and the verdict stands under the declared rule. The record should still say that 11 of 12
continuations dispatched (3 to 15 calls each) and that one was restore-only.

**m2. Coverage regime of the PASS (classification for Check 3).** Every reference root used exactly 20
manager calls and 20 candidate runs (`stage_summary.json` `root_charges.reference`). So all 240 reference
calls were revision-0, every trial executed a candidate, and every root ended at `candidate_run_cap` at trial
20, well inside the 80-call cap. Seeing all twelve continuations end with `candidate_run_cap` is therefore
expected, not suspicious. It follows from the reference terminals, and `replay` checks that the suffix worker
sequence equals the reference's (`e2_aa_run.py:314-316`) before it checks the terminal reason (`:318-320`).
Given equal worker sequences, the terminal-reason check adds no independent power in this cohort.

It does **not** weaken the substantive comparison. That comparison still runs per suffix trial: the prompt
sha256 and D26 stream (`:310-313`), record fields, binary64 metrics and incumbent, structured edit, keep rule
(`:228-250`), the control, novelty and llm-call event projections (`:253-278`), and the terminal config
(`:325-327`). The limitation is scope: the revision path (revisions 1-2), the `manager_call_cap` terminal and
invalid or unexecuted proposals were never exercised. Downstream use of this PASS should carry that caveat.
The record is silent on it. Also note that the per-root `parity.json` files carry only
`{trial, verdict, terminal}`, so field-level parity cannot be inspected from the bytes. The PASS rests on the
runner raising `FidelityMismatch` before writing `parity.json`, together with `rc=0` and no `STOP.json` in the
final receipt.

**m3. "No signed cell … changed" overstates the operator path.** `LAUNCH_RECORD.md:85-87`. The note's command
block (`paperc_digits_e2_aa_restore_20261204.md:118`) runs `git fetch origin || exit 1` in the paper checkout.
The production run instead built the checkout from a pre-staged bundle of `96c50f3c`. The record discloses
this fully (`LAUNCH_RECORD.md:74-83`), and the effect is equivalent: the signed runner's `authorize()` calls
`r1/c3/audit.py::_published_bytes_ref`, which fails closed unless `refs/remotes/origin/main` equals the live
`ls-remote` head. The run passed that check (rc 0, and `authorization.json` reconstructs to the note sha; see
Check 1). Still, the signed shell sequence was not executed verbatim. The record should name this as a
disclosed deviation from the note's command block, not say that nothing signed changed.

**m4. The Paper B priority duties are asserted, not evidenced.** The note asks for two things.
- "Check the submission journal and remote IDs before reserving a new production job record"
  (note line 74-75). The record lists the session names (`LAUNCH_RECORD.md:69-81`) and says no scheduler or
  remote submission was made (`LAUNCH_RECORD.md:118`, `SEALED_RESULT.md:122`). It does not record the journal
  or remote-ID check or its result.
- "Release the window on Paper B demand" (line 97). Nothing in the record states that no yield request
  (SIGTERM to the runner, `e2_aa_run.py:516-518,544`) or Paper B demand arose during 18:01-19:04Z. This can
  only be inferred from `rc=0` and the absence of `STOP.json`.

For context from main's history: the T1 fix review that gates the T1 release was committed at 19:03:28Z, and
the merge came at 19:16:10Z (`dc7718c6`, `18446e06`), so no T1 release run could have contended for the
window. One sentence in the record would close this.

### NIT

- **n1.** `SEALED_RESULT.md:45` says no STOP/DEFER/FIDELITY_STOP file exists "in the output, scratch or
  sealed root". The final receipt confirms this for the sealed tree, which mirrors the output tree (no
  `STOP`/`DEFER` path among 3,266 entries). `final/post_run_inventory.txt` is a filtered metadata listing of
  output and sealed only, so nothing committed covers the scratch root.
- **n2.** `SEALED_RESULT.md:95-97` says the sealed metadata matches the output-root metadata. No output-root
  hashes are captured separately: the inventory has paths only. This is consistent with `base.seal`, but not
  evidenced.
- **n3.** `LAUNCH_RECORD.md:5` names the deliverable branch `compute-20261205-02-paperc-aa-launch`. The record
  as reviewed lives on `…-paperc-aa-result`.
- **n4.** `PARITY_SUMMARY.json` is a Compute-derived summary and is not in either seal receipt. It agrees with
  the 12 sealed `parity.json` files and with `selection.json` (checked). Labelling it as derived in §2 or §7
  would help.

## Checks

### Check 1 — binding to the signed note; launch only after publication

| Binding | Signed / spec | Committed evidence | Result |
|---|---|---|---|
| Note sha256 | PLAN row: `73cb4434…70b4f2` | recomputed from the branch tree and from `96c50f3c`: `73cb4434afe0ec9669ce9295e2337d9238526f9251afeada4e876ed14370b4f2`; `captures/note_sha.txt` the same | match |
| Runner accepted the note | — | receipt `authorization.json` = `41eda39333377bc7f6c86f80607a0c8889afae2111d6a30426b443c1ff71c677` = sha256(canonical `{"sha256":"73cb4434…"}`), recomputed. `authorize()` returns this only after checking the note key block, the PLAN launch row with the note and spec hashes, the review and preflight records, and the published pins (`e2_aa_run.py:449-486`) | match |
| Attempt | `20261204T0000Z-aa01` | spec, admission, preflight.out, driver.log | match |
| Executable | `075af61f…a4177f` | spec `paper_commit`, preflight.out, driver `CHECKOUT_OK`; `075af61f` is an ancestor of `96c50f3c`; spec pins for `e2_aa.py` (`4b418c9c…`) and `e2_aa_run.py` (`40e8f2af…`) equal the bytes at `075af61f` and at `96c50f3c` | match |
| Harness | `a3fedbbd…c299e2` | spec, driver `CHECKOUT_OK`/`HARNESS_OK` (separate repository; not resolvable here) | as recorded |
| Spec sha256 | `b6985e0d…6dd687` | repo file, `captures/sealed/spec.json`, receipt `spec.json` entry: all `b6985e0db0810c2d53983956ebd48c4feebcd8665a351cdd483d23437b6dd687` | match |
| Seed manifest | `1a1ba7d4…883ba69` | spec, preflight.out, receipt `seed_manifest.json` entry `1a1ba7d4002fbbd78a1c34b5a099c1b620e1167b61350e219a2a7278a883ba69` | match |
| D26 vector | `0be88c7e…759026` | spec `d26_keys_sha256`; `e2_aa.manifest` raises on mismatch (`e2_aa.py:105-106`) | match |
| Roots | keys 54060–54071 | `references_complete`, eligibility keys, 12 receipt root dirs | match |
| Selection | one eligible trial per root, PCG64 key 60111, NumPy 2.4.4 | `draw_points` (`e2_aa.py:112-125`) re-run on committed `sealed/reference/eligibility.json` (every root eligible on trials 1–20) under NumPy **2.4.4**: `54060:6, 54061:15, 54062:7, 54063:15, 54064:13, 54065:5, 54066:17, 54067:5, 54068:10, 54069:11, 54070:20, 54071:6`. This equals `selection.json`, `stage_summary.continuations_complete` and the parity `trial` fields | **reproduced** |
| Roster sealed before replay | — | `selection.reference_seal_sha256` = sha256(`sealed_reference/SEAL_RECEIPT.json`) = `91366dc7…3d84d`; the final receipt's `reference/*` and `sealed_reference/*` maps both equal the roster receipt's 1,593 entries exactly, so the reference tree did not change after selection | match |
| Launch after publication | row on published main | `R1-PAPERC-AA-RESTORE-LAUNCH` is in PLAN at `96c50f3c` (committed 16:56:35Z), with the note and spec hashes. Pre-run attempts began 17:49:21Z, the production driver 17:59:38Z, and the runner's first admission read was 18:01:49Z. The runner also refuses dispatch unless the row is on the live published main (`_published_bytes_ref` and `author_rows`) | satisfied |

The admission identity in `sealed/admission.json` (sha256 `1ca30906…`) equals `admission_ready.json`
(`1c79401d…`) and the preflight admission in every field except `checked_utc` / `checked_monotonic_ns`. The
fields cover route `ready`, `paper_b_clear: true`, affinity 0–62, GPU `GPU-201a1f72…`, lease `gpu0.lock`,
server pid and identity, and watcher pid and boot. The pre-existing receipt was the revoked inert-window one
(`route_state: revoked`, `paper_b_clear: false`, `revocation_kind: resource`, job
`aa-preflight-20261204T0000Z-aa01`), and it was preserved.

### Check 2 — spend against ceilings (uncertain calls counted as spent)

`AttemptCharges.reserve` (`e2_pilot_run.py:104-116`) checks the ceiling, increments the count **before** the
fsync'd write and before dispatch, so any uncertain reservation is counted as spent. `stage_summary.json`
reports `journal.totals`, and the reconstructed ledgers match the sealed digests.

| Phase | Manager calls | CPU executions | Ceiling (calls / CPU) | Within? |
|---|---:|---:|---:|---|
| References (12 × [1 start + 20 candidates], 12 × 20 calls) | 240 | 252 | 960 / 252 | yes. CPU at exactly 252 (= 12 × 21); `reserve` raises at ≥ cap, so it cannot pass it |
| Continuations (Σ(20 − t) = 110) | 110 | 110 | 960 / 240 | yes |
| Aggregate | 350 | 362 | 1,920 / 492 | yes |

Per root: reference 20 calls ≤ 80 and 20 candidates = `W`; continuation remaining budget = 20 − t for every
selected point (14, 5, 13, 5, 7, 15, 3, 15, 10, 9, 0, 14). Ledger line counts are reference **492** and
continuation **220**, and both reconstructions hash to the receipt values. No partial or incomplete root
exists (`complete: true` throughout). **No overrun.** The record's §3 table (`SEALED_RESULT.md:54-65`) is
correct.

### Check 3 — PASS is the declared rule's output

- `execute_cohort` sets `outcome = "PASS"` only after all 12 `replay` calls return
  (`e2_aa_run.py:416-426`). Any `FidelityMismatch` writes `STOP.json` and is re-raised. The final receipt has
  no `STOP.json`, `run_signed.rc` = 0, and `stage_summary.verdict` = `PASS`.
- `replay` compares, in order:
  - the D26 and prompt stream from the inherited call position;
  - the suffix worker charge sequence;
  - the terminal reason;
  - the restored ledger prefix and per-trial record fields (decision, validity, execution status, targeted
    files, proposal summary and rationale), binary64 `parsed_metrics` and `current_best_before`, structured
    edit and keep rule;
  - the suffix control-decision (epoch, action, **mask**, llm_calls), edit-novelty and llm-call
    (seed, parse_ok, cache_prompt) event projections;
  - the terminal configuration.

  Together with `continue_e2`'s mask, first-action and keep-prior checks, this implements the note's list
  (ordered edits and actions, legal mask, budget and stream positions, binary64 metrics, terminal reason and
  config, through termination).
- Consistency: the 12 sealed `parity.json` digests equal the final receipt entries. Each file is the
  canonical `{"terminal":"candidate_run_cap","trial":t,"verdict":"PASS"}`, and I reproduced all nine distinct
  digests. `PARITY_SUMMARY.json` (n 12, pass 12) agrees root by root with them and with `selection.json`.
  `stage_summary.json` agrees with both.
- On the uniform `candidate_run_cap` and the zero-suffix root, see **m1** and **m2**. Classification:
  expected given the reference terminals; no weakening of the per-trial comparison; one restore-only root;
  revision and manager-cap paths unexercised.

### Check 4 — manifests, hashes, seal claims, wording commit

| File | Recomputed sha256 |
|---|---|
| `LAUNCH_RECORD.md` | `ad108211d8aa85516eba6ec3372cd310d3f38f5873d76b91c26d7af05fb23110` |
| `SEALED_RESULT.md` | `78ef98d1569323b9d3e1afe800c71aae88cf8ae8c22a1ba4d85921605603642d` |
| `SHA256SUMS.launch` | `a6db4d8922000eb882ec6e03636e692c9d9cd1a921d03be366864f7033cbcbc1` |
| `captures/CAPTURES_SHA256SUMS` | `326071fc7196ea241ff806ce16e2bd273a74561f4348955fbbd6739317f4c841` |
| `captures/sealed/SEAL_RECEIPT.json` (final; 3,266 entries) | `a39abd4448267735ffa1afbaea3c78ab76da516ca705ec93cbf140698b827081` |
| `captures/sealed/sealed_reference/SEAL_RECEIPT.json` (roster; 1,593 entries) | `91366dc7724c48881c90d07901da74a16f43ee7900a597a1f80a665a96e3d84d` |
| `captures/sealed/stage_summary.json` | `532337db3a151d956e7f84ff7d61743bb1cc855661c0e166eeb351cfc26d0f4d` |
| `captures/sealed/selection.json` | `4146c88062ba0cb839dfa624085a80aeaa43cf05a46b5f69c95faa6ee29ff560` |
| `captures/sealed/admission.json` | `1ca30906cf8b35a98077a9b87e04e9c6d113f0b8ba8d72408a9166c629788a0f` |
| `captures/sealed/{reference,sealed_reference}/eligibility.json` | `d25894f8ee461327d262267ebbe81aa53f380240d99ca5b87863145e1f2efc95` |
| `captures/admission_preexisting.json` | `bf8b3375b28ef8162b67f96343300156fdea10150c94c118b7454f8f9a205fbb` |
| `captures/admission_ready.json` | `1c79401dee6f7357f983c6c6cc298e53469bd6730fd113bd769fe1bfb24784cb` |
| `captures/preflight.out` | `156ea5c24c589c4fc41a7d85e01abed4c1936d611f159f041dbfd5a12531e718` |
| `captures/driver.log` (launch snapshot) | `e1a39db5b2aad0381d3d3da3d2e0d1df64d89f356e129c2e23cbe94c328e9f6f` |
| Preparation draft (tree = `96c50f3c` = `075af61f` = spec pin) | `2d9c55a861aaec817ffe2dc3c97b08c7274a763c954d186f7eed775886a7aedb` |
| Reconstructed `reference/charges.jsonl` | `104537a67188e851a846f2dee1e9395fef5ceba4dd506e32e4e697bf08b90efa` (= receipt) |
| Reconstructed `continuation/charges.jsonl` | `b7610bceba085d4f380912ae6491b3e2f28c6752b1a9a8035b62f09f46c8b67c` (= receipt) |
| Reconstructed `authorization.json` | `41eda39333377bc7f6c86f80607a0c8889afae2111d6a30426b443c1ff71c677` (= receipt) |

- `SHA256SUMS.launch` verifies **25/25** from `captures/`.
- `CAPTURES_SHA256SUMS` verifies **51/54**. The other three fail to open (**M1**).
- Every hash in `SEALED_RESULT.md` §5 (lines 86-93) and `LAUNCH_RECORD.md` (lines 24-32, 41-42, 57 as
  recorded, 62-63, 98) equals the recomputed value or the receipt entry.
- All 16 committed sealed-metadata copies equal their final-receipt entries (admission, selection, spec,
  stage_summary, both eligibility files, the roster receipt, and the 12 parity files).
- The final receipt's structure (6 top-level files + 1,593 `reference/` + 1,594 `sealed_reference/` + 73
  `continuation/` = 3,266) is consistent with the runner sealing `out` after `stage_summary.json`.
- `446ccc70` touches only `SEALED_RESULT.md` table rows 39-40. It splits "Last continuation 19:03Z (seal
  written)" into "Last continuation 18:59Z (`stage_summary.json` written)" and "Final seal 19:03Z". It is
  wording only, but the new 18:59Z time has no committed evidence (**M1**).

### Check 5 — Paper B priority, admission, foreign processes

- The fresh admission was `ready` with `paper_b_clear: true` before the runner started. The inert
  `--preflight` returned rc 0 and `dispatch: false`. Server and watcher affinity were 0–62 in separate
  captures, and the runner ran under `taskset -c 0-62` (admission affinity checked by `read_window`).
- The runner re-reads admission around every reservation and reply (`GuardedBackends.reserve`,
  `check_reply`), and a changed identity raises. `rc=0` shows the identity held for the whole run.
- The foreign process `847292` on card 1 (13,598 MiB) appears identically in `gpu_apps_before.txt` and
  `final/gpu_apps_after.txt` (same sha256 `e5b9796d…`), and at ready. Nothing in the record touched it.
- The record does not show the journal and remote-ID check or explicit no-yield evidence (**m4**). The
  cleanup claims beyond the port and GPU-apps captures depend on the missing `final/driver.log` (**M1**).

### Check 6 — overclaiming

None found. `SEALED_RESULT.md:3-5` states that the record does not decide a Paper C comparison and is not a
sealed-partition read. `SEALED_RESULT.md:119-121` limits the verdict's use to the A/A reference compilation
and leaves any further attempt to a new author decision. The captured sealed files are metadata only: the
receipts are paths and digests, and no metric, configuration or label value is committed. The only scoping
gaps are the undisclosed restore-only root and the coverage regime (**m1**, **m2**).

## Branch note

The requested branch name `review-20261205-02-paperc-aa-result` already exists on `origin`, at `2dd108b9`,
from another reviewer. I did not read it so that this review stays independent. Without force-pushing I could
not create that name from the candidate tip, so this review is on
`review-20261205-02-paperc-aa-result-b`, branched from `446ccc709ae50763fe9a086b831b877bddc3aff4`.

FINAL VERDICT: NOT ACCEPTED @ 446ccc709ae50763fe9a086b831b877bddc3aff4
