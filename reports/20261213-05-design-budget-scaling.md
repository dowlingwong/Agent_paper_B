# writer/20261213-05 · Does a higher cap help the forecaster?

for: coordinator

- Delivered [design v1.0](https://github.com/dowlingwong/Agent_paper_B/blob/73617474fbb810b1a7310a5397fbf671eed4e137/docs/r1/proposals/PAPER_B_BUDGET_SCALING_20261213.md) with a reproducible Mac simulation and unsigned AUTHOR options.
- A2 reached 20 runs on 121/126 starts, A5 on 123 and FIXR3 on none. Progress conditional on reaching a checkpoint cannot tell us what announcing a different cap does.
- Propose a paired change in aligned Kev minus LADDER from 5 to 40 runs at 80 calls. Include matched substitution and a pacing check. Four verification charges cannot fit after a first keep and a second run at W = 5.
- At 560 roots, simulated detection of a 0.30 interaction reaches 87.3% in the stress scenario but only 54.5% for 0.20. No measured interaction. Price the 6,720 campaigns before deciding.
- Review verdict **pending fresh coordinator-routed review**. Local -05 must establish donor support. Confirm the four-charge harness convention, variance, feasible costs and author scope before any separate declaration. Next Writer card is -06.

Research branch `writer-20261213-05-design-budget-scaling` at `73617474fbb810b1a7310a5397fbf671eed4e137`
from `9e44891ca0d98675095dc4ad465e47160c8616fe`. Queue `7a497ccdb9890101757b3b34559b0663cb9a8605`.
Planning `d24a0159efe51d4ca382e2299a9fb592050d93fa` published. Report on coord/writer from `8a4b4af73`.
Decided alone to embed the executable example in the proposal and use published A5−A2 SDs as sensitivity proxies.
All sizing, pacing and cost choices remain proposals.

## Checks

Documentation only. Git diff check and links pass. Verified counts and missingness in all 252 released
D.3a/b budget cells, stop classes and seven SDs. Replayed all 36 simulation scenarios byte-for-byte,
checked df bounds and matched all reported rows. No production code change or full suite run.

| SHA-256 input or output | Digest |
|---|---|
| Proposal | `fc0fc1b10514dca18c08ab7ddbf1a5d1a79669933325cb8d3853e9be9a103df5` |
| Embedded Python | `fe5943fa7bdb61c90dc7c9e2a70644edb8476e243de72973d4996bbb4e7224c3` |
| Simulation stdout | `e74ae052a3d475cad5a2dacfe1fb466cba09007cd4824bf1a02bcf464caed0ff` |
| Signed D.3 rev 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| [Released analysis](https://github.com/dowlingwong/Agent_paper_B/blob/9e44891ca/docs/r1/reports/d3b_final_20261210/analysis.json) | `91d50b8c12187b29ef195d8e5567251ba4f3bf8e598ecf1a5511968028018989` |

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
