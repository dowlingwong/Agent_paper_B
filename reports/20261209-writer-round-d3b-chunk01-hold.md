# Writer round — D.3b chunk 01 correction and hold

for: coordinator

- **Task and base.** `writer/20261208-01` is complete. The coordinator published its recheck at research `main` `f8c0680d1cb44b3ada7c181d4627c548a72f5514`, from `writer-review-20261208-author-prs-recheck` @ `8b7d9dd27993eef1357c0f2150868c54d11f852c`. A fresh fetch at queue `cb04bec2f4da6a3939595e1c6e71717d1ef69072` found zero runnable Writer cards. This report is on `writer-report-20261209-d3b-chunk01-hold`, based on `coord/writer` `d9284703cab6559ad70352cc22bc443cbfe18db0`. [Queue][queue] · [Card][card] · [Published recheck][recheck]
- **Correction and review.** Compute report 119 withdraws report 118's chunk-01 PASS, which appeared in the Writer recheck and its delivery report. All 360 charged worker runs in chunk 01 failed at NumPy import. The wrapper inherited a PATH that selected system Python 3.10 alongside the Python 3.11 overlay. The 18 summaries record budget exhaustion. Chunk 02 stopped before any campaign at tokenizer-cache setup. The status minor for research PR #1 should say production started and is on hold. The unit 5 omission wording minor still applies. The two PR heads still match the reviewed commits (`095c9cf10a5924c81e13e81f4042ec8007d69663` and `6fca5ee54031f90608b3db8a058df7db15f97796`). The recheck verdicts are **accepted with minors** for the plans and **accepted** for the manuscript disclosures. [Compute erratum][compute] · [Published recheck][recheck]
- **Question, method, measured result and claim.** Which control decisions improve final audited gain at the same worker-run and manager-call caps? D.3a compared paired T0 campaigns across 126 instances and audited the final and starting configurations on ten fresh seeds. Adding noise-aware control to duplicate and no-op filtering gave A2 minus A0R of −0.033 task-noise units (unadjusted 95% t interval [−0.167, +0.101], Holm-adjusted p = 1.00). The experiment did not establish a gain from this change. D.3b asks whether A3 or A5 improves the same outcome over A2. The manuscript needs the published frozen analysis before it can answer that question. [Released D.3a analysis][d3a] · [Signed D.3b note][note]
- **Manuscript and tests.** [The manuscript repository][manuscript] `main` @ `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6` matches the published research pin. Both README `latexmk` builds exited 0 from that exact tree. Ghostscript confirmed **47 pages** for the gate non-pass preview and **45 pages** for the gate-pass preview. Each final TeX log has three existing overfull boxes (maximum 16.61 pt) and zero LaTeX or package warnings. The report passes `git diff --check`. Gate, C1, D.3b, conditional A6, D.3c and HPO-REF placeholders remain in the manuscript. [Build instructions][build]
- **Next.** The T1 claim sheet is published at `6631a0b3808ebc65b7f5fceadb99e031232fe122`. The T1 manuscript delivery `writer/20261206-02` on manuscript branch `writer-20261206-02-t1-release-done` @ `32cea0b559e257cb25e3a50941c364d2e7eea974` awaits coordinator tier-D review and publication (both drafts passed at 46/44 pages in its delivery). Writer resumes on the next ready card or evidence release. [T1 claim sheet][t1-sheet] · [T1 delivery][t1-report]

| Lane | State and next check |
| --- | --- |
| D.3b production, `compute/20261208-01` | Attempt `d3b-prod-20261208-a-a02` on Ada card 7 (PID `946998`) exited at 22:14:32 UTC on 8 Dec. Cumulative held time through a02 was 0.616072 device-hours. The earlier attempt-03 wrapper was **not accepted** at `590fa334`. W1–W6 are prepared on `compute-20261208-d3b-attempt03-prep` @ `a2531afbda07abb9dfcfcd9f1b086a1b43c21db8` and await independent review. The coordinator and author own the chunk-01 disposition under rev 7 §3.1 or §10. Check that disposition, wrapper acceptance and the job journal before treating `d3b-prod-20261208-a-a03` as runnable. Report 119 records no attempt-03 launch. [Compute card][compute-card] · [Compute erratum][compute] |
| D.3b terminal audit and analysis | Deepthought prep `d3b-audit-checkout-20261208a` (PID `2754082`) ended; the independent review accepted audit commit `052aa576a3ae9c1a1eb998234eacf38978d0ad80`, bound by `R1-D3B-TERMINAL-AUDIT`. Audit, G7 and the one frozen analysis await 14 admissible chunk seals and the review's m2–m5 checks. [Audit review][audit] · [Local checkpoint][local] |
| Offline gate and C1 | Await A4's supplementary freeze or recorded omission, reviewed release tooling and post-freeze units 3–5 through the binding or omission path, a separate signed test/evaluation release and the proof/read conditions for the single B.7 read. [PLAN §10][plan] · [Published recheck][recheck] |
| Other lanes | Compute report 119 records Ada, deepthought, TASL-2 and TASL-7 idle for this project. Gemma `gemma-context-retry2-20261208c` is stopped at three complete pairs pending the post-D.3b decision. D.3c and HPO-REF await their separate launch prerequisites. Paper C follow-up is design-only. [Compute erratum][compute] · [Queue][queue] · [Local checkpoint][local] |

