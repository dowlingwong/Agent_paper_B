# Independent tier-E review: T1 G.5 campaign-divergent readings amendment (`neg_inf`, code-amendment route)

Code-Commit: 7adb9b4b0a4178486dbe833ee7b817ee0d94aa54 (round 2; candidate tip `16edac3650b379562ada02844f5d89e08bbe1a4f` adds only the Local-side round-two review note)
Round-1 Code-Commit: 7276496e7946a1b79e761a229dd89d68d7e49021 (round-1 tip `07f901bf4681ceada55fa623e32069029fceb211`)
Base: published `main` `8bc3669aba31fb49133d0a1e05359238e3b014c2`
Branch: `local-20261206-03-t1-neg-inf-readings`
Task card: `tasks/local/20261206-03-t1-neg-inf-readings-amendment.md` (`coord/coordinator`)
Authority: PLAN §10 `R1-T1-DIVERGENT-READING-B` (table "6 December 2026 (a)"). It decides the route and the reading only.

I did not write any of the candidate. I worked in a private scratch clone and did not open any sealed payload, label value, audit value or credential. The synthetic checks used only generated fixtures. The post-signature simulation moved `refs/remotes/origin/main` in a throwaway local clone only. Nothing was pushed except this review branch.

## Round 1 (reviewed at `07f901bf`)

The sections from here to "Delta recheck of round 2" are the round-1 review, unchanged apart from this heading and the relabelled verdict.

### Summary

The executable change is sound. With no amendment, behaviour is exactly the old `refuse`. The amendment is read only from published main, through one exact author cell plus an exact byte grammar bound to the run ID, the spec sha256 and the note sha256. Assembly and integrity bind the same provenance before any sealed read. `neg_inf` matches §11 item 17 and the PLAN row: the proposal is tabled with Δ̂ = −∞, executed, never kept, and its audit label row stays. The wire encoding (the JSON string `"-Infinity"`, and `null` for NaN features) cannot be mistaken for a real value. Every consumer that does numerical work decodes it. The revised C15 package is complete and its hashes recompute. A dry run of its `synthetic.py` passes on the candidate.

There is one MAJOR finding: the tests are not hermetic against published main. As soon as the author publishes the amendment and the S8 row, which is the very next step, 36 currently passing tests start to STOP on the amendment (M1). It needs a test-side fix before the merge and signature. Hence the verdict below.

### Findings

#### BLOCKING

None.

#### MAJOR

**M1. The test suite breaks the moment the signed amendment is published, because `bind_readings` reads the real `origin/main`.**
- **Where:** `sweep2/t1_tasl/g5_assemble.py:264-265` and `:244-247`, `r1/tests/test_t1_g5_seal.py:218-234`.
- **Cause:** `bind_readings(..., read_main=G._read_main)` now consults `docs/r1/PLAN.md` and `docs/r1/authorizations/T1_G5_READINGS_AMENDMENT_20261206.md` on *every* call, including the default no-amendment path. `G._read_main` runs `git show origin/main:<rel>` in `g1b_tasl.REPO_ROOT`, which is the real checkout. The `world` fixture patches only `S.REPO_ROOT` (`g5_tasl`), not `g1b_tasl.REPO_ROOT`. Except for the two new tests, no assembly or integrity test passes `read_main`. The default is also captured when the function is defined, so monkeypatching `G._read_main` (as `test_t1_g5_seal.py:1266` does for other code) would not help.
- **Reproduction:** In a throwaway clone I put the exact draft with its two signature substitutions (sha256 `74bd96b53372457859eeb59ccb8299165cfea353a9a9851902ad406e43c40e36`, the same bytes as the Local-side simulation) and the exact S8 cell into the "6 December 2026 (a)" table. I committed that and pointed the local-only `refs/remotes/origin/main` at it, then ran the same 13 test files.
  - Failures rose from 15 to 51.
  - All 36 new failures fall in `test_t1_g5_seal.py` (11, including `test_assembly_leave_out_reading`, `test_assembly_readings_are_bound_to_the_signed_note`, `test_integrity_check_and_registration` and `test_tails_gaussian_assembly_is_byte_identical_to_main`), `test_t1_d7_diff_b.py` (15), `test_trackp_t1_prompt.py` (13) and `test_trackp_p4_phase2.py` (1).
  - 40 of them raise `STOP: unsigned, malformed or mismatched G.5 readings amendment`. Synthetic worlds have a different run ID, spec and note than the signed amendment.
