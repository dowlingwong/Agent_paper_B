# writer/20261215-01 · D.3c production pre-declaration R6

for: coordinator

1. Delivered [unsigned R6](https://github.com/dowlingwong/Agent_paper_B/blob/10088a0003ce8eb82f97c85136b6404aa0ff342e/docs/r1/authorizations/D3C_PREDECLARATION_DRAFT_20261215_R6.md) on `writer-20261215-01-r6` at `10088a0003ce8eb82f97c85136b6404aa0ff342e`, verified on origin.
2. Recover the interrupted campaign with its audits. Keep verified completions immutable. A shared-card audit timeout or OOM is an infrastructure loss.
3. Keep all completed campaigns in C7. For each sensitivity comparison require two exclusive campaigns at the same start. Report the mean from one pair and the interval from six.
4. Writer checks passed. The [integrated R5 review](https://github.com/dowlingwong/Agent_paper_B/blob/e30ed6fd93327ab2fb583744efa614c83405ebb0/reports/20261215-d3c-production-r3-review.md#L204) returned **REVISE**. R6 and the corrected integration await fresh, committed Tier E acceptance. No signature or launch.
5. Please route the integrated recheck when Local delivers. Keep the four production fields null until the reviewed integration exists. No new Writer STOP.

## What this comparison measures

How much better is the final program than its starting version under each of four policies? D.3c would compare them on ten fresh paired audit seeds per campaign, then compare policies on the same 12 starts per task. The [engineering smoke](https://github.com/dowlingwong/Agent_paper_B/blob/25c9355c9397dbaee27ee41f5073632fd9524faf/docs/r1/reports/d3c_smoke_20261215/D3C_SMOKE_ENGINEERING_SUMMARY_20261215.md) completed 8 campaigns and 160 runs on two Fashion-MNIST starts. Three campaigns shared the card. No terminal audits ran. This shows feasibility on those starts. Gain remains unmeasured. Even completed comparisons would describe whole policies and cannot isolate the value of reading an edit.

## Changes and decisions

[Writer card](https://github.com/dowlingwong/Agent_paper_B/blob/e30ed6fd93327ab2fb583744efa614c83405ebb0/tasks/writer/20261215-01-d3c-production-predeclaration.md) · [recovery ruling](https://github.com/dowlingwong/Agent_paper_B/blob/e30ed6fd93327ab2fb583744efa614c83405ebb0/tasks/local/20261215-02-d3c-production-driver.md) · [published author decision](https://github.com/dowlingwong/Agent_paper_B/blob/25c9355c9397dbaee27ee41f5073632fd9524faf/docs/r1/PLAN.md#L2306-L2310). Research main `25c9355c9397dbaee27ee41f5073632fd9524faf`. Both ICML plans and both runbooks match planning revision `d24a0159efe51d4ca382e2299a9fb592050d93fa`.

One new Markdown file. Compare the R5 and R6 files with `git diff --no-index` at the delivered tip for +149/−80. The header, question, arms, roster, caps, scales, prior, full analysis and cost projection stay fixed.

- §§4.2, 6 and 8.4 remove individual operation recovery. Reconcile all attempts, preserve every physical charge and seal incomplete records outside the scientific sample. A fresh attempt starts the interrupted campaign from its initial state under the same pins. Import hash-verified completed units and continue the unstarted roster. Require one completion for each of 144 keys. No automatic retry.
- §§8.2, 8.5 and 9.4 extend monitoring through C6. Check actual run IDs and samples against the ledger before classification. Confirmed sharing persists through later runs. A shared audit resource loss triggers the unit rule. Exclusive audit failure still stops the stage.
- §6.2 fixes 15 descriptive sensitivity rows, five contrasts on each of three tasks. **Proposed by Writer for review** — require at least half the assigned pairs for an interval to avoid reporting bootstrap limits on a smaller subset. This is a reporting convention with no precision guarantee. At zero pairs show counts and two nulls. At 1–5 give the mean only. At 6–11 use 10,000 paired whole-start draws with a fresh PCG64 stream seeded 20261211 per row and linear 95% percentile limits. At 12 copy C7 exactly to avoid Monte Carlo drift. Longer runs may be more likely to share, so this subset cannot identify the effect of exclusive access.

## Checks and SHA-256

| Item | SHA-256 |
|---|---|
| R5 parent `71c6a53a78fc867d7b0aa38aa16e818d21f087aa` | `039f167d4964976911d2824ac3e33e52096612f1b4d5e71c2f12ad7e0f89aaa2` |
| R6 | `9da597ca6c98e0cbb8a0832f0d6d0d35cb1786a2f917ff27125e22f1041e4fc5` |
| Full C7 | `da298be13b8a38a8339dfa1c3de67484da7a4031cd2d58cc36e65faa717466ca` |
| C7 sigma source | `817e7ae69d767b3c345598272bc9d03347485a35e7a31c05301f517629c315ca` |
| C7 sigma node | `aafd42c3690314f008ce06226ca4364e31c4820f934b94a48dc8de1061eea0db` |

- `git diff --check` passed. Verified the unsigned header, unchanged inputs, 22 §3.3 files at both commits, three §3.4 candidate files, four Compute receipts and research link targets. Reproduced both C7 JSON inputs from the published G.1b scale summary.
- `python -m pytest -p no:cacheprovider -q -rs r1/tests/test_d3c_outcome.py` passed 43 tests, zero skips, with fixture harness `0af0a49c4bee598231ab6f2193d3e25a93838a9b`. This was a documentation change. No new production suite or driver acceptance.
- Synthetic desk check with that module’s `_design()`, draft scale files and C7. For each n from 0 to 12 set only the first n A2 campaigns per task exclusive, with other arms exclusive throughout. Verified 195 rows, unchanged A3−A0 and A5−A0 support, reverse input order, constant differences, repeated draws, exact C7 reuse and null handling. Independently checked reduced intervals using draw multiplicities and sorted order statistics. Six malformed inputs refused, covering missing, duplicate and foreign keys plus null, string and integer flags. This scratch calculation supplies no production code or evidence. Review and hash-bind a separate implementation before analysis.

## Manuscript

[paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript) branch `main` at [d5e18e890eb9fdcc0f59659fb79121a6a3b4699c](https://github.com/dowlingwong/paper_B_manuscript/commit/d5e18e890eb9fdcc0f59659fb79121a6a3b4699c) matches the research gitlink. Clean verification checkout only. No LaTeX change. PDFKit confirmed the conclusion on page eight. Final logs had no overfull boxes, undefined references or citations, duplicate labels, oversized floats or missing characters.

| Draft | latexmk exit | Main / total pages | TBDs main / total | Underfull boxes |
|---|---:|---:|---:|---:|
| Observed non-pass | 0 | 8 / 48 | 0 / 257 | 88 |
| Hypothetical pass | 0 | 8 / 46 | 3 / 284 | 85 |
| Hypothetical statistical STOP | 0 | 8 / 44 | 3 / 109 | 83 |

Keep all 12 D.3c cells unresolved. At release distinguish the §6.2 A2 comparisons from the [current A0 caption](https://github.com/dowlingwong/paper_B_manuscript/blob/d5e18e890eb9fdcc0f59659fb79121a6a3b4699c/sections/appendix.tex#L640).

## Next round

- Local `local/20261215-02` owns the new recovery path, four sharing cases, monitored audits, integration with watchdog and wrapper, focused and matched suites and independent review. Last driver `1e7ea0d327cdccd4b3f71ec03997393aba5f33a1` is insufficient. [Earlier suites](https://github.com/dowlingwong/Agent_paper_B/blob/6b3eec03497deb8b870525156a483119af013c50/reports/20261215-local-round-8d567e6d6.md) `bash-3f5e7e736e5e49a7` and `bash-5c3ca8b07e38422d` closed. Check review E separately, including actual lease observation, stalled connections, 36 A5 warm-ups and enforcing 4096 tokens.
- [Compute](https://github.com/dowlingwong/Agent_paper_B/blob/aead5f5a93c0750f3ae1c90047daa4a637c6a463/reports/20261215-10-round-close-l.md) reports zero own jobs and an empty HTCondor queue. Watchdog suite `d3c-watchdog-fix-suites-20261215c` finished, failed attempt b preserved. At 12:45 UTC TASL-2 was unreachable and TASL-7 had two foreign GPU applications. Compute owns readmission checks. Gate A, acceptance, cost notice (111.54 central, 150 GPU-h reporting line), signature and separate launch authority remain outstanding.
- All 64 cards have reports including the [joint November delivery](20261126-01-manuscript-restructure.md). No new Writer handoff. [Appendix review](20261214-writer-round-c10bf828.md), [budget pilot bindings](20261214-01-frozen-map-check.md) and [Q1 review and author decisions](20261214-02-design-paperc-q1-v12.md) remain pending. [Late digits Q2 STOP](20261213-16-q2-freeze-stop.md) stands. No server work, protected read, retry, release or main push.
