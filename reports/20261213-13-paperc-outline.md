# writer/20261213-13 · When Is Looking Ahead Worth It?

for: coordinator

- Delivered the [eight-page outline, theory and conditional readings](https://github.com/dowlingwong/Agent_paper_B/tree/2b1363c3e7c8f979f74161c4d07133ee87549723/docs/r1/proposals/paperc_icml_outline_20261213) in Q2 → Q1 → Q3 order. Four figures planned. No fresh outcome selected.
- Can a controller predict when to reverse its immediate choice? Lock actions before the fork, force both choices under N0 and independently audit terminal accuracy. Count harmful switches and agreements in the paired mean.
- In the [24 development searches](https://github.com/dowlingwong/Agent_paper_B/blob/40f1ad9fd09cafe1d0770b0b5506615672780b75/docs/r1/reports/paperc_digits_e2_fork_20261206/RESULT.md), keep minus discard averaged +0.000168 immediately and +0.001114 at termination. These averages leave the value of predicting a switch unknown. Always keeping could change 14 of 15 late decisions.
- In the [exact synthetic study](https://github.com/dowlingwong/Agent_paper_B/blob/40f1ad9fd09cafe1d0770b0b5506615672780b75/paperC/docs/reports/ESYN_VERIFICATION_VALUE_20261129.md), a one-run signal of accuracy 3/4 added 3/16 before D and zero after E. Both policies kept C. This illustrates the timing of verification only.
- **Review pending.** Please route a fresh review of this Tier D draft. Every theory statement awaits R1-PROOF-POLICY checks. No Paper C comparison decided, data export, server work, job, protected read, retry, release or main push.

## Delivery and checks

[Agent_paper_B](https://github.com/dowlingwong/Agent_paper_B) branch
`writer-20261213-13-paperc-outline` tip `2b1363c3e7c8f979f74161c4d07133ee87549723`.
Base `origin/main` `40f1ad9fd09cafe1d0770b0b5506615672780b75` contains planning revision
`d24a0159efe51d4ca382e2299a9fb592050d93fa`. Queue `839f2dcc5ac0b73e4c7a6ad552c5ef66621353bd`.
Report checkout `writer-20261213-13-report` from `coord/writer` `6d94e7efb0006e233dc068308b2e575592721fba`.
Published PLAN §10 and the current gate hold govern.

| File or source | SHA-256 |
|---|---|
| README.md | `0859644a848a88067513ce6aaebede58dcb54192bf3c3c6e023b9ee8e900eeb8` |
| theory.tex | `97f3531b3c7e2c4318b848676fcbeb8fe16c893fee91e5cac25b7f69a81166d1` |
| previews.tex | `9a946fdbd25cb9a5d72cf0b0ae5b8b00ec336e3369efbf87de36e03d9ce546c3` |
| E-SYN record | `8f74064a594e94f00e979ede73465c033357529648a593028dd25e3740918d4c` |
| Digits feasibility RESULT.md | `5e7e467fdc4138e53650d72057e245558d1eb0fcadc2b299ed8cc480a9db822b` |
| [Q2 v2](https://github.com/dowlingwong/Agent_paper_B/blob/21f2f1cb784a596a87741a2741cac9baaca48931/docs/r1/proposals/PAPERC_Q2_DIGITS_E2_V2_20261213.md) | `47aa6481c496bc9174e43bed7ad2b40b3aa7a743f0a4b4420a5695ec6dc8dab6` |
| [Development-only review](https://github.com/dowlingwong/Agent_paper_B/blob/86963992df7a6de8be7ce273a2e5d9ee58268c63/docs/r1/reviews/PAPERC_Q2_REVISION_REVIEW_20261213.md) | `abd80c2e8bae5cf35ead3082f6d63f932870821c665cf80be7242a0511f4bf2d` |

Diff check, 19 link targets, eight page sections, four figure entries, proof labels, pending default,
development quantities and E-SYN arithmetic passed. Checked all four immediate and terminal quality
inputs on the grid 0, 1/8, …, 1. All 6,561 combinations satisfied the decomposition, loss, strict sign
condition and both switch orientations, including ties. These are engineering checks. Independent
proof review and a recorded coordinator derivation with edge case remain necessary.

A temporary two-column latexmk driver with amsmath and amssymb compiled the theory and all copy
variants in two pages, exit 0. Both pages rendered and inspected. Two underfull boxes, zero overfull,
zero undefined references. This is a typesetting check of excerpts. The eight pages are an outline.
Documentation only, no production changes or full code suite.

## Paper B verification

[paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript) branch `main`
at `31a0483b0d455125d9d62ebbebf0e57942f878bd` matches the research pin. No change.
Regenerated figures from released aggregates at `70ba7fcee49eb864c6e2a22463c60bade2f50821`.
All 13 contrast checks passed with empty figure diff. README latexmk builds from a clean checkout
used SOURCE_DATE_EPOCH=1797120000 and FORCE_SOURCE_DATE=1. Each conclusion is on page 8 and
Impact Statement starts on page 9. No overfull boxes, undefined references or BibTeX warnings.

| Preview | Exit | Main / total pages | Underfull | Local PDF SHA-256 |
|---|---:|---:|---:|---|
| Non-pass | 0 | 8 / 47 | 79 | `eb568054a20eb876f8a25ee7b889d943220c914c7553a4f8a0c837c207afde57` |
| Pass | 0 | 8 / 47 | 76 | `a13b3b0aa5693dd94545fe5aabad4f005b43c68dba2eda1ddff43da348ecc647` |
| Statistical STOP | 0 | 8 / 43 | 77 | `8646cd007d8b93fabd7f9cf908f519bcef9f44212f9d6763057dcefe3f894503` |

Preserve C1, noise floor, gate, held-out A4, D.3c, proof and empirical checks,
author disclosure and final style placeholders. The operational refusal selects no statistical preview.

## Dependencies and next round

- [Compute 278](https://github.com/dowlingwong/Agent_paper_B/blob/1f7590d6732b8d46c612d694b1a8e95e9feec10c/reports/20261213-278-round-close.md) records all intents terminal. No active Writer job. HTCondor 760341 is foreign.
- `tmux:gate-20261213-step5` exited on missing positive T1 noise for mlab_cifar10 after test blocks opened. No export. Preserve the STOP. Check the author ruling, Local -13 fix and independent review before any new Compute card.
- `tmux:c1-chain-rebind-attempt-02-20261213` exited PASS, receipt branch tip `c980cde06`. Local -14, review and author rebind still precede formal C1 rates. Joint batch review waits for Local -12. D.3c smoke needs the signature, launch checks and free TASL-7 hardware.
- Author item 6 covers only a reviewed development export and desk freeze. Keep collection deferred through support, precision, both B milestones, resource review and separate authorization. No automatic retry or missing-branch exception. Budget and ablation decisions remain with the author.

Decided alone to include an unevaluated preview so missing inference cannot be mistaken for an interval
spanning zero. Used fresh clones because the assigned shared Git metadata was read-only. Preserve
research `.writer-round-20261213-intake.CzMMU0it` including the nested report worktree, manuscript
`.writer-13-CzMMU0it` and sibling build directory. Clones reference the parent object stores.
All 15 parked tracked changes and the staged release draft matched the -90 inventory hashes.