- **Why it matters now:** The coordinator's base-vs-merge full suite today cannot see this, because nothing is published yet. After the signature, every later suite run regresses. The C15 SPEC run also requires `git diff --exit-code "$FIX_BASE" "$PUBLISHED" -- … r1/tests/test_t1_g5_seal.py …`, so a later test fix would have to land before `FIX_BASE` is chosen anyway.
- **Production:** Here this is fail-closed and acceptable. While the row exists, any *other* non-addendum G.5 spec would STOP. Only one exists, and addenda take the early-return branch.
- **Fix:** Test-side only. For example, an autouse fixture, or the `world` fixture, that sets `G.REPO_ROOT` to the synthetic repo (or otherwise isolates `_read_main`), applied in the four affected files and any other caller of `assemble`/`verify_evidence`/`bind_readings`. Optionally, add a regression test that runs a default-path assembly with a non-matching amendment present on the "real" published ref. If the fix touches only tests, the candidate-code manifest, SPEC, RELEASE_DELTA and the amendment draft keep their hashes.

#### MINOR

**m1. Test gaps on two fail-closed branches of `_readings_amendment`.**
- **Where:** `sweep2/t1_tasl/g5_assemble.py:255-259`.
- **Non-refuse original reading:** Nothing tests an amendment over an original note whose reading is not `refuse`. Mutating line 258 to `if False:` survives all 13 readings/amendment/leave_out tests. I ran this mutation myself, and the branch is correct today.
- **No note:** Nothing tests an amendment combined with `note_path=None`. That case fails closed through the `note_sha256` tuple mismatch.
- **What is covered:** I ran three other mutations, and the tests catch each one: writing the raw `-Infinity` token, dropping the P.4 decode, and skipping the readings comparison in `verify_evidence`.

**m2. The wire representation change is disclosed only in the hash-bound delta, not in what the author signs as the reading.**
- **What changed:** Under the amendment, `proposals.jsonl` writes Δ̂ as the JSON string `"-Infinity"`. It also rewrites NaN features as `null` on *every* row, not only the divergent ones (`g5_assemble.py:295-305`).
- **Where it diverges:**
  - §11 item 17 of the signed G.5 draft describes `neg_inf` as "−∞, never kept; not standard JSON".
  - The original note-route `neg_inf` still writes the raw token through `_lines`.
  - Two encodings of −∞ therefore coexist, depending on the route.
- **Assessment:** The semantics are identical, and the change is the right call for strict JSON. It is stated in the module docstring and in `RELEASE_DELTA.md`'s consumer audit, which the C15 cell binds by sha256.
- **Recommendation:** Name the encoding in the deviations-table entry the PLAN row already requires ("the choice and its timing"). Consider a clause in the S8 cell, so the signed reading and its serialisation travel together.

**m3. Wire rows reach any future G.5 caller of the signed `sft_data.load_table`.**
- **Where:** `r1/c3/train/sft_data.py:705-722`, unchanged.
- **Behaviour:** For an amended table it returns `"-Infinity"` strings and `null` features. Only `p4_phase2._table_and_receipt` decodes (`r1/c3/train/p4_phase2.py:226-227`).
- **Today:** The other `SD.load_table` callers (`sft_test_eval._pinned_table`, `scripts/trackp.py`, `scripts/trackp_p4_test_path.py`) take T0 sweep inputs. I confirmed this, as RELEASE_DELTA says.
- **Risk:** A future G.5 use would compare `features_hash` of NaN against null, or handle a string Δ̂. It would fail closed rather than silently, so this is MINOR.
- **Recommendation:** A one-line note in the consumer audit, or a guard (refuse `source == "g5"` rows unless decoded).

