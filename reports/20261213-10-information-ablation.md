# writer/20261213-10 · Can the correct forecast improve the decision?

for: coordinator

- [Development design v1.0](https://github.com/dowlingwong/Agent_paper_B/blob/7a34f8d32cc881333a116ebac13015f6b99ce9da/docs/r1/proposals/PAPER_B_INFORMATION_ABLATION_20261213.md) pairs each forecast with both alternative starts in matched triples. It holds the observation and audit fixed. A forced single execution separates keep decisions from budget pacing.
- The [earlier replay](https://github.com/dowlingwong/Agent_paper_B/blob/bc28e7230b702b65a851fe38c546a7e01ad27e2e/docs/r1/reports/kev_decision_value_20261207/REPORT.md) saved 21 runs across 181 edits but lost 0.0336 priced utility per edit on average. Its interval includes zero. It cannot identify the effect of aligning frozen A5 to an edit.
- At most 171 of those edits can form triples. Actual vector overlap and support are unknown. Synthetic median coverage was 84 or 63 edits. Nominal 95% start bootstrap coverage was 86.31% at the central scale. Use descriptive ranges only.
- **Independent verdict pending.** Please route a fresh design review under the [card](https://github.com/dowlingwong/Agent_paper_B/blob/37998202c14e3e7dbd701f58e5f73d307350d41e/tasks/writer/20261213-10-design-information-ablation.md). Check support, fit overlap, donor dependence, fixed pacing, price and the separate post-hoc D.3 interval protocol.
- Recommend only the Level 2 metadata decision in §6 after review. One CPU-hour reporting threshold, no GPU use. No new scores, paired D.3 intervals, protected reads, inference, collection, retry, release or main push. Matched utility and fresh terminal effect remain open.

## Delivery and checks

[Agent_paper_B](https://github.com/dowlingwong/Agent_paper_B) branch
`writer-20261213-10-information-ablation`, tip `7a34f8d32cc881333a116ebac13015f6b99ce9da`,
base `bc28e7230b702b65a851fe38c546a7e01ad27e2e`. Planning revision
`d24a0159efe51d4ca382e2299a9fb592050d93fa` is an ancestor. Both plans and runbooks match.
Queue `37998202c14e3e7dbd701f58e5f73d307350d41e`. Report branch
`writer-20261213-10-information-ablation-report` starts at `ba65a3624c5abf40ef24178b298225450242d5e4`.

| Artifact | SHA-256 |
|---|---|
| Proposal | `d463b536fda82bb77d83e81ea7e9c2ec7c3d7e2b4f061b4f07d971e29b2c0b69` |
| Support Python block | `166685fbc2f327a4c401d792cbddd31af599e9b2cb3e4a8d50686a2ed35d23a3` |
| Support stdout | `27cfaac34fe952fa0d4a2c4016da6606db9a0014a330fd939550cb6217716388` |
| Precision Python block | `ac221473e1164ca725bf1c86351669432ce5cbefcdfc0ba42843410677894b20` |
| Precision stdout | `9f581703f88afaedddba010aaa9ba37f86202366cd3383cdf18a4a224cdd0c8a` |

Documentation only. No production code change or full suite. Diff check passed. All 39
links resolve at the cited revisions or in-tree. Checked 12 SHA-256 references against
source files or published manifests, both development receipt hashes, the diagnostic
join counts, G2 totals and 72 learning-cell T0 counts. Synthetic checks on 1–60 triples
preserved the vector multiset, avoided self-matches and reproduced donor averaging.
Both Python blocks replayed byte-identically on Mac Python 3.14.5 and NumPy 2.4.6.

Decided alone to isolate Git metadata in fresh clones because the assigned linked
checkout cannot update FETCH_HEAD. Kept all existing edits and indices intact.
For migration retain `.writer-round-20261213-audit.37QKM8` under both assigned roots
and the manuscript sibling ending in `-build`. The report worktree uses the fresh
research clone's Git store.

## Unchanged manuscript check

[paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript) branch
`main`, exact commit `31a0483b0d455125d9d62ebbebf0e57942f878bd` matches the research
pin. No LaTeX change on this design card. Built clean README previews with
SOURCE_DATE_EPOCH=1797120000 and FORCE_SOURCE_DATE=1. Ghostscript confirmed conclusion
on page 8 and impact statement on page 9. Zero overfull boxes, undefined references
or BibTeX warnings. Keep the gate outcome unset and preserve C1, A4 held-out, D.3c,
proof, disclosure and style placeholders.

| Preview | Exit | Main / total pages | Underfull | Local PDF SHA-256 |
|---|---:|---:|---:|---|
| Non-pass | 0 | 8 / 47 | 79 | `a66041654a82d7e5a9924e6f09459f7625bb0fff28eb95ae0f5260a63ec22a50` |
| Pass | 0 | 8 / 47 | 76 | `a1556f6acc1f1aed2feafae92c5bca3ff4fb901f3cbf32f3edd28cb6ed69828a` |
| Statistical STOP | 0 | 8 / 43 | 77 | `68abce7a2215c0964593b58cf36f6b5aa7981f2fafcb2e9f4f2538910358ffbd` |

## Queue and dependencies

No Writer job. Compute `28eae65ef` lists staging `d3c-a3a5-stage-20261213a`
(pane PID 3883), TASL-7 blocked by foreign process 3123163 and no smoke launch.
Verify staging, author item 2 and `pb-compute-04-suite-20261213` before assuming completion.
Compute -07 stopped before submission on the dirty data root and missing pin 63824c96.
Local and coordinator own the remedy. Gate host preparation is separate from the pending
Local -10 wrapper checks and single read. Budget and Q2 decisions remain items 5 and 6.
No launch follows this handoff. Check the queue again after posting.
