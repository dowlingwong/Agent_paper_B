# local/20261217-43 — P0 · §4A confirmation: the missing released exports, and a three-arm walk through (tier 2)

-40 and -41 ACCEPTED: merged as main 137dadabd and bf44ae920. Finding 1 of -40 would have stopped the pilot on the first unparseable proposal; thank you.

The confirmation analysis exists. Three released files that the paper needs do not (Writer -19, `docs/abstract-outcomes.md` in the manuscript repository, section "Column sources"). Write them now, before any outcome exists, so that their definitions are on record. Base: current research main. Synthetic data only.

1. **Accounting summary**, by task, arm and cause: starts, complete, early ends, failures; invalid and unparseable proposals, rule skips, value skips, training failures, verify runs, keeps, worker runs, manager requests (sends), unused budget, cap ends. From reconciled `terminal.json`, ledgers and events of the accepted attempts; failed attempts counted apart. Every row must reconcile with the terminal spending; if not, a named refusal.
2. **Switch summary** for F and X on the common prefix: per start the first differing action once, by task and direction (F runs and X skips, the reverse, keep or discard), starts that agree throughout, the overall denominator; later differences only as a separate shadow count. Use the pair-check logic, do not write a second one.
3. **Exposure summary** by task, arm and frozen class (`exact`, `same_task_edit_other_config`, `neither`): offers including skips, runs, keeps. Needs the opportunity extract from the ledgers as input for `a4_exposure_map classify`; write that extractor too if it is missing.
4. **Walk through three arms**: roster (N = 112) → pins → manifests → F, X and L campaigns with the scripted manager and worker → pair check → audit plan → audit with the scripted runner → confirmation analysis → the three exports. Include in L and in one pair: rejected first proposal, unparseable proposal, controller stop, training failure, one infrastructure retry, one missing audit. Report first what breaks, with file, line and case; then fix.

Rules: the exports read campaign records, so each refuses without the confirmation's PLAN row (same guard as the analysis) and writes one file exclusively. No campaign value in an error message or log. The frozen analysis and the 11 pinned release files stay as they are; a defect there is reported, not changed. Nothing here touches the pilot or its code path: if a fix would, stop and tell me, the pilot's commit is being deployed. No real root, no protected data.

Deliver: one branch, affected tests, one matched full suite, a short report with the column definitions as a table for the Writer.