**m4. One C15 refuse-control claim is not asserted.**
- **Where:** `SPEC.md`, "Refuse control"; `synthetic.py:33-38`.
- **Claim:** The SPEC says "The read is confined to generated seals".
- **Gap:** `run_readings(signed=False)` asserts only that no table, evidence or release output exists. It does not record opened paths the way the prior `run_raw_digest_control` does with `P.recording()`. Confinement holds by construction, since every root is redirected into scratch, but the record will not show it.
- **Recommendation:** Add the same opened-path check, or soften the sentence.

#### NIT

- **n1. The new test's `COPYFILE_DISABLE` setting has no effect** (`r1/tests/test_t1_g5_seal.py:739`). The `world` fixture replaces `os.environ` with a plain dict (`:248`), so `subprocess` tar does not see the variable. On macOS without a global `COPYFILE_DISABLE=1`, the new test fails like about 50 base tests do. It is harmless on Linux hosts.
- **n2. The addendum override does not check the addendum's own reading** (`g5_assemble.py:850-852`). It replaces the addendum's signed reading with `neg_inf` without checking that the reading was `refuse`. Real addenda inherit `refuse` from the main spec and are bound to the same base note (`:847`), so this is only symmetry with the main-spec check at `:258`.
- **n3. A non-NaN non-finite value gives `ValueError`, not `Stop`.** With `allow_nan=False` at `g5_assemble.py:304`, any non-NaN non-finite value other than the divergent Δ̂ raises `ValueError` after sealed reads. That is fail-closed, but outside the STOP vocabulary.
- **n4. `dataset.decode_g5_proposal` mutates rows in place** (`r1/c3/dataset.py:581-592`). All current callers own the rows, so this is fine.

### Checks against the brief

#### 1. Default behaviour and amendment grammar

- **No amendment:** `bind_readings` returns the same dict as base. `_proposal_lines(amended=False)` is `_lines`. `_build_readings` yields the same keys as the old literal, and `json.dumps(sort_keys=True)` gives the same bytes. The STOP text on a divergent proposal under `refuse` changed wording but not behaviour. The existing tests show identical results at base and candidate (table below).
- **Reading published main:** The amendment comes only from `read_main` (published `origin/main`).
- **Author row:** There must be exactly one row `R1-G5-S8-READINGS-AMENDMENT` in a dated PLAN §10 author table, read by `release.author_rows`. Its cell must equal `READINGS_CELL + "`<sha256 of file>`."` byte for byte.
- **File grammar:** The file must `fullmatch` `READINGS_FILE`: exact bytes, LF only, `approved: true`, `signed_by: author`, and the original run ID, spec sha256 and note sha256.
- **Original reading:** The original signed reading must be `refuse`.
- **Fail-closed cases:** Each of these STOPs:
  - row without file, file without row, or two rows
  - an edited file
  - `approved: false`, a duplicated field, or a wrong run, spec or note
  - an extra byte or CRLF
  - a missing note
- **Removing both:** Deleting both the row and the file restores `refuse`. Assembly then STOPs on the divergent proposals, and the integrity check of an amended build STOPs on "readings differ". A careless edit cannot silently switch the reading.
- **Real files:** On the real spec and note, `bind_readings` with the simulated signed amendment returned `neg_inf` plus provenance. Without the note it STOPped.

#### 2. Assembly and integrity agree

