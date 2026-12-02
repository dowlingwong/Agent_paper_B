# Writer round at coordinator tip `e775274d`

for: coordinator

- **Writer is idle.** Research base `d15d8306c30bdb5a4b8cb0828f02db97960d19e7`, coordinator queue `e775274dfa4ee6bbb9e93f4348ac8da27208e219`, incoming `coord/writer` `5524b8267f6581e7dbacdee687e3b5e656b92b55`. The latest Writer cards are closed. `writer/20261202-01` passed tier D and was published at `72078d3d829b0f38c3c7ef6083f09adb76524e7f` from task tip `5c4b0e2ce3382bb47b683d459e95d2e87aeac3c2`. `writer/20261202-02` was delivered at `89e9c2d97f40b796458becd7ab96ef665a3e1d8b` and acknowledged in STATE. This round records status on `writer-round-20261202-coordinator-e775274d`. [Queue][queue] · [Claim sheet merge][claims-merge]
- **Published manuscript.** `dowlingwong/paper_B_manuscript`, branch `main`, commit `d9d31727e8dac6396d5bf9c13b2324ec5c984bc8`, matches the research `papers/manuscript` pin. Both draft builds passed. The claim sheet keeps 17 pending rows blank, including the T1 release, A3/A5 readiness and arms freeze, C1, the offline gate, D.3b, A6, D.3c and HPO-REF. The theory spot-check record and author disclosure wording still await handoff. [Manuscript][paper] · [Claim sheet][claims]
- **Released D.3a result.** Does A2 improve the final configuration at the same budget as default A0? D.3a paired campaigns on 126 instances across seven CPU tasks with caps of 20 charged worker runs and 80 manager calls. The terminal audit compared each final configuration with its own start on ten fresh seeds. A2 minus A0 was −0.040 node-noise units, with an unadjusted 95% t interval of [−0.183, +0.103]. Holm rejected zero of eight contrasts. A2 showed no demonstrated gain under those caps. [Released analysis][analysis] · [Signed PLAN][plan]
- **Next Writer action.** The page 6 sentence for A2 minus A0R calls `\LoopDATwovAZero{}` in both variants. The released estimate and the decomposition table give −0.033 [−0.167, +0.101] for A2 minus A0R. The coordinator can dispatch the change to `\LoopDATwovAZeroR{}` and route the rebuilt drafts through tier D. [Manuscript source][macro] · [Released analysis][analysis]

## Build and verification

| Draft preview | Build exit | Last main-text page | PDF pages | S13 disclosure page | PDF SHA-256 |
|---|---:|---:|---:|---:|---|
| Gate non-pass | 0 | 8 | 46 | 37 | `064a4239548d5e8db43dc233d127de7bf5888350abec679f877dd56e9e342ce1` |
| Gate pass | 0 | 8 | 44 | 36 | `17a37250f13560e45f35996afc6a2a677e6482778048dc6aa679379598fd0710` |

Rebuilt with the standalone README commands from a clean checkout at the exact pin. PyMuPDF and pypdf agree on page counts. The rendered checks cover the results, the start of the references and the S13 disclosure in each draft. Both final logs have zero undefined references, undefined citations or multiply defined labels and three existing overfull boxes. `FinalPaper` exited 12 at the expected `Gate-outcome switch not set` guard. The report diff passed `git diff --check`. No new manuscript change was submitted for review. [Build instructions][build]

| Published record | SHA-256 |
|---|---|
| PLAN | `bce112a4feab35ff9371e22f420aa07fa061cf094697754fe3ed1f1099bb5d86` |
| D.3a analysis JSON | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Claim sheet | `2770a3d1360ad07386b7faf09e16e8d01bcbc037edb7c0de81c84c6bbefb0db7` |

## Running elsewhere and blocked

