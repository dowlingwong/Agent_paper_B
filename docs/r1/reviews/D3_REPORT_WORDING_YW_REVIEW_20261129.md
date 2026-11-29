# D.3 report wording and Y(w) independent review

29 November 2026 · Tier E · `local/20261129-03` Unit B and `local/20261129-04` · Fresh Codex reviewer `d3_review`

**ACCEPTED** for the code and checkpoint checks. Reviewed
`5e51a903e483b88c4fa03efbbd07cf3ccd59dfa6` on
`137105071d8c8419cdd03f9ed78406a838d7ac8f`.
The two-file diff matches the author's backup at `9e8bce12` verbatim, with
SHA-256 `2573e154d94c7e4677894c4e672d65cfe080caf18c83a08cd4027563b2b53533`.
The reviewer independently compared 270 synthetic combinations of D.3a and
D.3b Holm directions, including the D.3b not-run case. Categories, pass/fail/STOP
row IDs, STOP note and the presence of notes and qualifiers matched base. The
legacy headline key remains present and is now null. No other production
consumer uses the removed text or headline field. Groups, contrasts, seeds,
caps and verdict rules are unchanged.

The §8 builder and budget curve were checked end to end with synthetic campaigns
at 20, 20, 18 and 9 runs, sigma 0.5 and an optional repetition. At 5, 10, 15 and
20 runs, the output contains means, reached counts 4, 3, 3 and 2, and
`missing_w` counts 0, 1, 1 and 2. Reached W uses final audited Y. Unreached
snapshots are null, the optional repetition is excluded and the budget cells
carry no p-value or verdict. The builder requires an audit for reached points
and rejects one for unreached points. The base and candidate agree. No
additional checkpoint changes are needed. `git diff --check` passed.

The new script SHA-256 is
`e10118d32203b77e35399c72ddd63f442dd3fb137b2f6f72830ffd69576c42bb`.
The tests SHA-256 is
`704b599d17fa7241e75324f4a179cf09aae5ec280fcdda4f39dc7746c43f5229`.
Revision 7 still requires reviewed Ada setup, exact-runtime P7 and engineering-ID
route records. After those receipts, bind the reviewed analysis pins in §9
and §14, review, obtain the author's signature, freeze, complete step (8),
rebind the note and obtain P9. Frozen revision 6 stays fixed.