- **Pre-replay checks:** Before replay, `verify_evidence` requires the recorded note to be `None` or the canonical note. It rebinds through the same `bind_readings` using `read_main`, and requires `build.readings == _build_readings(readings)`.
- **Release path:** `release_checks.g5_integrity` calls `verify_evidence` with the default published reader, so the release re-verifies under the same amendment.
- **Covered by tests:** A missing amendment at verification time, or a build stripped of its amendment binding, STOPs before `_derive_runs`.
- **Addenda:** These carry the main assembly's amendment, so their builds re-derive identically.

#### 3. `neg_inf` semantics and consumers

- **Table row:** The divergent row has `decision = discarded_divergent` and Δ̂ = −∞. Its label row keeps kind `audit` or `divergent`. On disk it is the string `"-Infinity"`, parsed under a `parse_constant` that rejects constants.
- **No confusion with real values:** Δ̂ is otherwise always numeric. The decode raises unless the row is `source == "g5"` and `discarded_divergent`. T1 features are floats, NaN or the categorical −1, never null, so null ↔ NaN is lossless.
- **Consumers:**

| Consumer | Handling |
|---|---|
| `dataset.load_table` | Decodes. Its callers include release, `builder_source`, arms_freeze, audit, offline_eval and sweep2_batch. |
| `p4_phase2` | Decodes after its pin and receipt checks. |
| `serialize_t1` history | Renders "no valid metric" without reading Δ̂. |
| `rules.keep` (A0/rho, A2, oracle, `labels.action_target`) | `keep(−∞) = False`. The test asserts rewards equal −g. |
| `d3_analysis` | Refuses `proposals.jsonl` inputs and reads only terminal outcome JSON. |
| `sft_data.load_table` | Strict-JSON safe, but returns wire rows (m3). |

#### 4. Tests

- **Against base code:** All 10 new tests fail when the candidate test file runs against base code.
- **Mutations:** Three of four mutations are caught (m1).
- **Fail-closed tests:** These check that `_derive_runs` is never reached.

#### 5. C15 package

- **Manifest:** `candidate-code.sha256` verifies (9/9).
- **File hashes:**

| File | sha256 |
|---|---|
| SPEC | `c53fa503…4c33` |
| RELEASE_DELTA | `6b469217…8ef8` |
| manifest | `fd3fe82c…3243` |
| amendment draft | `68836e4a…04a2` |
| authority.py | `23ba9aed…9c7b` |
| synthetic.py | `3510a3a8…ec7e` |

- **Signed package:** `docs/r1/proposals/T1_TRAINDEV_RELEASE_BINDINGS_DRAFT_20261130.md` is byte-identical to base (sha256 `13badbba84d2bdc3bde000d7095b57f04dc1488dca73fcedce4691aad8de3e96`).
- **Unchanged files:** PLAN, `docs/r1/authorizations/`, the G.5 spec and addenda, the prior C15 packages, `sft_data.py`, `features.py`, `release.py` and `release_checks.py` are unchanged.
- **Amendment draft:** It binds the real `c3_t1_labels_20261128`, spec `7dcc5815…aa4e` and note `4000c1db…4f59`, and these match published main. With exactly the two stated substitutions it matches the grammar.
- **Proposed cells:** Both cells in RELEASE_DELTA are exact. The S8 cell equals `READINGS_CELL` plus the digest placeholder. The C15 cell equals `authority.decision()` with the hash placeholders substituted. I checked both programmatically.
- **Synthetic dry run:** I ran `synthetic.py` informally on the candidate, with the local-only `origin/main` set to the tip, `COPYFILE_DISABLE=1` and harness9b. It exited 0:
  - both raw-digest controls STOP
  - both prior cases pass
  - the refuse control STOPs with 0 outputs
  - `neg_inf` passes, with divergent rows on the primary roster (96) and the Forest Cover sibling (12), the `"-Infinity"` sentinel, audit labels kept, the test release refused and the train/dev release passing integrity with 0 evaluation rows

  This is not the formal rehearsal, which the SPEC places after publication.
