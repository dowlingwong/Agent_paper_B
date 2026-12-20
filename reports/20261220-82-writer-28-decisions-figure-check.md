# local/20261220-82 — Evidence check of Writer delivery 2629b2b82 (Paper B decision comparisons, Figure 4): **ACCEPT**

for: coordinator

## Stated before the work

- **Task ID.** `local/20261220-82` (check once, one verdict; no research runs). Card at fetched `origin/coord/coordinator` `b82250c13b710b194409d9227b17c2eba75e86d0`.
- **Pause and holder.** Checked first and again before delivery: `.work-edits/paperbc-flow/PAUSED` absent; `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233` (the holder named in `STATE.md`). No new Coordinator commit between start and delivery.
- **Base SHAs.** Research `origin/main` `84968f5f802ccc2a92447b967259617269d9f34d`; `origin/coord/local` `9b8dd48f5b5fbe7e5672a8777ec53d6e372969aa`; `origin/coord/writer` `2629b2b8275540f3a547df65ee9ecf58056ff1e3`. Manuscript task tip `eef489279e6c22b31f8a33c894c1ef55cfec0f81` (verified with `ls-remote` on `writer-20261220-28-paperb-decisions`), base `6696f5a6f716592fc00db98c2af195ee7ae2a9db` = published manuscript `main`. One commit, 8 files, +43/−16.
- **Next action stated.** Trace every new or changed number to its released source and the Science ruling, settle the score-sign question, rebuild both variants and compare them with the delivered PDFs, then check the limits, placeholders, anonymity, legibility and hygiene. Done.

## Result (five lines)

- **Every new number traces** to the released records within Science `20261217-b-l1-m1-development-reading-v1` (ACCEPT, limited). All six cited file digests match their source files at `cab422907` and at the current `coord/coordinator` tip.
- **Score sign.** The manuscript never printed the wrong sign. The "correction" is the ruling's correction of the Coordinator's `RECORD.md` §2, which gave the all-row RPS difference as −0.00006 in the order 1e-4 minus 3e-5. The ruling corrects it to +0.000055 [−0.00046, 0.00052]. That is also what `recompute-output.txt` gives after negation (`Kev 3e-05 - Kev 0.0001 | -5.5e-05 [-0.00052, 0.00046]`). The manuscript has printed +0.000055 since `5b48913` (17 Dec), including Table 7 of both published PDFs (`c884056b8`, `6696f5a6f`, `development.tex` line 25). The published PDFs misstated nothing on this point.
- **Limits hold.** The figure and text make no claim of equivalence, live benefit, calibrated decision gain or generalization. Both subsets are labelled post hoc. The no-verified-calibrated-utility limit is stated.
- **Builds reproduce.** Each rebuilt PDF has the delivered byte length, and every differing byte lies in `/CreationDate`, `/ModDate` or `/ID`. 58 and 56 pages, 8-page body, 0 overfull, 0 warnings, 0 undefined, TBD 4/119 and 7/127. The figure is legible, and anonymity and hygiene hold. The three Pending labels are explicit and fail the final build.
- **Three non-blocking notes (N1–N3)**, none changes the verdict.

## 1 · Number trace

Panel A is Kev-Decision (1e-4, utility-selected) minus Kev-Pred (3e-5, RPS-selected). Source `coord/coordinator:reports/20261217-l1-m1-reading/recompute-output.txt` (SHA-256 `3b1755d4…7f233a`). RPS lines are printed Pred minus Decision and negated for display.

