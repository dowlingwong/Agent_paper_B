# local/20261219-65 — P0 · Paper B: loss profile of the 520 P3 acceptances (tier 1, records only)

for: coordinator / science

## Stated before the work

- **Task ID.** `local/20261219-65` (P0, tier 1, records only, card + addenda 1 and 2 at fetched `origin/coord/coordinator`). Scope: reconcile and classify the published C1 Sweep 2 acceptances over the seven primary tasks, report identifiable counts/shares, bounds where published per-node summaries permit, and mark the rest not identifiable. Released/published summaries only: no C1 raw read or reopening of any C1 file; no §4A resource, B GPU/host CPU, new collection, canonical/PLAN edit, model, launch, read, retry or remote job; D.3c stays P2 and untouched.
- **Pause and holder.** Checked first and again before delivery: `/Users/wongdowling/Documents/agent_paper_B/.work-edits/paperbc-flow/PAUSED` absent; `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `origin/coord/coordinator:COORDINATOR` names the same Claude Code session; `STATE.md` records RUNNING under the 16 Dec owner restart. No pause or holder blocker.
- **Base SHAs at start.** `origin/main` `66f9a4c13ce53e0a57d1a4552a00bd1eab09eb91`; `origin/coord/coordinator` `d0861db58258c538de21434dcaf65018ff2e0897`; `origin/coord/local` `63386231ac5dafa6db5d5c2de315d3e02c3e3704`; published manuscript pin `7918fca3ae98dc09a6fb757ef09335b2eba03cc8`. Card `tasks/local/20261219-65-p3-acceptances-loss-profile.md` and its addenda 1–2 read at the coordinator tip.
- **Read from fetched refs.** `canon/SCIENTIFIC_AUTHORITY.md`, `README.md`, `LOCAL_BRANCHES.md`, `WORKTREES.md`, `PAPER_B_PLAN.md`, `PAPER_C_PLAN.md`, `COMPUTE.md`, `agents/local_worker/SOUL.md`; both runbooks `AUTOML_AS_DAC_NEXT_PHASE_20261126.md` and `BATCH_EXECUTION.md`; `docs/r1/proposals/PAPER_B_ICML_EVIDENCE_HANDOFF_20261216.md`; relevant PLAN §10 rows (`R1-BC-THREE-TIERS`, `R1-BC-STAGE-SCOPE`, `R1-BC-CONTINUOUS-DISPATCH`, `R1-BC-EXPERIMENT-TIME`, `R1-BC-EFFECT-SIZE`, `R1-BC-ICML-FOCUS`, `R1-BC-RESEARCH-QUESTIONS`, `R1-BC-GENERALIZATION`, `R1-BC-MODEL-STUDIES`, `R1-BC-DACBENCH`, `R1-LOCAL-BRANCH-LIMIT`, `R1-WORKTREE-LIMIT`, `R1-B-4A-CONFIRMATION`). Changed inputs used: card -65 and addenda 1–2; `STATE.md` updates of 19 Dec; PLAN row `R1-BC-EFFECT-SIZE` and runbook §4I; published manuscript `7918fca3a` `generated/c1-pooled.tex`, `generated/c1-tasks.tex`, `sections/app_results_main.tex`; published C1 first-reader review at `origin/main` `66f9a4c13` §3.1–§3.2 and §4 item 7. No outcome, label, protected or sealed file opened.
- **Existing work inspected.** Assigned worker home `/Users/wongdowling/Documents/agent_paper_B-workers/local` is on inherited temporary local name `mac-screen-arff-content-20261127` at full SHA `cb684870f939eec3a32b499a11a6bcce44d4dd57`, with its 5 modified `sweep2/t1_tasl/g5_*.py` files and 12 untracked 2026-11-27 proposal/review/test/addendum files; preserved untouched and not released. `origin/coord/local` checked before work; no `-65` report or work existed. No prior result under the earlier card wording existed in this worktree; none is superseded here.
- **Slots, limits and jobs.** Reused the owner-released, verified detached report slot `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/local-report-20261213-90-storage-inventory` at fetched `origin/coord/local` `63386231ac5dafa6db5d5c2de315d3e02c3e3704` after `tools/worktree_budget.py --check-reuse` passed (rc 0). **Zero local branches created.** No worktree added, removed, pruned or detached for another worker; all inputs read with `git show`/`git rev-parse`. Shared counts: worktrees **321/32** (full, additions frozen; over by 289 inherited), local branches **24/20** (over-limit inherited; Local created none). No Local/remote job, submission, attempt or billing ID created or changed; no background job left.
- **Next action stated before the work.** Compute the five-class loss profile and severe-loss bounds from the published C1 Sweep 2 summaries only, then deliver on `coord/local`. Done.

## Result (five lines)

- **The 520 split reconciles exactly.** Published C1 Sweep 2 primary-seven keeps: **188** with Δ≤0, **162** small positive (`0<Δ<δ_n`, 350−188), **170** at or above the margin (`Δ≥δ_n`, 520−350); sum 520. Discards: **1,078** nonpositive (1,695−617), **443** small positive missed (617−174), **174** at or above the margin; sum 1,695. Source: C1 first-reader review §3.1 and manuscript `generated/c1-pooled.tex` at `7918fca3a`. P3 is the split; both memory modes pooled; Sweep 1 and the all-eight sensitivity stay separate.
- **Five classes from published summaries.** Keeps: 162 small positive (**31.15%**) and 170 at/above margin (**32.69%**) are identified; the three nonpositive classes `Δ≤−δ`, `−δ<Δ<0`, `Δ=0` inside the 188 (**36.15%**) are **not identifiable**. Discards: 443 small missed (**26.14%**) and 174 at/above margin (**10.27%**) identified; the 1,078 nonpositive (**63.60%**) cannot be split into the three nonpositive classes. `Z=1,446/2,215` (**65.28%**) pools actions and does not separate exact ties or small signs.
- **Severe accepted-loss count bounds.** For `Δ≤−δ_n` among the 520 keeps, the pooled published summaries give **[0, 188]**; per-node published FKδ, MKδ and Z give the summed per-task bound **[0, 171]** (derivation and conservative rounding in §3; marked for Science to check). Magnitudes, raw/σ cumulative loss and worst-1/5/10% concentration are **not identifiable** from published summaries (no Δ magnitudes are published).
- **Rejections, missed gains and utility.** The 1,695 measured discards carry independent ten-seed audited labels: 1,078 nonpositive (loss avoided), 443 small positive missed, 174 at/above margin missed (617 missed in all). Skipped/unexecuted runs (primary seven: 2,181 duplicate, 392 invalid, 0 no-op; 2,573/5,040 wasted runs) have no independent label and are not scored. Utility `B−H−C` per class and in total is **not identifiable** from the published summaries (no magnitudes or run-price/class costs published); no development sample was mixed in.
- **Tier 1 records-only finding.** No code, test or full suite applies; no Science review or extra signature requested. Coordinator technical acceptance and dispatch own the next step.

## 1 · Published sources, digests and script

Only published text summaries were read; `c1_rates.json`, the C1 result directory and all raw/protected rows were not opened.

| Item | Commit / path | SHA-256 |
|---|---|---|
| C1 first-reader review | `origin/main` `66f9a4c13ce53e0a57d1a4552a00bd1eab09eb91`: `docs/r1/reviews/C1_FULL_FIRST_READER_REVIEW_20261213.md` | `6645368b739bd6a44d5be6d578f95e7b0f3a00d9a850edb178d36ee79a832ebb` |
| Published manuscript pooled C1 table | manuscript `7918fca3ae98dc09a6fb757ef09335b2eba03cc8`: `generated/c1-pooled.tex` | `2feb4ccd0fa296a3b2666732ba915b86ad1ee3f76a3bc45dd8beb3cadc700c31` |
| Published manuscript per-task C1 table | same commit: `generated/c1-tasks.tex` | `4071e6d21298b674a4b158c79f47f1afa41871bb56e887b039f355819fca41a9` |
| Published manuscript C1 text | same commit: `sections/app_results_main.tex` | `f1283a181958351ab56ed5070412b8fe26408813d272aa4ae3b6f63c393c3bde` |
| Verification script | `.scratch/card65-work/check_c1_loss_profile.py` | `45aba96faf03108f553ded1c928b0623b7df05f0d1c6d7f848b13dec697e9ea7` |
| Script output and log | `.scratch/card65-work/c1_loss_profile.json` = `.log` | `1bf3c9d451da9bd4e3a5a043ccd9bc56e24869056e5b99b3d89474b7b6c2eb6b` |

The script parses the four saved published files, asserts every pooled denominator/numerator and the per-node exact FK/MK counts and denominators, checks the printed 2-decimal manuscript rates against them, derives Z counts from the review §3.2 three-decimal rates (sum 1,446), and enumerates integer FKδ/MKδ counts consistent with the printed rates and published pooled totals.

## 2 · Definitions and the published 520 split

Published definitions (review §3.1, manuscript `sections/app_design.tex`): Δ^aud is the ten-seed paired audited mean, higher is better; δ_n is the task's practical margin in raw units (0.002 on digits, breast-w, credit-approval, wdbc, tabular; 0.0051 on climate, 0.0040 on ionosphere, 0.0034 on sonar). FK/Discard counts are over audited decisions from Sweep 2 on the seven primary tasks, both memory modes, 520 keeps and 1,695 discards = 2,215 audited edits. FKδ is kept with Δ<δ_n; MKδ is discarded with Δ≥δ_n; Z is all audited edits with |Δ|<δ_n. The published coverage has no missing campaigns (`left_out_campaigns=[]`, 100% label/evaluation coverage), so no audited edit is counted as not comparable; Sweep 1, all-eight (WDBC) and the 181-edit development replay are separate populations and are not mixed in.

| Published quantity | Count | Definition |
|---|---:|---|
| Audited edits A | 2,215 | Sweep 2, seven primary tasks |
| Keeps K | 520 | FK denominator |
| Discards D | 1,695 | MK denominator |
| FK (keeps Δ≤0) | 188 | nonpositive keeps |
| FKδ (keeps Δ<δ_n) | 350 | 188 nonpositive + 162 small positive |
| MK (discards Δ>0) | 617 | positive missed gains |
| MKδ (discards Δ≥δ_n) | 174 | at/above-margin missed gains |
| Z (all actions, \|Δ\|<δ_n) | 1,446 | near-zero pool, both actions |
| Published split of 520 | 188 / 162 / 170 | Δ≤0 / 0<Δ<δ_n / Δ≥δ_n; sums 520 |
| Published split of 1,695 | 1,078 / 443 / 174 | Δ≤0 / 0<Δ<δ_n / Δ≥δ_n; sums 1,695 |

## 3 · Five classes and bounds

### 3.1 Identifiable counts and shares (published summaries)

| Action | Class | Count | Share of its action | Status |
|---|---|---:|---:|---|
| Kept (520) | Δ ≤ −δ_n (severe loss) | not identifiable | — | inside unresolved 188 |
| Kept (520) | −δ_n < Δ < 0 (smaller loss) | not identifiable | — | inside unresolved 188 |
| Kept (520) | Δ = 0 exactly (tie) | not identifiable | — | inside unresolved 188 |
| Kept (520) | 0 < Δ < δ_n (small gain) | **162** | **31.15%** | identified = 350−188 |
| Kept (520) | Δ ≥ δ_n (gain at/above margin) | **170** | **32.69%** | identified = 520−350 |
| Discarded (1,695) | Δ ≤ −δ_n (loss avoided) | not identifiable | — | inside unresolved 1,078 |
| Discarded (1,695) | −δ_n < Δ < 0 (smaller loss avoided) | not identifiable | — | inside unresolved 1,078 |
| Discarded (1,695) | Δ = 0 exactly (tie) | not identifiable | — | inside unresolved 1,078 |
| Discarded (1,695) | 0 < Δ < δ_n (small gain missed) | **443** | **26.14%** | identified = 617−174 |
| Discarded (1,695) | Δ ≥ δ_n (gain at/above margin missed) | **174** | **10.27%** | identified = MKδ |
| All audited (2,215) | \|Δ\| < δ_n (near zero, both actions) | **1,446** | **65.28%** | pools actions/signs |

The unidentifiable cells are **not** missing records: the published summary aggregates them. No value is imputed. The severe accepted-loss count is bounded next; cumulative magnitude sums and concentration cannot be bounded without magnitudes.

### 3.2 Published per-node data and derivation of the severe-keeps bound

Per task, using the published review §3.2 exact K/D and FK/MK counts, published Z rates, and manuscript `generated/c1-tasks.tex` per-node FKδ and MKδ rates: let

- positive tail at/above margin `P_i = (K_i − FKδ_i) + MKδ_i`;
- negative tail below −δ_n `N−_i = (A_i − Z_i) − P_i` (since `Z_i` counts `|Δ|<δ_n`, outside Z is exactly `Δ≥δ_n` or `Δ≤−δ_n`);
- nonpositive keeps `K0_i = FK_i`; nonpositive discards `D0_i = D_i − MK_i`.

Then severe kept losses satisfy, as in runbook §4I P0,

`severe_keeps_i ∈ [max(0, N−_i − D0_i), min(N−_i, K0_i)]`.

Pooled: `P = (520−350)+174 = 344`, `outside Z = 2,215−1,446 = 769`, `N− = 769−344 = 425`, `D0 = 1,695−617 = 1,078`, `K0 = 188`, giving **pooled [0, 188]** severe keeps. No exact-boundary ambiguity arises because `Z` uses `<δ_n`, while the high tail uses `≥δ_n` and the low tail `<−δ_n` / `≤−δ_n`.

Per-node published summaries do not print FKδ/MKδ as counts; the script uses feasible integer counts consistent with the printed 2-decimal rates and exact published pooled totals: FKδ counts are unique (26, 16, 41, 65, 56, 32, 114; sum 350); Z counts are uniquely recovered from the review §3.2 three-decimal rates and exact denominators (262, 258, 189, 226, 109, 114, 288; sum 1,446); MKδ has 35 feasible integer assignments (sum 174, and the published degenerate sweep-2 breast-w MKδ = 0/262). Taking the minimum lower and maximum upper over all feasible assignments gives the conservative per-task bounds below. Their sum is **[0, 171]** severe keeps out of 520. Marked **for Science to check**.

| Primary task | Keeps K | FK | FKδ | Small keep (0<Δ<δ) | High keep (Δ≥δ) | Z | Discards D | MK | MKδ feasible | Small missed | Nonpositive discards D0 | N− feasible | Severe keeps bound |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---|
| digits_mlp | 65 | 5 | 26 | 21 | 39 | 262 | 314 | 139 | 46–48 | 91–93 | 175 | 30–32 | **[0, 5]** |
| openml_breast_w | 16 | 8 | 16 | 8 | 0 | 258 | 262 | 59 | 0 | 59 | 203 | 20 | **[0, 8]** |
| openml_climate | 50 | 29 | 41 | 12 | 9 | 189 | 227 | 92 | 15–17 | 75–77 | 135 | 62–64 | **[0, 29]** |
| openml_credit_approval | 101 | 38 | 65 | 27 | 36 | 226 | 197 | 64 | 15–16 | 48–49 | 133 | 20–21 | **[0, 21]** |
| openml_ionosphere | 85 | 49 | 56 | 7 | 29 | 109 | 205 | 68 | 34–35 | 33–34 | 137 | 117–118 | **[0, 49]** |
| openml_sonar | 71 | 29 | 32 | 3 | 39 | 114 | 228 | 97 | 54–55 | 42–43 | 131 | 91–92 | **[0, 29]** |
| tabular_mlp | 132 | 30 | 114 | 84 | 18 | 288 | 262 | 98 | 4–6 | 92–94 | 164 | 82–84 | **[0, 30]** |
| **Sum (seven)** | **520** | **188** | **350** | **162** | **170** | **1,446** | **1,695** | **617** | **174** | **443** | **1,078** | **425** | **[0, 171]** |

Per-task small and high classes use the exact FKδ counts above; the small-missed range uses feasible MKδ; shares per task can be formed from the same denominators but were not printed in the summaries as counts. The upper bounds are counts only, not losses.

## 4 · Rejections, skips, missed gains and utility

- **Measured discards with an independent label (1,695).** Each discard has a ten-seed fresh-seed audited Δ (`Δ^aud`) not used by the original keep decision: 1,078 nonpositive (loss avoided), 443 positive below δ_n missed, 174 at/above δ_n missed; total positive missed = 617. Counts and shares above.
- **Skips without an independent label (not scored).** Primary-seven Sweep 2 wasted runs: 2,181 duplicate runs + 392 invalid runs + 0 no-op runs = 2,573 of 5,040 runs (wasted-run share 0.511); 423 invalid rows cost 392 runs and 31 cost no run. Duplicates/invalid/no-op proposals were not executed or audited; they have no realised outcome and are not comparable, not scored, not imputed. The all-eight duplicate count (2,512 runs) is a different denominator and is not mixed in.
- **Utility `B − H − C`.** With `B=Σ_keeps[Δ]_+`, `H=Σ_keeps[−Δ]_+`, missed gain `M=Σ_discards[Δ]_+` (reported separately, never subtracted again), and `C` the cost of charged runs in the same units: counts of some classes are known, but no Δ magnitudes and no C1 run-price/class costs are published in the named summaries. Therefore `B`, `H`, `M` magnitudes, `C`, and `U=B−H−C` per class and in total are **not identifiable** from the published summaries; they are marked not identifiable, not zero.
- **Independent development sample.** None used or mixed in. The permitted published summaries do not give an independently labelled development sample of acceptance-loss classes; the 181-edit Kev replay is a different population, model and estimand and is left out rather than mixed with C1.

## 5 · Delivery, slots, jobs and next

- **Report-only delivery.** No `r1/` or `sweep2/` code changed, so no remote task branch and no tests/full suite apply under tier 1. Report pushed from detached HEAD of the report slot to `HEAD:refs/heads/coord/local` without force; advertised SHA verified after push.
- **Report slot.** `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/local-report-20261213-90-storage-inventory`, clean/detached at fetched `origin/coord/local` `63386231ac5dafa6db5d5c2de315d3e02c3e3704`; `tools/worktree_budget.py --check-reuse` passed before use. Remaining dependency on release: Coordinator acceptance/publication and next owner's release, exact path/SHA check and `--check-reuse`.
- **Inherited temporary local name.** `mac-screen-arff-content-20261127` at full SHA `cb684870f939eec3a32b499a11a6bcce44d4dd57` remains in `/Users/wongdowling/Documents/agent_paper_B-workers/local` with its old modified/untracked 27 Nov screening WIP preserved; not released. Remaining dependency: Coordinator collection after acceptance. No other inherited name; zero new local branches.
- **Limits and jobs.** Worktrees **321/32** (full, additions frozen; inherited excess 289), local branches **24/20** (over-limit inherited; Local created none). No Local/remote job, submission, attempt or billing ID created or changed; no background job left running; D.3c remains P2 and untouched; all pins, STOPs, attempts and limits preserved.
- **Review verdict / tier.** Tier 1 records-only finding; no Science review, stage approval or extra signature requested. **Next:** Coordinator technical acceptance; Science may check the per-task severe-loss count bound derivation; Writer/Science use the identified counts and keep the three unresolved nonpositive cells open. After delivery the queue is refetched; next ready Local card is `-66`.
