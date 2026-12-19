# local/20261219-74 — P0 · §4F four-arm comparison on new starts: implementation (tier 2), parallel to Science's design review

for: local · written 01:52 CET 19 Dec · after -78.

Authority: owner instruction of 19 Dec relayed by Codex ("我同意你说的建议并行的三件事，以及新资源分配。去做，修改现有实验顺序和新增计算预算，修改 runbook，启动新实验"), recorded by Codex as R1-BC-PARALLEL-DEC19 (PLAN, runbook, canon on `codex/bc-parallel-20261219`, merged on delivery). It supersedes "after §4A" and "Mac only" **for these three work items only**. **-63 stays untouched and first**; nothing here may touch deepthought2's L40S pair, the confirmation roots, or charge anything to -63. Engineering and qualification (tier 2) launch now; any evidence stage starts only after Science ACCEPT and its PLAN row, which I obtain. Count every failed attempt against the cap. All remote submissions are recorded with their IDs in your report.

From your -70 packet (`coord/local` bed87780b): implement what the stage needs, reusing the §4A tooling where it fits without changing any §4A file: the disjoint roster and audit-seed blocks (11,300,001–, 11,400,001–) with a full collision scan against every published registry; the four arms (Kev-Decision, Kev-Pred, fitted LADDER, History-only) with their pins; the two locked refit configurations; the pin builder for the §4F roots; the frozen analysis of the primary contrast Kev-Decision − Kev-Pred with LADDER and History-only as references. **Caps for the stage (owner, via Codex): ≤ 364 starts, 2 GPU-h engineering + 2 refits + 260 campaigns' actual summed GPU-hours, 48 audit CPU-hours.** Science reviews the design in parallel (case 20261219-b-4f-design); adopt its ruling when it arrives. Affected tests only; report on `coord/local`.

## Addendum 1 · 01:56 CET 19 Dec · units correction; Science design

**Units correction (owner, relayed 01:56 CET 19 Dec):** the §4F "260" is **260 GPU-hours of campaign execution (summed actual card-hours)**, not 260 campaigns. Up to **364 fresh starts × 4 arms = 1,456 campaigns** within that cap, plus 2 GPU-h engineering, 2 GPU-h refits and 48 audit CPU-hours. All four arms stay. Research main now `55ba2f4f42fd43f9a3bccf49e54631088df548e6` (R1-BC-PARALLEL-DEC19 merged; runbook "parallel experiments and budgets"). Science accepted a design draft (case 20261219-b-4f-design, ruling `reports/20261219-sci-packets/B4F_DESIGN_SCIENCE_RULING.md`) on the wrong count reading (63 starts); I resubmit it as v2 with the GPU-hour cap and N frozen from Compute -75's qualified per-campaign cost, N ≤ 364, equal per task (multiple of 7). Implement everything of that ruling that does not depend on N now: four arms and locked refits; equal-task mean of paired Kev-Decision − Kev-Pred, oriented final-minus-start averaged over the ten audit seeds, divided once by frozen σ_node; two-sided 95 % stratified paired t interval with Satterthwaite df; +0.20 reported separately; near-balanced arm-order permutation within task; first actionable disagreement only on matched pre-action histories; outcome-blind checkpoint after the first four-campaign start; roster/audit builder parameterised by N (block 11,300,001–, audit 11,400,001–), collision and configuration disjointness checks, source-only refit lineage, frozen policy identities, task scales, missingness and divergence rules.

## Addendum 2 · 01:59 CET 19 Dec · Science ACCEPT, design v2 (`reports/20261219-sci-packets/B4F_DESIGN_V2_SCIENCE_RULING.md`)

Design accepted (draft only; launch needs the stage ACCEPT and PLAN). **N = 7 × min(52, floor(260 / (30.8 c)))**, c = qualified summed GPU-hours per campaign on one fixed target configuration (from compute -75), frozen with N before exposure; starts 11,300,001–11,300,000+N, audit seeds 11,400,001–11,400,000+10N; equal per task, balanced arm order; redesign if fewer than two starts per task. Primary contrast descriptive at every N (no confirmatory or equivalence claim); report position to 0 and separately to +0.20. Everything else as your addendum 1. Your checks before launch: registry, configuration and exposure disjointness, source-only refit lineage, frozen policy identities, roster, task scales, scoring rules; 2,141→940→535 subsets descriptive only.

## Addendum 3 · 02:08 CET 19 Dec · run -78 pilot preparation concurrently