- **Placeholders the signature still has to fill:**
  - the amendment's `approved: false` / `signed_by: pending`
  - `<signed-amendment-sha256>`, `<reviewed-SPEC-sha256>`, `<accepted-companion-tip>`, `<published-fix-commit>`, `<candidate-code-manifest-sha256>` and `<reviewed-RELEASE_DELTA-sha256>`. RELEASE_DELTA repeats the fix-commit and manifest placeholders, and the SPEC repeats them as `FIX_BASE` / `ACCEPTED_TIP`.
  - the new coverage record's copy and digest, which come from the formal C15 execution

  None of these is a hidden free parameter. All are bound by the C15 cell.

#### 6. Scope

- **P.4 phase-2 decode** (`p4_phase2.py:226-227`): justified. Without it the T1 prompt validator rejects null features (the Local-side B1 finding), and the card asks for consumer fixes.
- **authority.py test-row check:** It now requires the T1 test-release row ID to be absent (Local-side B2). That is inside the C15 package.
- **Nothing else** changed outside the card.

### Test results (base vs candidate)

Setup: Python `/Users/wongdowling/anaconda3/bin/python3.11`, `AR_HARNESS_ROOT=/Users/wongdowling/.paperb-coordinator/harness9b`, `COPYFILE_DISABLE=1` (macOS tar), no xdist.

Files: `test_t1_g5_seal`, `test_t1_g5_addendum`, `test_t1_g5_p11`, `test_c3_release`, `test_trackp_p4_phase2`, `test_c3_dataset`, `test_trackp_t1_prompt`, `test_t1_g5_tasl`, `test_s9_split_v2_supply`, `test_c3_arms_freeze`, `test_gate_input_builder`, `test_t1_d7_diff_b`, `test_trackp_sft`.

| Tree | Result | Failure/error IDs |
|---|---|---|
| base `8bc3669a` | 12 failed, 521 passed, 2 skipped, 3 errors | 15 |
| candidate `07f901bf` | 12 failed, 531 passed, 2 skipped, 3 errors | the same 15 (`diff` empty), plus 10 new passing tests |
| candidate's new tests run on base code | 10/10 fail | — |
| candidate with simulated signed amendment on local `origin/main` | 51 failed, 492 passed | 15 + 36 new (M1) |

- **The 15 shared IDs** are environmental and identical in both trees: `lightgbm` is missing, the real-plan author-row check, `/home/dowling` paths, T0 byte-identity fixtures, two `test_t1_g5_tasl` cases, and `test_t1_g5_seal::{test_assembly_traindev_then_test, test_reader_locks, test_seal_server_and_its_log}`.
- **Without `COPYFILE_DISABLE`:** base has 63 IDs and the candidate 64. The extra one is the new amended test (n1).

### Required before acceptance

1. **M1:** Isolate `G._read_main` / `g1b_tasl.REPO_ROOT` in the G.5 test fixtures. Show that the four affected files pass with a signed amendment present on the published ref.

Recommended in the same unit: m1 (two tests), m2 (deviation wording), m3 (note or guard), m4 (assert confinement or soften the sentence). The NITs are optional.

Round-1 verdict: NOT ACCEPTED @ 07f901bf4681ceada55fa623e32069029fceb211

## Delta recheck of round 2 (`07f901bf..16edac36`)

**Commits:**
- `a880484b4`: set the synthetic tar environment before the world fixture
- `7154778e6`: Local review note
- `7adb9b4b0`: isolate the synthetic readings authority and declare the signed JSON encoding (round-2 code commit)
- `16edac365`: Local round-two review note

**Changed files:**
- code: `sweep2/t1_tasl/g5_assemble.py` (constants and cell check only) and `r1/c3/train/p4_phase2.py` (a comment)
- tests: `r1/tests/test_t1_g5_seal.py`
- C15 package: `READINGS_AMENDMENT_DRAFT.md`, `RELEASE_DELTA.md`, `SPEC.md`, `synthetic.py`, `candidate-code.sha256`
- two review notes

I reread every hunk.

### Round-1 findings

