# Digits E2: how much can a better decision buy? · local/20261214-02

**Keep Q1 at design only.** On these development forks even choosing the better observed action in hindsight buys 0.000859 accuracy over the best five-point cutoff, or 0.000279 if always-keep is eligible. Neither number bounds a new campaign. The main visible change is willingness to keep, not evidence of useful planning.

| Development panel | B vs K | B vs S | S vs K | Manager cap reached |
|---|---:|---:|---:|---:|
| a03: 60 roots × 20 decisions, bounds / 1,200 | 900–1,139 | 601–889 | 60–299 | 0/60; 20 calls each |
| Fork: one uniform decision per root, exact / 24 | 23 | 17 | 6 | 0/24 references; 0/96 branches |
| Same forks, S expanded to include K | 23 | 23 | 0 | same paths |

Counts are shadow disagreements on logged states, not simulated paths. B keeps iff z = m̂/σ_node > 0, K always keeps, S keeps iff z > h. Use the pre-action G2/digits/A1 posterior (σ_node = 0.0066133228), not an audit or the raw measurement. Fifteen measurement ties sit at z ≈ −0.010. The 20-run cap ended the campaigns before the 80-call cap; this says nothing about other policies' call use.

**Tuning proxy.** Join the reviewed development export by root and trial (54072–54095; weight 20 each). Average terminal keep minus discard over repetitions 120226/120227 within each root to get q. Maximize mean `q × 1[z > h]` relative to discard, with both actions followed by N0. In v1.0 tie order h = (0, −0.25, +0.25, −0.5, +0.5), values are (0.000157, 0.000377, 0, 0.000534, 0). **S = −0.5**, keeping 18/24 vs B's 1/24. Add K last and **S = K** (0.001114). Leave out each root and refit: 24/24 unchanged in each grid, zero jackknife spread; a boundary optimum, not precision about the population. Mean `max(q,0)` = 0.001393 bounds any action rule on these same observed pairs; subtract each S value before rounding. This noisy oracle sees outcomes; it is not a deployable effect.

**a03 bounds.** Transfer h = −0.5, not a refit. Unit-weight inverse-CDF ranks 60, 300, 900, 1140 have z ≈ −1.040, −0.267, −0.010, +0.763. Thus ranks 300–900 switch from B to S; at most the 889 with |z| ≤ 0.5 can switch. The other columns count z ≤ 0 and z ≤ −0.5 respectively. The published summary lacks individual forecasts and paired start/terminal audits for SD(Y). No alternate full trajectories, Q1 tuning block, power or futility verdict; changed incumbents can change future proposals. The 0.002 campaign margin cannot decide this single-switch comparison. Keep the Q2 late STOP; resolve comparator and sequencing before considering collection.

[Inputs and governance (SHA-256, commit:path)](INPUTS.sha256). Only published a03 and fork development summaries and the existing reviewed development export supply observations. None is a protected partition. No test/evaluation, sealed source access, new collection or launch.