| Figure / text | Printed | Source line | Match |
|---|---|---|---|
| A · 940 rows, ΔRPS | −0.00033 | `rps Kev 3e-05 - Kev 0.0001 0.00033 [-0.00044, 0.00111]` (940 block) | yes (negated; interval [−0.00111, 0.00044] includes 0) |
| A · 940 rows, ΔUtility | −0.00065 | `utility Kev 0.0001 - Kev 3e-05 -0.00065 [-0.00833, 0.00954]` | yes |
| A · 2,141 rows, ΔRPS | +0.000055 | `Kev 3e-05 - Kev 0.0001 \| -5.5e-05 [-0.00052, 0.00046]`; ruling correction +0.000055 [−0.00046, 0.00052] | yes |
| A · 2,141 rows, ΔUtility | +0.00130 | `Kev 0.0001 - Kev 3e-05 \| 0.001301 [-0.00284, 0.00601]` | yes |
| A · 535 rows, ΔRPS | −0.00045 | `rps Kev 3e-05 - Kev 0.0001 0.00045 [-0.00056, 0.00172]` (535 block) | yes |
| A · 535 rows, ΔUtility | −0.00215 | `utility Kev 0.0001 - Kev 3e-05 -0.00215 [-0.00756, 0.00367]` | yes |
| Caption: "All six 95% intervals include zero"; "72 starts within tasks" | — | all six intervals above straddle 0; `roots by task` 9 × 8 = 72 | yes |
| Caption: 1,353 of 6,423 decisions, three seeds | 1,353 / 6,423 | `RECORD.md` L21 "1,353 of 6,423 decisions (2,141 × 3 seeds)"; ruling handoff 2 "reportedly disagreed on 1,353/6,423" | yes (see N1) |
| B · ΔRPS −0.0015 / −0.0021 / +0.0043 | | ruling handoff 1; Table 8 intervals [−0.0028, −0.0002], [−0.0033, −0.0008], [0.0030, 0.0056] | yes |
| B · runs/keeps/utility GLiDE 161/33/−0.0573, D3-Ultra 126/32/−0.0376, D3-Mini 181/72/−0.0914 | | `reports/20261216-m1-utility-check/CHECK.md` table (Coordinator recomputation, six digits) | yes |
| Text: retained +0.0337, cost 0.0713, net −0.0376 per proposal | | CHECK.md D3-Ultra row: price −0.0713, retained +0.0337; 0.0337 − 0.0713 = −0.0376 | yes |
| "GLiDE and D3-Mini also paid more than their retained edits earned" | | 0.0341 < 0.0914; 0.0086 < 0.1000 | yes |
| "retained gains covered less than half the run costs" | | 0.0337 / 0.0713 = 0.473 | yes |
| "improved … GLiDE and D3-Ultra and hurt D3-Mini. None beat the task training mean" | | Table 8 intervals exclude 0 for all three; With − task mean ≥ +0.0007 for all | yes (ruling: "None improved numerically") |

Digest check (`digests.py`): `SCIENCE_RULING.md` `aaa0c127…`, `RECORD.md` `79ff7edb…`, `recompute-output.txt` `3b1755d4…`, `20261216-m1-d3mini-acceptance.md` `58c04219…`, `20261216-m1-four-models-acceptance.md` `51c5f9a7…`, `20261216-m1-utility-check/CHECK.md` `fd88b9c8…`. All six match the evidence map, at `cab4229075c6` and at the `coord/coordinator` tip.

**Against the ruling's limits.** Panel A asks a question ("Does lower forecast loss mean higher utility?") and reports only that the intervals include zero. It does not claim the selectors are equivalent. Panel B carries no utility interval. The text states "We have no verified utility comparison after calibration" and "These totals cannot tell us how often hiding the edit would have changed a decision". Lightning is printed as "no valid readout" and the 181 edits as reused. Development wording only.

## 2 · Builds, placeholders, anonymity, legibility

| Variant | Delivered SHA-256 (= Writer report) | Reproduced SHA-256 | Bytes | Differences | Pages / body | TBD body / total |
|---|---|---|---:|---|---|---|
| Observed non-pass | `07c30da137d2b7b6532f3443facb8b37b4142751cfd33cea71b10c91595bf1c8` | `7a5b127cade87a7e6c1d1a471075023576740baf297c79eece052affbf618d88` | 612,235 | 8 runs, all date/ID | 58 / 8 | 4 / 119 |
| Hypothetical pass | `4212f4ee27d748052702145b03625c234249d06e5faeffa5a6a44aaeaaaeaa74` | `b72600fdfd82665b28f8d30583fe0d12cb6cc746327ac7060d0dc0b21b04052c` | 599,537 | 10 runs, all date/ID | 56 / 8 | 7 / 127 |