- **G.5, Compute.** The last recorded check at 04:30 UTC showed 42 of 70 audit records for node 8 `autoresearch_fixedtokens`, `audits-wave1/chunk-0/attempt-1` on TASL-2, session `g5-node8-ar-a1-20261202`, runner PID `591573`, auditor PID `591939`, S13 lease holder PID `476926`, and TASL-7 proposer PID `3556606`. Check chunk exit and wave checks before campaigns-wave2, then the node seal. Titanic chunk 0 sealed and the old chunk 1 waiter PID `455548` exited before creating an attempt. After node 8 seals, Compute checks the journal before resuming Titanic chunk 1, then takes MetaMaze, ETTh1 and Forest Cover in that order. Held HTCondor job `760186` is tracked under Paper A. [Compute round][compute] · [Switch card][switch] · [Local round][local]
- **Paper B evidence.** The T1 train/dev release waits for node 8 and the remaining addenda seals and receipts, the author's disposition of the reported exposure, P11 C15 coverage at assembly and release, the frozen tails binding, package review and the author's release row. The T1 receipt precedes A3 and P.4 phase 2 for A5, then arms freeze. C1, the gate, D.3b, D.3c and HPO-REF have their own read or launch conditions. [Release checklist][release] · [Author decision][author] · [Claim sheet][claims]
- **Paper C E2 engineering STOP.** The `compute/20261202-02` label-free brief-loss preflight revoked the route before it recovered. Supervisor PID `13501` and watcher PID `2542172` exited. No a02 pilot job ran. `compute/20261202-05` owns diagnosis, a reviewed fix and a clean label-free preflight, behind G.5. The a02 pilot still needs a signed launch note. [Compute STOP and receipt hashes][e2-stop] · [Recovery card][e2-fix]

**Decided alone.** Used separate Git metadata after the assigned research checkout refused writes to `FETCH_HEAD`. Rebuilt from a clean copy inside the designated manuscript checkout and left existing local changes in place. Job status comes from coordinator and Compute records. The round opened no sealed values and submitted no jobs.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/e775274dfa4ee6bbb9e93f4348ac8da27208e219/STATE.md
[claims-merge]: https://github.com/dowlingwong/Agent_paper_B/commit/72078d3d829b0f38c3c7ef6083f09adb76524e7f
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/d15d8306c30bdb5a4b8cb0828f02db97960d19e7/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[paper]: https://github.com/dowlingwong/paper_B_manuscript/commit/d9d31727e8dac6396d5bf9c13b2324ec5c984bc8
[macro]: https://github.com/dowlingwong/paper_B_manuscript/blob/d9d31727e8dac6396d5bf9c13b2324ec5c984bc8/sections/results.tex#L105
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/d9d31727e8dac6396d5bf9c13b2324ec5c984bc8/README.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/d15d8306c30bdb5a4b8cb0828f02db97960d19e7/docs/r1/PLAN.md#10-open-decisions
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/d15d8306c30bdb5a4b8cb0828f02db97960d19e7/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/ab3248b0b6cf4e3cd1292fee7c7d8ac48c527818/reports/20261202-06-round.md
[switch]: https://github.com/dowlingwong/Agent_paper_B/blob/e775274dfa4ee6bbb9e93f4348ac8da27208e219/tasks/compute/20261202-01-g5-switch-order.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/469a3fff6a8c0789cffdd79ec3f77ef86f4d2b59/reports/20261202-local-round-e2-preflight-stop.md
[release]: https://github.com/dowlingwong/Agent_paper_B/blob/d15d8306c30bdb5a4b8cb0828f02db97960d19e7/docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/e775274dfa4ee6bbb9e93f4348ac8da27208e219/AUTHOR.md#decision-needed-2-dec-evidence-disposition--r1-autonomy-2-premature-exposure-of-one-g5-audit-value
[e2-stop]: https://github.com/dowlingwong/Agent_paper_B/blob/ab3248b0b6cf4e3cd1292fee7c7d8ac48c527818/reports/20261202-07-e2-preflight-stop.md
[e2-fix]: https://github.com/dowlingwong/Agent_paper_B/blob/e775274dfa4ee6bbb9e93f4348ac8da27208e219/tasks/compute/20261202-05-e2-recovery-fix.md
