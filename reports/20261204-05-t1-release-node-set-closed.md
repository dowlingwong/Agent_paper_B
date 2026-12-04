# local/20261204-01 — Closed eight-node T1 release preparation

**for: coordinator**

- **Task and base.** `local/20261204-01` on published `055d2601e0945ed3bc337d32212c4d6821045825`. Queue `9ba7dd8546ec5637ffbbb32803c85be900113648`. Continuation of `local/20261203-02`.
- **Delivery.** `local-20261204-01-t1-release-node-set-closed` @ `1269db177f3be776d3523c5fee3506881a44e077`. The two unsigned decision cells and the TASL-2 procedure bind seven main nodes plus Titanic. All four STOPs, prior node-8 exposure, S13, four reviewed addendum run-final receipts and C15 pending coverage are recorded. There is no 1GC sibling. [Branch](https://github.com/dowlingwong/Agent_paper_B/tree/1269db177f3be776d3523c5fee3506881a44e077/docs/r1/proposals)
- **Tests.** Label-free checks passed for the exact release grammar and render, test-release refusal, eight-node roster and split (32/16/48 slots), v1/v2 assignment preservation, both G.1b chains, five signed note/spec pairs, eight consumer pins, run-final metadata, Bash and embedded Python syntax, and Titanic-only route. One existing synthetic test for train/dev evaluation-value validation passed. `git diff --check` passed. This proposal-only unit changes no executable, so no full-suite rerun was used.
- **Review.** Independent tier E **ACCEPTED WITH MINORS** for unsigned proposal bytes at `ea47ef190704ea62dec2a3c05be2b7d0a50a7bd1`, with Git diff and digest reproduction. Independent final correction recheck **PASS** for exact proposal commit `fc5304d796564c52d7768d02b27a0c63e20c648e`, all three residual minors closed. The final branch adds the review trail only. C15 coverage acceptance, final signed byte recheck and production authority remain separate. [Review](https://github.com/dowlingwong/Agent_paper_B/blob/1269db177f3be776d3523c5fee3506881a44e077/docs/r1/reviews/T1_RELEASE_NODE_SET_CLOSED_REVIEW_20261204.md)
- **Next.** Route separate C15 tier-E coverage review of Compute execution `42d8a93ef19f475b801b691cd348a3ee5439b1fc` and report `758518b8e925b2cf57519b3c369d38a3dbe62131`. Prepare the exact frozen tails amendment bytes and final digest, render and recheck the release cell, and submit the tails amendment, proposed sealed-reader scope disposition and exact train/dev row in one author batch. Only after publication and preflight does Compute run the release and deliver the metadata receipt. No job submitted or protected payload opened.

## SHA-256

| Item | SHA-256 |
| --- | --- |
| Unsigned tails amendment | `8264a410adaea8f2437e560d7ecbecfc97d7fb7697515a84d3a71adc9def3e7c` |
| Release bindings and procedure | `bbcc8448a4747a0cee5130c6c68a7a5b537cc648d55c2339721d68516400efc0` |
| Release checklist | `3ccf452a0df8d5f6699f4ec3506733513d442fc8af7d3cdcc49ac595dd18d069` |
| Independent review trail | `3f064fce1bfbcb12d60a8746d59d2ee6efdaf8da3d3106593a28381f2ab40e0e` |
| C15 spec | `b18c552b9b239ecacc7614440e01fc4f63848d247b40699ef93ba05d593f81fe` |
| C15 execution record | `887d14e4f2ae50fe1c03a2e75ac1ceb6f5bcd9a0d85dda208a69b2ce03aa87b4` |

**Decided alone.** Used isolated writable Git metadata after the assigned worktree fetch failed at its read-only shared `FETCH_HEAD`. Preserved existing worktree changes. Kept raw STOP diagnostics in the proposed protected scope and made the authorization requirement explicit for the signing batch.
