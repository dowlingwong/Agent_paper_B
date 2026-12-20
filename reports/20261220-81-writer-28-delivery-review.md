# local/20261220-81 — Independent technical check of Writer BC-WRITE-20 delivery 8003b7038 (Papers B and C): **ACCEPT**

for: coordinator

## Stated before the work

- **Task ID.** `local/20261220-81` (Tier 2, check once, one verdict; no research runs). Card at fetched `origin/coord/coordinator` `415623ac9fee190bc7693c507fbf5c8714bb8ab5`.
- **Pause and holder.** Checked first and again before delivery: `/Users/wongdowling/Documents/agent_paper_B/.work-edits/paperbc-flow/PAUSED` absent; `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; `STATE.md` names the same holder session, RUNNING. No new Coordinator commit or revocation between start and delivery.
- **Base SHAs.** Research `origin/main` `0202e5bfdb4426bb6f5bf4543879f0a3786c59a6`; `origin/coord/local` `22ad4eeb41257df0f7ff264f5211334d75d9e0f7`; `origin/coord/writer` delivery `8003b7038`. B task tip `c884056b80ef010313324b25809e35b2ac18b00f` (base `4287bc4996a4c4b44ae1d9713591e3ce782691ea`); C task tip `2f3767b55ebd8aa8e683c5f5d80d6fa9a767e3a3` (parent = research main `0202e5bfd`).
- **Queue.** Local `-80` has no addendum after 44 (done in `22ad4eeb4`); `-81` was the first ready card.
- **Next action stated.** Rebuild B (both variants) and C from clean task tips, compare with the delivered PDFs, trace every new or changed quantitative claim to its released record and Science verdict, then check split, anonymity, review labels and hygiene. Done.

## Result (five lines)

- **Builds reproduce.** Fresh README builds of both B variants and the C directory build exit 0. Each reproduced PDF has the delivered byte length, and every differing byte lies inside `/CreationDate`, `/ModDate` or `/ID`. Delivered hashes match the report. Zero overfull boxes, LaTeX warnings, undefined or multiply defined references/citations, errors or BibTeX warnings. Body limits met: B Impact Statement starts on page 9 (8-page body) at 58 and 56 pages; C body 6 pages, 10 in total. TBD counts 4/119, 7/127 and 0/1 match the report.
- **Evidence fidelity holds.** Every new or changed number traces to a released record within its verdict (table below). No invented, unreleased or sealed number found; placeholders stay explicit `TBD`.
- **B/C split and Kev wording hold.** C makes no Kev timing or real-policy claim ("We did not test whether Kev can identify these decisions"; Kev appears only as a proposed predictor). B reports no C result as B evidence; its simulated review says "Paper C owns those comparisons. No Kev timing result exists."
- **Anonymity, review labels, hygiene hold.** "Anonymous Authors", no author/title metadata, no link annotations, no acknowledgements, no self-citation, only the template placeholder email. Both simulated reviews are labelled simulated with no external review. No stray ref, index change or tracked change in the shared checkouts; research repo still 20/20 local branches and 281 worktrees, as the Writer reported.
- **Three non-blocking notes (N1–N3 below);** none changes the verdict.

## 1 · Builds

| Draft | Delivered SHA-256 (= report) | Reproduced SHA-256 | Bytes | Differences | Pages | Body |
|---|---|---|---:|---|---:|---|
| B observed non-pass | `0b3f2cfd3d81a34bb0eef2cd9fa77c128a7acb54aadb8e91b8f2e53d7acc30b6` | `3e5a94b280633bbe37c98e5e1e6dee4a7c49a65b827fd983547d995719bd412c` | 610,928 | 6 runs, all date/ID | 58 | 8 |
| B hypothetical pass | `d0c491b44b814bcf7c44d37f2e66429d073e54aca4eefc213650d1ea924ce0ff` | `3eb23c4c75cba487407c1dbd0a09749a0d0ab5379a79e50f71625e55d668c74e` | 598,168 | 6 runs, all date/ID | 56 | 8 |
| C integrated (`anonymous.pdf` at `2f3767b55`) | `0ff32a2f112776b5f0b969a57fe69d278df7c08acc41a10cc9bbeaaff24a3808` | `298cb6eafbf7915ea5872f9552680ad4aeebf06a2080e1d677e87df64c71efbe` | 241,671 | 10 runs, all date/ID | 10 | 6 |

B: `git clone` of `paper_B_manuscript` into `$TMPDIR`, detached at `c884056b8`, the two README `latexmk` commands (`-usepretex=\def\DraftGatePassed{}` for the pass variant). C: `git archive 2f3767b55` of the directory, `latexmk -pdf` as in its `REVIEW.md`. The logs show underfull boxes only. Evidence: `20261220-81-writer-28-delivery-review/checks.log` (from `run_checks.py`, `pdfcheck.py`).

## 2 · Evidence fidelity

**B (8 files, +29/−12 against `4287bc499`).**

| Claim | Source | Verdict |
|---|---|---|
| Decision − Pred utility −0.00065 [−0.00833, 0.00954] on 940 rows (new sentence in `limitations.tex`; already in Table 7 at base) | `coord/coordinator:reports/20261217-l1-m1-reading/recompute-output.txt` L42 `utility Kev 0.0001 - Kev 3e-05 -0.00065 [-0.00833, 0.00954]`; RECORD §3 −0.0007 [−0.0083, 0.0095]; Science `20261217-b-l1-m1-development-reading-v1` ACCEPT, limited | Match. The interval includes zero, and no equivalence is claimed. The ruling's interval limits (starts resampled within tasks, fits fixed, no adjustment) are stated beside Table 7 (`development.tex` L30). |
| 0.00473 [0.00323, 0.00619]; −0.0590; 0.0224, 0.0222, −0.0556 on 535; 1,201/2,141; 405/535 | Same record, recompute L30–47; ruling handoff items 1 and 3 | Match (unchanged numbers; reworded "unresolved" → "inconclusive") |
| Gate non-pass; 0/8 and 0/5; +0.231 [+0.028, +0.433], Holm 0.129; 126 starts; 20 runs / 80 calls | Local -62 trace (`3bb7b8441`, accepted 18 Dec) against `analysis.json` at `bb4ab18d3` | Unchanged and retained |
| "Its cap of 20 runs permits up to 80 proposals" (`app_design.tex`) | `setup.tex` L10, `method.tex` L34, `\LoopCalls`=80 | Match |
| "An independent AI check reproduced the three main derivations" / "all six derivations, including the three changes"; `docs/proof-checks.md` "Local independently checked all nine rows" | Local -62 rows B1–B3 and C1–C6 at manuscript `19e8ddf0b`; `theory.tex`, `appendix.tex` and `app_theory_main.tex` have no statement change from `19e8ddf0b` to base `4287bc499` | Match. Coordinator spot checks stay `TBD`. |
| New "contextual bandit" paragraph; contrapositive with "fixed price, horizon and feasible actions" | Theorem `thm:reduction` assumes N slots, fixed g and feasibility at every history | Consistent with the theorem; no new mathematical claim |

**C (new: `main.tex`, `switches.tex`, `development.tex`, `details.tex`, `derivations.tex`; `exact-controls.tex` one wording line; `decomposition.tex` and `sgddl_pilot.tex` unchanged from main).**

| Claim | Source | Verdict |
|---|---|---|
| Waiting beat all five ToySGD controls (0.01305 vs 0.01200 first eligible); OneMax exact tie 0.01048; Table 5 all rows (calls 0.71416/0.93750 …, rolling 6.65287/3.00000) | `docs/r1/reports/paperc_exact_controls_20261217/score/REPORT.md` L104–112; Science `20261217-c-exact-controls-result-v1` ACCEPT, limited | Match. Every handoff item and caution is applied (superiority "only against these five controls", OneMax as a known window with ~96 % agreement = 0.39459/0.41121, harmful 12.5 % / 27.1 %, 6 rolling losses and 7 ties). |
| Q2 0.00226 vs 0.00148; 0.00677 vs 0.00566 | Same REPORT L118–121 | Match |
| Synthetic joint test failed; null control harm; Figure 2/Table 3 fitted gains 127.52 [120.48, 134.56], 442.09 [439.18, 445.00], −5.14 [−14.78, 4.51], −463.51 [−484.53, −442.50] millionths; 11 gains / 21 losses; all 32 | Published outline `README.md` at main (gains ×10⁶: +0.000128 [+0.000120, +0.000135] …), result review 13 Dec | Match (unit conversion exact at displayed precision) |
| Frozen reproduction: 2,623 comparisons, 2,252 passed, 371 discrepancies explained post hoc, comparison remains failed | `decomposition.tex` unchanged from main; Science `20261219-c-repro-result` (specification ambiguity) | Unchanged; 2,252 + 371 = 2,623 |
| Digits: 889/1,200 (74.08 % [71.18, 76.79]); 24 roots, 48 pairs, 96 branches; +0.000168 / +0.001114; Table 4 (15/1/11/15/0); 14 of 24 < 16; 11/3/1; STOP retained | `e2_a03_result_20261203/RECORD.md` L68 and `PAPERC_CORE_E2_A03_READOUT_REVIEW_20261203.md` L11; `paperc_digits_e2_fork_20261206/RESULT.md` L80, L91; published README §"Why the digits study stopped" | Match; "We stopped before testing it on new searches" |
| SGD-DL feasibility paragraph | `c_sgddl_pilot_20261219/C_SGDDL_PILOT_RESULT_SCIENCE_RULING.md` handoff | Verbatim. The new setup sentences match `STAGE_REQUEST.md` L7–12 and L95 (45,000/5,000, five prefix epochs at 0.001 or 0.01, actions 0.001/0.01/0.05 then 0.01 to epoch 10, score 20) and the ruling (0.241780 → "0.242 GPU-hours", ≥ 18 roots, nine-column rank). |
| Memory boundary (appendix): 1,536 context, 2,176 vs 2,208 MiB, one of two further seeds, 16 attempts, 0.0308 GPU-h, unreplicated | `paperc_eint_cap_check_20261130/RECORD.md` L11–17, L43–60 (0.030833 by lease) | Match |
| Appendix B "received an independent AI check. A separate spot check remains open." | `derivations.tex` = Local -72-checked `theory.tex` (main `66f9a4c13`) minus status labels and the results block; no statement or equation changed | Match |

## 3 · Notes (non-blocking)

- **N1 · Hygiene.** The isolated build left an untracked scratch directory `/Users/wongdowling/Documents/agent_paper_B/.claude-worktrees/paper_B_manuscript/.writer-20261220-28/article` (932 KB) in the shared manuscript clone. That clone has no tracked change, no new ref (newest ref dated 19 Dec), index mtime 16 Dec, HEAD `5cc66c5d7` on its local `main`. It joins several hundred older untracked Writer directories there. The Writer report names only the Writer-home receipts. Removing it is optional cleanup for the Writer or owner; I removed nothing.
- **N2 · B/C overlap (already an open author decision).** The finite verification example (32 cases, 9/16 vs 3/8, prices 1/16 and 1/8) appears in B `theory.tex` (unchanged, supplement `verification.md`) and as C §4 results. No C result is presented as B evidence. The shared example belongs in the author's pending overlap statement, which the Writer report retains as an author decision.
- **N3 · Recorded limits.** The B Coordinator spot checks (`TBD` in `app_theory_main.tex` and `appendix.tex`) and the C spot check ("A separate spot check remains open") stay open under R1-PROOF-POLICY. This check does not substitute for them. The C AI-disclosure `TBD` needs author confirmation.

## 4 · Slots, limits, jobs

- **Zero local branches created**; research repo 20/20 local branches, 281 worktrees before and after. No worktree added, removed, pruned or detached. B clone and builds in `$TMPDIR/l81` (outside the shared repo); C exported by `git archive` into this worker's `.scratch/local-81/`. Report slot `.scratch/local-report-20261213-90-storage-inventory` passed `tools/worktree_budget.py --check-reuse` (git checks passed, HEAD `28314ae40`). Because the sandbox cannot write other slots' worktree metadata, the report commit was made with plumbing (`hash-object`/`mktree`/`commit-tree`) on parent `origin/coord/local` `22ad4eeb4` and pushed by SHA without force. No dependency on any checkout.
- **Inherited temporary local name** `mac-screen-arff-content-20261127` at `cb684870f939eec3a32b499a11a6bcce44d4dd57` (this worker home), with its 5 modified `sweep2/t1_tasl/g5_*.py` files and 12 untracked 27 Nov files: preserved untouched, not released; remaining dependency is Coordinator collection of that work.
- No remote job, compute, protected read, budget or attempt used. Tier 2 independent check only; no code changed, so no suite applies.

## 5 · Next

Coordinator technical acceptance and publication of B `c884056b8` and C `2f3767b55`, and the manuscript pin update. Open author items are unchanged: disclosure, overlap (N2), byline. Local continues with the next ready card.
