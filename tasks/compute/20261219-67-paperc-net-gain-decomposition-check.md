# compute/20261219-67 — P0 · Paper C: small exact check of the net-gain decomposition (tier 1, Mac CPU only)

for: compute · written 01:04 CET 19 Dec · **-63 always first**: if the confirmation watch, a STOP or the end of the continuation needs you, drop this card at once.

Rules for every card of this round (author decision relayed 19 Dec): the §4A confirmation and its audit have absolute priority; compute -63, its locks, budget, blinding, analysis, resources and watch stay exactly as they are; no file of the running confirmation is touched and no closed read is reopened; no B GPU or B host CPU is used. Released or permitted development records only; descriptive only; no new data collection. Canonical files, runbook §4I, PLAN and Paper C's outline/LaTeX are being edited by Codex: do not edit them. In particular: run only on the Mac's CPU (or another idle CPU outside deepthought2 and deepthought); no remote job, no host session.

Check exactly, on small cases where everything is enumerable, the decomposition of net gain into **full-information value**, **observable-information value** and **realised policy value** (and the two gaps between them) as stated in `canon/PAPER_C_PLAN.md` and the Paper C theory files under `paperC/docs/`. Order: (1) theory: state the identity and its assumptions, verify on hand-built instances; (2) only then, if needed, existing released Paper C data (exact controls result) — no new collection. Report each instance, the three values, the identity residual (should be 0 to float tolerance), any case where it fails and why. Report on `coord/compute`.

## Addendum 1 · 01:05 CET 19 Dec · author's detail on the original proposal (relayed); -63 untouched

**Target made precise.** The P0 object is Paper C's oracle_v3 synthetic Q2 (`docs/r1/proposals/paperc_icml_outline_20261213/PREDICTION.md` on main): a mixture over the 37 environments where the policy **first forms the posterior over environments given the same visible features, then decides**; compared with (a) the upper bound that knows the environment and (b) the frozen linear policy. No group/environment identifier may reach the posterior policy (no group cheating); show the code path that guarantees it. Theory and permitted development checks only; any formal evidence I send to Science as needed.
Keep any result already produced under the earlier wording, labelled as such; use new results only within existing permissions; do not widen any read.

## Addendum 1 · 01:16 CET 19 Dec · Science REVISE (case 20261219-c-decomposition-67-reading; ruling in `reports/20261219-c-decomposition-reading/SCIENCE_RULING.md`)

-67 stays a **post hoc development calculation**. All of the following on the Mac CPU, same boundary, -63 first, one delivery:
1. **Ties:** the report's "strict keep on ties" contradicts its equations and the protocol. State the rule used, make it **discard on zero** for all four rules (immediate, full, observable, fitted) as the protocol says, recompute, and show which values change.
2. **Provenance:** reconcile every source pin (commit, path, SHA-256 of the released files used); verify the frozen recommendations of the fitted rule against the released records; report weighted coverage (37 profiles × 4 budgets × 17 margins × probability-weighted cues) and that it sums to 1.
3. **Loss accounting, overall and by group (single, opposing, null), each rule against immediate:** counts and probability mass of beneficial switches B, harmful-switch losses H, missed gains M on agreements with a suboptimal immediate rule, cancellations and neutral switches; verify **G = B − H** and **G_full − G = H + M** exactly.
4. **H3 explicit:** averaging the world-wise maxima gives 7/60 while maximising after pooling gives 0; show both.
5. Ratios: G_obs/G_full, G_fit/G_full, G_fit/G_obs (only the last measures recovery of observable headroom); undefined where the denominator is ≤ 0.
Report on `coord/compute`. Manuscript use waits for a prospective evidence stage (see -69 addendum 3).