| Finding | Status | Evidence |
|---|---|---|
| **M1** test hermeticity | **Closed** | The shared `world` fixture (`test_t1_g5_seal.py:234-237`) now runs `git init` on its repo and patches `G.REPO_ROOT` as well as `S.REPO_ROOT`. `test_trackp_t1_prompt`, `test_t1_d7_diff_b` and `test_trackp_p4_phase2` all import this fixture. The new `test_world_ignores_foreign_published_readings` publishes a mismatched amendment in the parent repository and checks two things: the default reader ignores it, and pointing `G.REPO_ROOT` at the parent STOPs. The simulated-publication experiment below gives identical failure IDs. |
| **m1** untested fail-closed branches | **Closed** | New parametrized cases `no_note` and `non_refuse`. The round-1 surviving mutation (`if False:` at the refuse check) is now caught by `test_amendment_refuses_before_seals[non_refuse]`. |
| **m2** wire encoding not in the signed text | **Closed** | The amendment grammar now requires the exact line `proposal_json: delta_hat "-Infinity", missing_numeric_features null` (`g5_assemble.py:135-142`). The S8 cell must end with `READINGS_CELL_END`, which states the same encoding (`:131-134`, `:258`). The draft, the S8 cell in RELEASE_DELTA and the deviations sentence all carry it. |
| **m3** wire rows from `sft_data.load_table` | **Addressed (documentation)** | RELEASE_DELTA now states that the signed loader returns wire rows and that future numerical G.5 callers must decode after the byte-pin checks. `p4_phase2.py:227` has the matching comment. No guard was added, which is acceptable because the failure mode is fail-closed. |
| **m4** refuse-control confinement | **Closed** | `synthetic.py:34-41` records opened paths under `P.recording()`. It requires at least one `.tar` open and every `.tar` open inside `scratch/synthetic-seals`. The SPEC wording now matches ("every archive read"). |
| n1 `COPYFILE_DISABLE` | **Closed** | `setenv` now runs before `request.getfixturevalue("world")`. The amended test passes on macOS without a global `COPYFILE_DISABLE`. |
| n2 addendum override without its own `refuse` check | Open (NIT) | `g5_assemble.py:856-858` is unchanged. |
| n3 `ValueError` vs `Stop` / n4 in-place decode | Open (NIT) | Unchanged. |

### Simulated-publication experiment, repeated

- **Setup:** I used two throwaway clones at `16edac36` with the origin URL set to an invalid host.
  - **Unpublished:** local-only `refs/remotes/origin/main` = `8bc3669a`.
  - **Published:** a commit on `8bc3669a` that adds the round-2 `READINGS_AMENDMENT_DRAFT.md` with exactly the two stated substitutions. That file's sha256 is `6c7c215694fa2a40a9571b99862ac1ee4e8634e9c8663118d623b83f3ad0ebd8`, the same bytes as the Local simulation. The commit also adds the exact S8 row taken from round-2 `RELEASE_DELTA.md`, with that digest, to the "6 December 2026 (a)" table.
- **Real spec under publication:** `bind_readings` on the real spec and note returns `neg_inf` with that amendment's provenance.
- **Test files:** all ten that import `g5_assemble` or the shared world (`test_t1_g5_seal`, `test_t1_d7_diff_b`, `test_trackp_t1_prompt`, `test_trackp_p4_phase2`, `test_c3_arms_freeze`, `test_t1_features`, `test_t1_g5_addendum`, `test_t1_g5_p11`, `test_t1_g5_tasl`, `test_t1_node_spec_canonical`), plus `test_c3_release`, `test_s9_split_v2_supply`, `test_gate_input_builder`, `test_c3_dataset` and `test_trackp_sft`.
- **Environment:** py3.11, harness9b, `COPYFILE_DISABLE=1`.

