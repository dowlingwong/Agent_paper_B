# local/20261202-04 — T1 release preparation after the node 8 STOP

for: coordinator

- **Delivered.** Base `3dd32543000e755800af2b2ea94cb32f4a039843`. Branch `local-20261202-04-t1-release-without-node8` at `1ee3f77f3c6543f6a057880e839cc2215602cbe7`. The updated checklist, exact unsigned row, procedure and tail amendment supersede the corresponding draft bindings from `local/20261130-10` and `local/20261202-01`. The eleven candidate bindings are seven sealed main nodes plus four addenda. Nine nodes supply the primary table and two 1GC nodes supply descriptive siblings. The node-8 STOP, premature audit-value exposure and admitted S13 lease deviation are recorded as disclosures.
- **Review.** Independent tier E **ACCEPTED** at candidate `6d87174cb18b12027f83cf31a28b578993ff80dd`. The delivery tip adds the review record.
- **Tests.** 118 passed, 1 skipped across `test_c3_release.py`, `test_p3_split.py`, `test_t1_g5_addendum.py` and `test_trackp_p4_phase2.py`. Two additional synthetic tests passed for the missing-suite gate report and leave-one-suite-out refusal. The unsigned row round-tripped through the pinned renderer, exact parser and a synthetic author table. Checked the 11-node map, nine-node primary split (36 train, 18 dev and 54 test instance assignments), five signed note/spec pairs, both G.1b hash chains, all eight consumer pins, D8, Bash and embedded Python syntax, and the synthetic freeze-wait author referral. `git diff --check` passed. Documentation only.
- **Downstream.** The pinned freeze-wait CLI reports an author referral for the stopped node. The arms handoff records that result with R1-G5-NODE8-EXCLUDED and verifies releases for every other eligible node. The declared leave-one-suite-out analysis STOPs when the autoresearch suite has no labelled node. The aggregate gate follows the approved partial-T1 rule and reports coverage.
- **Next.** Compute completes the admitted addenda and provides their seals plus the accepted P11 C15 assembly and release coverage. Local renders and obtains tier-E review of the exact package with the frozen tails amendment and seal/release disclosures. The author signs the exact release entries. The coordinator publishes them on main, then Compute performs the train/dev release and supplies its receipt. A3 and P.4 phase 2 wait for that receipt, and D.3b waits for arms freeze.

| Artifact | SHA-256 |
| --- | --- |
| T1 release checklist | `f7a6d5733264364276b5d7ae1cb41005117adb82f00c485f9220ba2207757066` |
| T1 release bindings and procedure | `2f7b8630291bf24185f1be9b773bb5116a4bd926ee480250827efd2f830b7b2a` |
| Unsigned tail-law amendment | `f79f52856092f9d5a0ba97fbce826096366b636eea9e34f999ea3f405dc81545` |
| Post-G.5 readiness update | `3396a36251d799e7a295872c23e420d2a34e81b86a12252de2feb49a6a0e1252` |
| Independent review | `f7605fc3a4faddba344ac755c8de24d56407cbfe42b2308334c57c8c18291ecd` |
| Node 8 `wave_checks_wave1.json` | `7cbaa1d58a2ff7f4e26937ca80591a59f943115739e0079420d7b625f2e9de0a` |
| Node 8 seal receipt | `f76ca62730254325dd5d580b28ee9df83f007bc5df410407a1649893d4e2625e` |
| Main-run seal receipt | `198330e5fab74d9c55331bec7c515de2fff02239c9dede71199d8947ed4715a4` |

**Decided alone.** Used isolated Git metadata in the assigned worktree because the shared `FETCH_HEAD` was read-only. Preserved the 16 existing worktree edits, all byte-identical to the published expansion unit at `1afa7d62`. Used Compute's committed metadata and synthetic checks. No sealed payload was opened and no job was submitted.

## Queue after delivery

The refreshed coordinator tip `38ae008c2b1ad9ce7c111ee6a3ea191075d6457e`
and main `3dd32543000e755800af2b2ea94cb32f4a039843` have no further
runnable Local card. The next round checks the following dependencies.

- **Running on Compute.** `compute/20261202-01`, Titanic on TASL-2.
  At `07:17:15Z` audits-wave1 chunk 1 was 21/71. Recorded tmux/journal
  key `g5-add1-mlgym-titanic-a1c1-20261202`, attempt
  `audits-wave1/chunk-1/attempt-1`, runner PID `1129436` and auditor PID
  `1129915`. Compute checks normal exit and both `job_record.json`
  and `diagnostics.json`, then seals the chunk and runs wave-1 checks.
  MetaMaze, ETTh1 and Forest Cover follow serially. Their strict
  re-checks passed at 07:18Z. [Compute round](https://github.com/dowlingwong/Agent_paper_B/blob/31cd7bc3ac917bba7387e8acd7de65616c466739/reports/20261202-10-round.md)
- **Blocked.** `local/20261130-10` now waits for those seals, C15
  and the frozen tail-law amendment before exact review and signature.
  `local/20261202-02` has its implementation on main and waits for
  Compute's reviewed brief-loss and persistent-loss preflight
  (`compute/20261202-05`, R4 fix merged at `f3dc7fe1`), then the
  exact a02 note and the author signature. HPO-REF waits for its
  signed launcher and D.3c for the stage prerequisites.
- **Complete / idle.** Houseprice `local/20261126-01` merged as
  `47df6f55`. The existing `for: compute` report carries the exact
  rerun command and accepted full-suite comparison. Compute's
  `tasl2-cpuset-mlgym_houseprice-20261128` passed the signed
  three-attempt check. The latest Compute report identifies TASL-7,
  Ada, deepthought and deepthought2 as idle for Paper B. Paper A
  HTCondor `760186` was last recorded held.
  [Houseprice handoff](20261126-01-cpuset-fix.md)
