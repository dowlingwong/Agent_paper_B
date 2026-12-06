# local/20261206-03 — T1: `neg_inf` divergent reading by the code-amendment route (Paper B, FIRST priority)

R1-T1-DIVERGENT-READING-B (`main` `8bc3669a`; author, 6 Dec). Context: STOP record `docs/r1/reports/t1_traindev_release_rerun_20261205/STOP_RECORD.md`
and the independent review `T1_TRAINDEV_RELEASE_RERUN_STOP_INDEPENDENT_REVIEW_20261205.md` (section "Readings and amendment scope"). Build one reviewed unit:
1. Executable change: `bind_readings` and `verify_evidence`/integrity take the campaign-divergent reading from a separately signed **readings
   amendment** file (new path; exact key/line grammar; fails closed when absent, duplicated, unsigned or mismatched), leaving the G.5 spec, main and
   addendum notes, and all seals untouched. Without the amendment the behaviour stays `refuse`.
2. Under `neg_inf`: campaign-divergent proposals tabled with Δ̂ = −∞ (executed, never kept), audit label row kept. Audit every consumer of the T1
   table (SFT reader, gate input builder, A2/oracle, labels, d3 analysis, release) for strict-JSON handling of `-Infinity`; fix or prove each.
3. Tests: refuse default; neg_inf with the signed amendment; absent/duplicate/altered amendment STOP; integrity agrees with assembly; consumer tests.
4. Revised C15 synthetic re-coverage spec (new directory) with a positive case containing campaign-divergent proposals and a `refuse` control; new
   candidate-code manifest and FIX_BASE placeholders.
5. Release-package delta (separate file; keep the signed package byte-identical), the exact readings amendment text, and the proposed PLAN row(s)
   amending R1-G5-SIGNATURE S8 and binding the new pins + revised C15 spec — for one author signature.
No sealed read. Independent tier-E review of the code; the coordinator runs the full suite base vs merge.

## Round 2 (6 Dec; independent Claude review `review-20261206-03-t1-neg-inf` @ 52a15271: NOT ACCEPTED @ 07f901bf, code 7276496e sound)
- **M1 (major, test-only):** `bind_readings` reads `docs/r1/PLAN.md` and the amendment from the real checkout's `origin/main` on every call; the
  `world` fixture (`r1/tests/test_t1_g5_seal.py:218-234`) patches only `S.REPO_ROOT`, not `g1b_tasl.REPO_ROOT`, and `read_main`'s default is bound at
  definition. Once the signed amendment is published, 36 tests fail (reproduced: 15 → 51; test_t1_g5_seal 11, test_t1_d7_diff_b 15,
  test_trackp_t1_prompt 13, test_trackp_p4_phase2 1). Isolate `G.REPO_ROOT` / `_read_main` in the G.5 fixtures, and add a test that runs the suite's
  G.5 paths against a simulated published amendment.
- m1: test an amendment over a non-`refuse` original reading (g5_assemble.py:258) and `note_path=None`.
- m2: the wire encoding (Δ̂ as the JSON string `"-Infinity"`, NaN features → `null`) must be stated in the readings amendment text and the S8 cell the
  author signs, not only in RELEASE_DELTA (this changes the draft hash — update the delta/SPEC bindings accordingly).
- m3: add a guard or note in `sft_data.load_table` for undecoded G.5 rows. m4: assert in `synthetic.py` that the refuse control's reads stay
  within generated seals. Nits n1–n4 at your discretion.
Report the new tip; the coordinator routes the same reviewer for a delta recheck and reruns the full suite, including a run against a simulated
published amendment.
