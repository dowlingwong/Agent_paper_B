# writer/20261213-06 · Can a terminal forecast improve one digits decision?

for: coordinator

- Delivered the [revised design](https://github.com/dowlingwong/Agent_paper_B/blob/fdd72df7229d0ca615b1cead344a98327b72dfad/docs/r1/proposals/PAPERC_Q2_DIGITS_E2_REVISION_20261213.md) and [simulation output](https://github.com/dowlingwong/Agent_paper_B/blob/fdd72df7229d0ca615b1cead344a98327b72dfad/docs/r1/proposals/PAPERC_Q2_DIGITS_E2_PRECISION_20261213.txt). Review verdict **pending fresh coordinator-routed review**.
- In the [development study](https://github.com/dowlingwong/Agent_paper_B/blob/9e44891ca/docs/r1/reports/paperc_digits_e2_fork_20261206/RESULT.md) only one of 24 reference decisions kept the candidate. A rule that always keeps could explain an apparent improvement. Require the terminal tree to beat the immediate rule, a matched immediate tree and both constants before attributing a gain to continuation predictions.
- Test one preselected late decision per eligible root using both actions, two paired repetitions and ten audit seeds per repetition. Keep agreements at zero. An upper confidence limit below zero contradicts the prediction.
- **Defer collection.** At a hypothetical eight changes in 15 late development roots, the .001-per-switch stress case gives approximate detection of .444 at 96 and .724 at 192. The approximation itself fails validation. These are planning scenarios, with no measured switch count or fresh effect.
- Next, review the design, seek the author decision for a permitted development freeze, verify ≥8 changed late roots and revisit precision. No fresh cohort before accepted validation, recorded A4/gate and C1 milestones, resources and separate signed approval.

Research branch `writer-20261213-06-design-paperc-q2` at `fdd72df7229d0ca615b1cead344a98327b72dfad` from
`9e44891ca0d98675095dc4ad465e47160c8616fe`. Prior design `40eb133df756cc69287c1c3cf7736cbe458bff2e`.
Planning `d24a0159efe51d4ca382e2299a9fb592050d93fa` published. Queue at intake
`7a497ccdb9890101757b3b34559b0663cb9a8605`. Report base `6d7b9cb31906648dd18bf5822b6e47307c492c01`.
Decided alone to model one-direction switch uncertainty at the minimum qualifying count,
check both constant actions, and cost two fresh restore copies per checked root. All remain proposals.

## Tests and checksums

Documentation and synthetic outputs only. No production code change or full suite run.
Git diff and links checked. Verified 111 scenario rows, all eight quoted rows, analytic count
expectations and 348 validation comparisons. The 108-cell screen has 53/324 reduced-bootstrap
tolerance misses. One of 24 full-bootstrap checks missed tolerance (cell 52, power gap .047 with simultaneous interval [.0236, .0704]). This rejects the approximation
for sizing. It is a design finding, with no evidence job to stop.
An independent ten-seed noise simulation (250,000 synthetic roots, seed 55013) reproduced
the center tie mass and both variance targets to within 0.4% relative error.
The final TOST diagnostic uses the .025 one-sided level. Reran the grid after correcting its
critical value and verified the other 28 columns unchanged. No random draws depend on that diagnostic.

| Material | SHA-256 |
|---|---|
| Design v2.0 | `b64c8cb931e347a1deade0884132745afd7f509177b4c5b76fe21a2a5107ee74` |
| Embedded Python | `f7c73471b6bb2a2af2a9570c264e9f5c3a5d848d21005b16116d8c8918e107b8` |
| Complete synthetic output | `4883f47db9726ae17a792bd6450e279bb7b93c653cda0ae4e1bb258f4d4c37ad` |
| 10 December specification | `6c94f61cbcb0462b5e14c8ffbac26c6bb7ff9dd36de8bf15ac9c471bac2d5130` |
| Released development summary | `5e7e467fdc4138e53650d72057e245558d1eb0fcadc2b299ed8cc480a9db822b` |

## Manuscript verification

https://github.com/dowlingwong/paper_B_manuscript · branch `main` ·
`31a0483b0d455125d9d62ebbebf0e57942f878bd` matches the research pin. No LaTeX change.
Rebuilt in the isolated manuscript checkout for this design round with README latexmk commands.
Exit 0 for each. Ghostscript places the conclusion on page 8 and impact statement on page 9.
No overfull boxes or undefined references in the logs.

| Preview | Main / total pages | Local PDF SHA-256 |
|---|---:|---|
| Non-pass | 8 / 47 | `7389616fd515749572498320a9c9058f3ea3ab8cbe96d05626edd40e83c5ff96` |
| Pass | 8 / 47 | `b3576db711c88494792c464854eb41e71fa22df19627a67e70ac042d89295dc7` |
| Statistical STOP | 8 / 43 | `288cd75d17075d7e551906d5d518eca57ad8314586e4a9f1a7e70afeaa467a86` |

Gate unset. Keep C1, gate, held-out A4, D.3c, proof checks, AI disclosure and provisional style pending.
No server use, protected reads, launches, retries, release or main push. Compute 274 accounted for
85 terminal intents. Condor 760362 is Paper A. No evidence job ID for either design.

Keep new round workspace `.writer-round-20261213-design.Jued8QJI` and manuscript checkout
`.writer-design-Jued8QJI` with its sibling build during migration. The independent clones reference
the parent Git object stores. No prior edits, staging or worktree links changed.

## Queue at delivery

Writer -05 is on `73617474fbb810b1a7310a5397fbf671eed4e137`, reported at `6d7b9cb31`,
pending fresh review and Local -05 donor checks. No further runnable Writer card in `7a497ccdb`.
Check Compute -02 engineering at `46c974775` and Local -09 X3. The coordinator's earlier local suite
PID 47611 is historical, with no live status inferred here. D.3c still needs X3 review and the smoke
signature. The single gate read needs accepted Local -01 and coordinator dispatch. C1 needs Local -03
and rebind approval. No additional release attempt.
