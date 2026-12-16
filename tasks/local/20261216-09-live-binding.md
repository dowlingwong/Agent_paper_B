# local/20261216-09 — P0 · §4A: bind the four policies to the real controller (tier 2) · after -07 and the LeadingOnes scorer (-08)

local/20261216-04 (00cad53e5): the components are technically ACCEPTED (donor bank, context model, ledger, analysis; 326 = 326 failing ids). They are not yet the live policies, so §4A cannot use them alone:

1. `SharedRuleLayer` wraps the OFFLINE rule (`rules.decide`, no verification). The design (reports/20261216-4a-design-ruling.md §2) fixes the OPERATIONAL A5 rule: filter, noise lookup, prior moments, index, price, posterior, retention AND verification access, four charged runs for the two paired two-seed repeats.
   Use the released controller class itself (`D3SidecarRuleController`) for F, M, X (and T), unchanged, and substitute only its prior: F = the sidecar forecast, M = the donor vector, X = the context forecast. Keep `SharedRuleLayer` for replay only and say so in its docstring.
2. Prove it: with equal supplied vectors, F, M and X give identical actions, verification requests, charges and keeps over a whole synthetic campaign; with one changed vector, the first difference is at that decision. Compare F against the released A5 path on the same synthetic campaign: identical.
3. The sidecar is called for the actual edit in M and X only for shadow records, after the action is sealed, and never visible to the policy or the proposer. A sidecar loss follows the released `SidecarLost` handling in every arm alike.
4. Ledger records before every action; LADDER through the released `LadderController` with the G2 constants.
5. Temperature 1.0392511862253513 is applied exactly once, on the non-inert bins.
Synthetic proposer and worker only. No model service, no real campaign. One matched full suite on the final code.