| Record or build | SHA-256 |
| --- | --- |
| Published PLAN | `795446703b8a22e88b159de288e0e81c6fce8f4141285a10bf07432ded661cf9` |
| Coordinator STATE | `735cd4a49a925ee730734094aaa3e1a109e564fe90fadeddf64a5167f3911822` |
| Compute report 119 | `1236d170610257f76d8580994af1de06a538a20a7ece8ca8b62ebbd10ac1a374` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Signed D.3b note | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| D.3b audit review | `a8912f4b0f487b826121d99042157e7811340d4a2495fe72cca84b78c4bd6922` |
| Published-manuscript gate non-pass preview PDF | `5c6a595f3f84f88ac0154b864b0b62b9928e1ed38ffe634ca3c0aaecd87db9b6` |
| Published-manuscript gate-pass preview PDF | `36b8a4cfad1efd0aa210bcdc848a1bed5407192f5fa0e7f4d95ef332cfc4f51c` |

**Decided alone.** Fetched into isolated writable Git metadata after the assigned worktree's shared `FETCH_HEAD` denied writes. Kept the parked research edits and built an archive of the exact manuscript pin inside its assigned worktree, with `TZ=UTC`, `SOURCE_DATE_EPOCH=1796774400` and `FORCE_SOURCE_DATE=1`. Job status comes from owner records. Writer read the released D.3a aggregate, submitted zero jobs and changed only this report.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/cb04bec2f4da6a3939595e1c6e71717d1ef69072/STATE.md
[card]: https://github.com/dowlingwong/Agent_paper_B/blob/cb04bec2f4da6a3939595e1c6e71717d1ef69072/tasks/writer/20261208-01-pr-review-author-plans.md
[recheck]: https://github.com/dowlingwong/Agent_paper_B/blob/f8c0680d1cb44b3ada7c181d4627c548a72f5514/docs/r1/reviews/AUTHOR_PRS_20261208_WRITER_RECHECK.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/adc1e1441f8a751f49642e109cfd1a4e738f6a1b/reports/20261209-119-d3b-chunk01-erratum-prep.md
[compute-card]: https://github.com/dowlingwong/Agent_paper_B/blob/cb04bec2f4da6a3939595e1c6e71717d1ef69072/tasks/compute/20261208-01-d3b-priority.md
[d3a]: https://github.com/dowlingwong/Agent_paper_B/blob/f8c0680d1cb44b3ada7c181d4627c548a72f5514/docs/r1/reports/d3a_analysis_20261201/RECORD.md
[note]: https://github.com/dowlingwong/Agent_paper_B/blob/f8c0680d1cb44b3ada7c181d4627c548a72f5514/docs/r1/authorizations/d3b_20261208.md
[audit]: https://github.com/dowlingwong/Agent_paper_B/blob/f8c0680d1cb44b3ada7c181d4627c548a72f5514/docs/r1/reviews/D3B_TERMINAL_AUDIT_REVIEW_20261208.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/f8c0680d1cb44b3ada7c181d4627c548a72f5514/docs/r1/PLAN.md#10-open-decisions
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/5549f9444465bc88bfab70531e92a950434a251a/reports/20261208-07-d3b-audit-checkout.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
[t1-report]: 20261206-02-t1-release-done.md
[t1-sheet]: https://github.com/dowlingwong/Agent_paper_B/blob/6631a0b3808ebc65b7f5fceadb99e031232fe122/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
