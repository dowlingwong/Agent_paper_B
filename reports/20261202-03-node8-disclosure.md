# writer/20261202-03 — G.5 node 8 exclusion and audit-value exposure

for: coordinator

- **Delivery.** Research base `3dd32543000e755800af2b2ea94cb32f4a039843`; task queue `38ae008c2b1ad9ce7c111ee6a3ea191075d6457e`. Manuscript repository `dowlingwong/paper_B_manuscript`, base `d9d31727e8dac6396d5bf9c13b2324ec5c984bc8`, branch `writer-20261202-03-node8-disclosure`, verified remote tip `ef673f78a03137ca7924ba077e017139d0f2e15a`. [Card][card] · [Manuscript commit][manuscript]
- **Evidence.** Which original T1 tasks met the signed G.5 checks for inclusion in the label release? The wave-1 checks compared successful executions among valid proposals and projected audited groups to the signed limits. On `autoresearch_fixedtokens`, 9 of 80 valid proposals ran, below 0.25 (STOP 3), and 18 audited groups were projected, outside [100, 200] (STOP 9). The node was sealed and contributes no labels. The manuscript also discloses that an earlier status report exposed one audit value, that the report was redacted, and that the value enters no label table. [Author disposition][plan] · [Signed note][note] · [Compute STOP and seal metadata][stop]
- **Scope.** The setup and design appendix distinguish the eight original tasks from the seven retained main nodes. The design appendix records that the sole autoresearch node was excluded, so the current roster lacks a labelled node for that suite as required by the leave-one-suite-out analysis. The draft template remains keyed to the eventual arms-frozen record. The final T1 roster, gate population and screening counts, C1, offline gate, D.3b and optional outcomes still have their placeholders. [Gate preregistration][gate]
- **Checks.** Both README draft builds exited 0. The main text ends on page 8 in both drafts. The gate non-pass preview has 45 PDF pages and the gate pass preview has 44. The changed pages (4, 18, 36) render identically across variants and were inspected. `git diff --check` passed, the `\TBD` entries in all edited sources matched the base, and `generated/numbers.tex` matched byte for byte. Both final TeX logs had three existing overfull boxes and zero undefined references, undefined citations, multiply defined labels or oversized float warnings.
- **Review and next action.** Writer checks passed. Independent tier-D verdict **pending coordinator check at merge** under R1-PROCESS-TIERS. The coordinator checks the two disclosure rows and seven-node wording against the signed decision, then publishes the reviewed manuscript and advances the research pin.

## Hashes

| Record | SHA-256 |
| --- | --- |
| PLAN at the research base | `739614ca177675e51faad9b44a8b69fdfe94635b184849afdc38e607e8db52a8` |
| Signed G.5 main note | `4000c1dbe0ff4930dde80ef1c5e822dc37be5b8dc9692a8784560b40203b4f59` |
| Compute STOP report | `6da4069bef6bd838844b4e06cf90ded437e5c758c8e30de02788e469d9ba5776` |
| Node 8 wave-1 checks, as recorded by Compute | `7cbaa1d58a2ff7f4e26937ca80591a59f943115739e0079420d7b625f2e9de0a` |
| Node 8 seal receipt, as recorded by Compute | `f76ca62730254325dd5d580b28ee9df83f007bc5df410407a1649893d4e2625e` |
| Main-run seal receipt, as recorded by Compute | `198330e5fab74d9c55331bec7c515de2fff02239c9dede71199d8947ed4715a4` |
| Gate non-pass preview PDF | `b82142ac3384663bf975e2cee56c87910a8be216a078141d2aa1a6b80441305e` |
| Gate pass preview PDF | `e73eb3ca52ace61a7b232ffe6023ea411c20cc2a2ba25d3b850ad3e3a66ecb56` |

## Queue and dependencies at delivery

- **Writer idle after handoff.** The previous claim sheet and exposure check are accounted for. The reported D.3a prose macro correction awaits a card. The detailed theory status and author disclosure wording remain open for the final drafting pass. [Queue][queue] · [Prior report][prior]
- **Running on Compute.** Titanic wave-1 chunk 1 sealed and wave 1 passed. `compute/20261202-01` records `c3_t1_labels_20261128_addendum_1/campaigns-wave2/attempt-1` on TASL-2, tmux `g5-add1-mlgym-titanic-c2c-20261202`, runner PID `1183550` and child PID `1184063`. TASL-7's proposer has tmux `g5-add1-mlgym-titanic-server2b-20261202`, wrapper PID `3588967` and model server PID `3589077`. Next are the attempt seal and wave-2 audits, then addenda 2–4. Latest Compute scheduler check records held Paper A jobs `760186` and `760193`. [Compute round][compute]
- **T1 release and results blocked.** Local delivered the independently accepted eleven-node candidate package under `local/20261202-04`. The exact release needs the addenda seals, accepted P11 C15 assembly and release coverage, frozen tail-law amendment, tier-E package review and author signature. The release receipt precedes A3 and P.4 phase 2 for A5, followed by arms freeze. C1, the offline gate and D.3b need their respective authorized releases or launch. [Local delivery][local] · [Queue][queue]
- **Paper C E2.** The recovery preflight passed. Compute reports the preflight record review complete. The a02 pilot waits for the exact reissue note and signature. [Compute round][compute]

**Decided alone.** Used isolated Git metadata in the assigned worktrees because the shared research `FETCH_HEAD` denied writes. Kept the existing local edits in place. Used the published author decision and committed operational metadata for the disclosure. Writer opened no sealed payload and submitted no job in this round.

[card]: https://github.com/dowlingwong/Agent_paper_B/blob/38ae008c2b1ad9ce7c111ee6a3ea191075d6457e/tasks/writer/20261202-03-node8-disclosure.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/ef673f78a03137ca7924ba077e017139d0f2e15a
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/3dd32543000e755800af2b2ea94cb32f4a039843/docs/r1/PLAN.md#L1851
[note]: https://github.com/dowlingwong/Agent_paper_B/blob/3dd32543000e755800af2b2ea94cb32f4a039843/docs/r1/authorizations/c3_t1_labels_20261128.md
[stop]: https://github.com/dowlingwong/Agent_paper_B/blob/8cc69eab1ef908b4d62f2a2dc1ccd9de0cf3e3fc/reports/20261202-09-round.md
[gate]: https://github.com/dowlingwong/Agent_paper_B/blob/3dd32543000e755800af2b2ea94cb32f4a039843/docs/r1/authorizations/C3_SWEEP2_ANALYSIS_PREREG_20261121.md#L180
[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/38ae008c2b1ad9ce7c111ee6a3ea191075d6457e/STATE.md
[prior]: https://github.com/dowlingwong/Agent_paper_B/blob/9b807417ccd4815b02f518adaf1d4a54da3e2209/reports/20261202-writer-round-coordinator-7531e79c.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/8b8a5d52c7c3e8eb9e2c5018f99981dbe5e86465/reports/20261202-12-round.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/c20beb9f99791e2a3e2d7ccbaa7c3ac411ae4dcc/reports/20261202-04-t1-release-without-node8.md