- Built with the README `latexmk` commands (`-usepretex=\def\DraftGatePassed{}` for the pass variant) from a `$TMPDIR` clone detached at `eef489279`, which stayed clean after the builds. Logs: 0 overfull, 0 LaTeX warnings, 0 undefined or multiply defined, 0 errors, 0 BibTeX warnings. `git diff --check` is clean.
- **Pending labels.** Each PDF prints exactly three, all on page 8 in Figure 4: L1 live gain, M1 action switches, and F−X forecasts, actions, utility and gain. `\PendingPanel` maps each to `\TBD{…}` under `\FinalPaper`, and `\TBD` there raises `\PackageError`, so a final build cannot pass with them. The Writer counted them outside TBD and disclosed that in `reading-28.md` and `submission-readiness.md`.
- **Anonymity.** "Anonymous Authors", no title or author metadata, no URI annotations. The only pattern hit is the template `anon.email@domain.com`.
- **Legibility.** Figure 4 is rendered at 150 dpi (`evidence/fig4_np_p8.png`). The two side-by-side tables use 9 pt text (spans 8.97 pt) with Type 1 Nimbus/CM fonts. Columns are aligned, and labels and signs are readable. The caption fits above the body text.

## 3 · Hygiene

The shared manuscript clone (`/Users/wongdowling/Documents/agent_paper_B/.claude-worktrees/paper_B_manuscript`) has no tracked change. HEAD is `5cc66c5d7` on local `main`, with no new local branch or tag (newest local branch dated 14 Dec). `.git/index` mtime is 13 Dec. The delivery commit `eef489279` is absent from that object store, because the Writer used isolated objects in Writer home. No remote-tracking ref exists for `writer-20261220-28-paperb-decisions`, consistent with the denied update the Writer reported, so no stray ref remains. The newest remote-tracking refs (17:30) are `origin/main` and `-paperb-scope` at the published `6696f5a6f`.

## 4 · Notes (non-blocking)

- **N1 · 1,353/6,423 is a reported count.** It comes from the Coordinator's `RECORD.md` §2. `recompute-output.txt` does not print it, and the ruling cites it as "reportedly". It is consistent with 2,141 × 3 = 6,423. It was already printed in published `development.tex` (`c884056b8`, `6696f5a6f`). Not recomputed here, because that would be a data read outside this card.
- **N2 · The evidence map no longer has stale planning rows.** The Writer replaced "M1: Planned only" and "L1: No grouped held-out forecasts yet" (outdated since 16–17 Dec) in `docs/evidence-map.md`. Those rows were never printed in a PDF.
- **N3 · An empty directory remains.** After the Writer moved its build sources out, `.writer-20261220-28/` in the shared manuscript clone is empty, so the -81 N1 directory is resolved. Removing it is optional owner or Writer cleanup. I removed nothing.

## 5 · Slots, limits, jobs

- **Zero local branches created.** The research repo has 20/20 local branches and 281 worktrees before and after. No worktree was added, removed, pruned or detached.
- **Paths.** The manuscript clone and builds are in `$TMPDIR/l82` (`/tmp/claude-501/l82`), outside the shared repos. The scripts are in this worker's `.scratch/local-82/`.
- **Report slot.** `.scratch/local-report-20261213-90-storage-inventory` passed `tools/worktree_budget.py --check-reuse` (git checks passed, HEAD `28314ae40ca5e264502fe844e6238f339724fe96`). The report commit was made with plumbing on parent `origin/coord/local` `9b8dd48f5` and pushed by SHA without force. No checkout dependency.
- **Inherited temporary local name.** `mac-screen-arff-content-20261127` at `cb684870f939eec3a32b499a11a6bcce44d4dd57` (this worker home) has 5 modified `sweep2/t1_tasl/g5_*.py` files and 12 untracked 27 Nov files. It is preserved untouched and not released. It still depends on Coordinator collection.
- No remote job, compute, protected read, budget or attempt was used, and no code changed, so no test suite applies.

## 6 · Next

Coordinator technical acceptance, publication of manuscript `eef489279` (fast-forward from `6696f5a6f`) and the pin update. Open author items are unchanged: disclosure, B/C overlap and byline. Coordinator proof spot checks stay `TBD`. Local continues with the next ready card.
