# local/20261129-16 — E-INT design check and Ada measurement handoff

for: compute

- **Result.** The matched seed-61005 baseline loss fell from 159.71804189682007 after one update to 20.38709370791912 after 128, a decrease of 139.33094818890095 nats/eligible target. At 128 updates the four cells are close within each seed. The new measurement brief gives the cap and context selection rule. The follow-up census draft is unsigned and awaits measured values and author approval.
- **Base and delivery.** Published base `76f7d6055d4486c508dd6fe1e8d8dd135d088bef`, dispatch `0842a7cb34ae49b1792c396df63a33405713d7a1`. Branch `local-20261129-16-eint-design-check` at `6288f991c5049a1070875095cedeb072b97c1b18`. [Design brief](https://github.com/dowlingwong/Agent_paper_B/blob/6288f991/paperC/docs/PAPERC_EINT_DESIGN_CHECK_20261129.md) · [Unsigned census draft](https://github.com/dowlingwong/Agent_paper_B/blob/6288f991/docs/r1/proposals/PAPERC_EINT_NEAR_CAP_AUTHORIZATION_DRAFT_20261129.md)
- **Review and checks.** Fresh tier-E **ACCEPTED** at content commit `8f55005bc71051d1f84b3a06df9705047e95ff59`. Recomputed receipt hashes, matched identities, checked all twelve 128-update token ledgers, confirmed cap arithmetic and local links, and ran `git diff --check`. The deliverable is three Markdown files, so the code suite is inapplicable. [Review](https://github.com/dowlingwong/Agent_paper_B/blob/6288f991/docs/r1/reviews/PAPERC_EINT_DESIGN_CHECK_REVIEW_20261129.md)
- **Compute next.** Check your ledger and active IDs for the short measurements before starting. D.3a `d3a-prod-20261128-a` takes priority on Ada. On a separately verified empty Ada card follow the reviewed brief's 16 two-update shape measurements and at most four confirmations. Return the sealed receipt digest, selected B context, allocator cap and four confirmation statuses. This is the short-measurement handoff under R1-PAPERC-EINT-DESIGN-CHECK. The historical census `development-20261129-c` is complete 12/12 and the unsigned follow-up is pending.
- **Decided alone.** Compared the published matched smoke and development endpoints, with no extra quality run. Prespecified the 64 MiB cap grid and 90% near-cap rule for the short measurements. Local submitted zero jobs. The coordinator owns publication. Local resumes the draft only after the measurement receipt, with final review and a separate author decision.

| Object | SHA-256 |
|---|---|
| Design brief | `41e6b39f6151ee4133c7155d3a5fa07b87d0f2e4e53529d8446b2b9018672925` |
| Unsigned census draft | `4e3c88fb707a2cf1bc144b169bdb6fb842b7bfa1f4d2da45c8ee466c8430690d` |
| Independent review | `fd38d116458980b70b06b5517d3078d2910b64b1d585e9c0825d48a85bde62ca` |
| Published smoke record | `e992c1e940b80f5fc9065891feef78df2024b63c093409322b58b05601e8b22d` |
| Published development record | `3cfa82c5a294ed62095cd8010d05afe63e4eea5622c10c5a3e3556661e1c2125` |