| Tree | Result | Failure/error IDs |
|---|---|---|
| base `8bc3669a` | 12 failed, 560 passed, 3 skipped, 3 errors | 15 |
| candidate `16edac36`, unpublished | 12 failed, 573 passed, 3 skipped, 3 errors | the same 15 |
| candidate `16edac36`, simulated publication | 12 failed, 573 passed, 3 skipped, 3 errors | the same 15 (`diff` empty), 0 amendment STOPs |

- **The 15 IDs** are the environmental set listed under round 1, the same in all three trees.
- **Nested scratch:** With pytest `--basetemp` inside the simulated-published clone, the readings, amendment and assembly selection of `test_t1_g5_seal` gave 21 passed and 1 failed. The failure is `test_assembly_traindev_then_test`, the same pre-existing base failure ("missing addenda for mlgym_titanic"), not an amendment STOP.

### Package bindings

- **Hashes:**

| File | sha256 |
|---|---|
| draft | `19f2da7d…4bdb` |
| draft with substitutions | `6c7c2156…ebd8` |
| SPEC | `ecdbd94d…d203` |
| RELEASE_DELTA | `ab349a49…5031` |
| manifest | `9566935e…5a34` |
| authority.py | `23ba9aed…9c7b` (unchanged) |
| synthetic.py | `c01e2d19…4c92` |

- **Manifest:** `candidate-code.sha256` verifies 9/9. The `g5_assemble.py` and `p4_phase2.py` entries were updated, and the other seven are unchanged and still match.
- **No stale bindings:** None of the round-1 hashes (draft, SPEC, delta, manifest, old file digests, old simulated amendment) appear anywhere in the package or the code. No file embeds the draft hash. The draft is bound only through the S8 cell placeholder and the run-time `package.sha256` step. The C15 cell binds SPEC, delta and manifest as placeholders that `authority.py` recomputes.
- **Cell and grammar checks** (programmatic):
  - The S8 cell equals `READINGS_CELL + "`<signed-amendment-sha256>`." + READINGS_CELL_END`.
  - The C15 cell equals `authority.decision()` with the placeholders substituted.
  - The signed draft fullmatches the new grammar.
  - The unsigned draft and a round-1-shaped file without the wire line are both rejected.
- **Unchanged files:** The signed release package (`13badbba84d2bdc3bde000d7095b57f04dc1488dca73fcedce4691aad8de3e96`), PLAN, `docs/r1/authorizations/`, the G.5 spec and addenda, the prior C15 packages, `sft_data.py`, `features.py`, `release.py` and `release_checks.py` are unchanged against base. `git diff --check` is clean.
- **Placeholders the signature still fills:** unchanged from round 1.
- **Synthetic dry run:** I reran `synthetic.py` informally at `16edac36`, with the local-only `origin/main` set to the tip and harness9b. It exited 0:
  - both raw-digest controls STOP
  - both prior cases pass
  - the refuse control STOPs with 0 outputs and 70 archive opens, all inside the generated seal root
  - `neg_inf` passes (96 primary and 12 Forest Cover divergent rows; the synthetic amendment carries the wire line)

  This is not the formal post-publication rehearsal.

### Remaining findings

**MINOR**

- **r2-m1.** No unit test refuses an S8 cell without the new wire clause, or an amendment file whose wire line is altered while the digest matches. I mutated the cell check at `g5_assemble.py:258` to accept any cell that starts with `READINGS_CELL + digest + "."`, and that mutation passes all 16 readings, amendment and leave_out tests. The production check is correct, and the Local simulation exercised it by hand. Suggest adding `no_wire_clause` and `edited_wire_line` cases to `test_amendment_refuses_before_seals`. This is not a precondition for signature.

**NIT**
- n2, n3 and n4 from round 1 remain open.

Nothing found in round 2 goes beyond the card. `p4_phase2.py` changed only by a comment, so its new manifest digest reflects a comment-only edit.

FINAL VERDICT: ACCEPTED WITH MINORS @ 16edac3650b379562ada02844f5d89e08bbe1a4f