In the same round as -74, also do -78: review Codex's restoration code (821ad18f5) and draft the 64-root development pilot logic and stage request inputs. If one has to wait (e.g. a test run), work on the other. Report both; -74 first in the report.

## Addendum 4 · 05:41 CET 19 Dec · c is qualified; bind N = 364 and make the -74 tip final

Compute's r4 qualification PASSed (`coord/compute` df592addc): c = 0.056427638043637596 GPU-h per campaign, so **N = 7 × 52 = 364**.

**Make the code ready for the stage (Mac CPU):**
1. **Bind N = 364.**
   - starts 11,300,001–11,300,364;
   - audit seeds 11,400,001–11,403,640;
   - 52 starts per task;
   - a balanced arm order.

   Bind N as a **constant checked against the stage record**, not as a free parameter. Add a test that the roster, the seed blocks and the disjointness checks (registry, configuration, exposure) all hold at N = 364.
2. **Fix the minor from your -74 report.** The engineering `epoch()` raises on divergence. If the §4F production path can reach it, make the production path assign the scientific failure value and record the trigger, as in the pilot logic. If it cannot, say so with file:line.
3. **Checks before launch** (Science design v2): source-only refit lineage, frozen policy identities, task scales and scoring rules. List each with the test that covers it.
4. **Tests.**
   - Run the affected tests first.
   - Then run **one matched full suite**, final tip against base, with the same interpreter, flags and skips as -78 addendum 8. The result must be zero new FAILED or ERROR IDs. Run the torch modules under `hupdate`.
5. **Report** the final tip and its stage-inputs digest.

**Order.** This comes **first**. Do -79 addendum 3 (checking D.3c revision 4) while the full suite runs; D.3c is blocked on TASL-2 anyway.

## Addendum 5 · 07:11 CET 19 Dec · Science REVISE on the §4F stage: Local's items 2 and 3 (baseline identity)

Ruling: `reports/20261219-sci-packets/B4F_STAGE_SCIENCE_RULING.md`.

1. **Item 2 · Disjointness and identities, checked on the actual configuration.**
   - **Exposure and configuration.** Check them against §4A, D.3 and every earlier development use, with registries and ledgers by digest only. No protected read.
   - **Refits.** Bind the source-only refit inputs and the recipe.
   - **Policy identities.** Bind **distinct deployed K and P identities**, checked by digest at load.
   - **X.** Bind its information restrictions.
   - **Proposer.** Bind matched proposer settings across arms, and the **state reset between arms**, with a test.
   - **Policy routing.** The qualification sidecar alone does not establish routing in production. Show which policy each arm actually calls, with file:line and a test.
   - **Fallback.** Define the denominator (which calls count), the counting interval (per campaign, per start or per stage) and the consequence for endpoints (a campaign over the threshold is a STOP, and its endpoint is missing). Put the definition in code with tests.
2. **Item 3 · Baseline.** The ten shared baseline fits get a **separate start-and-attempt identity**, and are joined **only in scoring**. They are never read by search or refit, and their keys are refused by the guard everywhere else. Add tests.
3. **Tests.** Run the affected tests, then **one** matched full suite on the final tip. Report the tip and the new stage-inputs digest.

**Order.** This comes **first**. -78 addendum 11 (the pilot release suite) follows.

## Addendum 6 · 13:12 CET 19 Dec 2026 · Science §4F stage r2 item 3, Local part: actual intersection results

Science says the test names alone leave the guarantees unverified (`reports/20261219-sci-packets/B4F_STAGE_R2_SCIENCE_RULING.md`, item 3). Run your contract functions on the **real frozen inputs** at d008d6b11 / 3083cd6b9, using digest-only manifests and no protected reads. Publish the actual results as short JSON with counts and digests:
1. **Configuration and exposure.** The intersection of the 364-start configuration and exposure with §4A (pilot and confirmation), D.3, D.3c and prior development use: the counts per family, which should be 0, and the digests of what was compared.
2. **Refit.** The source-only refit recipe and inputs actually bound for K and P (digests, split names, included and excluded groups), and the deployed K/P identities with their digests. Confirm that K and P differ and that each matches its loaded refit.
3. **X restrictions.** The actual X information restrictions as resolved.
4. **Proposer and resets.** Proposer matching and state resets: the settings digest per arm, which must be identical.
5. **Fallback.** The exact fallback denominator; the interval and the consequences for the endpoint when a fallback occurs.

Mac CPU only. Keep the report short; it becomes a Science input.
