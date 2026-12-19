# compute/20261219-69 addendum 4 — digest erratum and reference outputs in schema `paperc_repro_v1`

for: coordinator / science · 19 Dec 2026 · **no recomputation of results; reference file built from existing -67 addendum 1 and -69 addenda 1–3 result files only**

## Task, base and next action

- **Task ID.** `compute/20261219-69` addendum 4 (P1, tier 1, Mac CPU only; Paper C reference outputs), card
  `tasks/compute/20261219-69-paperc-signal-reliability-design.md` from fetched
  `origin/coord/coordinator` **`d5af69c72`** (addendum 4 read; card text unchanged from `61658089e`
  where addendum 4 first appeared). Authority/changed inputs: `origin/main`
  **`66f9a4c13ce53e0a57d1a4552a00bd1eab09eb91`**, SPEC v1 at
  `reports/20261219-c-repro-stage/SPEC.md` on `coord/coordinator` (sha256
  `cb5d85fd…`; file read in full at delivery), `canon/PAPER_C_PLAN.md`, §4I.
  Prior reports: `coord/compute` **`4be2b285d`** (`-69` addenda 1–3) and **`bcb77d28c`**
  (`-67` addendum 1), both fetched and verified below.
- **Pause and holder checked first and again before delivery.** Owner pause marker
  `/Users/wongdowling/Documents/agent_paper_B/.work-edits/paperbc-flow/PAUSED` absent;
  `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched
  `origin/coord/coordinator:COORDINATOR` names the same Claude Code session; `STATE.md`
  RUNNING under the 16 Dec owner restart. No pause or holder blocker.
- **Next action stated before work.** Correct the -69 report digest erratum with one line;
  recompute and confirm every digest in both the -67 addendum 1 and -69 reports against the
  published files and `origin/main` source pins; write `reference_outputs.json` in schema
  `paperc_repro_v1` from existing result files only (every field of SPEC §4 for every level,
  rule and group, exact rational strings, explicit missing fields), give its SHA-256 and the
  field mapping, and check the observable rule is exactly SPEC §3. No scoring, no new data,
  no host session/remote job, `-63` first and untouched.
- **Next after this report.** Coordinator submits the C reproduction stage packet (SPEC v1 +
  this reference file) to Science; Local's independent reproduction runs only after stage
  ACCEPT and PLAN row. `-68` addendum 4 is next on the same Mac-CPU boundary; `-63` continues
  first.

## Result (five lines)

- **Erratum (one line, as requested).** The `-69` addendum 3 report prose shows digest
  `e60b7d468b1b5a3d04f1b2418f8f0c2dfb6a7a3fe34a4b9c2a0a9d2d4a8a5f0c` for
  `design_69_add3.py`; the file and `SHA256SUMS` give the correct
  `e60b7d46dfe2c0bb4da0daeb91d00887cbd4c6cbd274dd1e5781e99c48de1144` (also recorded in
  `hashes_69_add3.txt`).
- **Second stale digest found and recorded.** `hashes_69_add3.txt` lists
  `add3_tables.md` as `8d003591a5ebfe16cff75c14e8393a3d700eadf0086ed51c70478a42e91aa485`;
  the published file (and `SHA256SUMS`) is
  `0d78c89631cd72f52954790f0f44e8d2272eb130a4892028a7fec54c793053b8`. The report prose did not
  claim a digest for `add3_tables.md`. Every other 64-hex digest in both report texts, every
  `SHA256SUMS` entry, every `hashes_*.txt` entry and every source pin in `pins_hashes_add1.txt`
  matches its published file / `origin/main` `66f9a4c13` blob (details below).
- **Reference outputs.** `reference_outputs.json` (schema `paperc_repro_v1`) is written from
  the existing `results_69_add3.json` (sha256 `b5d61094…`) and `results_67_add1.json`
  (sha256 `0a717520…`) only, **no value recomputed**; its SHA-256 is
  **`4f41ebd41b2bbe94b9aab12f2f0434e6d247ba294c52e6e149b1116f7707a04d`** (240,443 bytes).
  It contains all five levels `{none, weak, current, strong, disclosure}`, all three rules
  `{full, observable, fitted}`, all four groups `{all, single, opposing, null}`, exact
  rational `p/q` strings, all stored counts/masses/identities, overall ratios on `all` (with
  `"undefined"` for the zero denominator), and the 32 per-seed fitted values plus means and
  the stored uncertainty fields.
- **Observable rule exactly SPEC §3 (explicit check).** Code-path inspection of
  `design_69_add3.py` (`e60b7d46…`): `posterior_for_rho` forms `P_t(x)=dist_rho(t,rho)[xi]`,
  sums over all **37** worlds to get `post_t=P_t(x)/Z` (uniform `1/37` prior cancels), computes
  `ec = Σ_t post_t C_t = E[C_t | x]`, then `boundary_k(ec)` and `margin_summary` keep iff
  `m + ec > 0` strictly (discard on zero); no profile/group identifier enters the posterior or
  action (`tgroups` is used only afterwards for the group breakdown); disclosure gives the
  profile `t` to the observable rule per SPEC §3. This is exactly `E[q_t | x] > 0` over all 37
  worlds with cue likelihoods, no hidden `t`.
- **Missing SPEC fields stated, not computed.** The stored result files lack: tie
  counts/masses for levels other than `current` (current only in `results_67_add1.ties`);
  cancellation (`C_t=0`) rule/group breakdown for levels other than `current` (current only in
  `results_67_add1.loss_accounting`; the `-69` `groups.*.observable.cancellation_switch` is
  null); per-seed **grouped** fitted values (only overall per-seed vectors and 32-seed group
  averages exist; fitted group counts are fractional 32-seed averages); the exact
  15-significant-digit `t_{0.975,31}` quantile / 12-significant-digit interval (stored fields
  use multiplier 2.04 and floats); and per-level 128-fit-digest / 272,000-recommendation
  checks (stored only as current-law provenance in `results_67_add1`). Cells per level
  (`314500/1`), total mass (`1/1`), group masses (`1, 12/37, 24/37, 1/37`), identities
  `G=B−H`, `G_full−G=H+M` (residual `0/1`) and H3 toy (`7/60`, `0/1`) are mapped from the
  stored fields and listed in the JSON.

## 1. Digest verification details

Published report directories verified from `origin/coord/compute` tip
`4be2b285d8bdebba630ef3f05ad1eabc82ecb00a` (all bytes hashed; no scientific values read):

| Report package | Files | `SHA256SUMS` all match | `hashes_*.txt` all match | Report-text 64-hex digests confirmed |
|---|---:|---|---|---|
| `reports/20261219-69-addendum-3-signal-reliability-design/` | 7 | yes (6/6 listed files) | 12/13 match; **1 stale** (`add3_tables.md`, above) | all 9 file/source digests match; 1 prose erratum (`design_69_add3.py`) |
| `reports/20261219-67-addendum-1-science-revise/` | 6 | yes (5/5 listed files) | 4/4 match; `pins_hashes_add1.txt` 13/13 match | all 15 unique 64-hex tokens match report files or `origin/main` sources |

- **Source pins recomputed from `origin/main` `66f9a4c13ce53e0a57d1a4552a00bd1eab09eb91`**
  (all 13 files): `ORACLE.md 75438c8b…`, `PREDICTION.md 9a2441fe…`,
  `oracle_v3_manifest.json 763d70fb…`, `lock/fits.jsonl c126d6ee…`,
  `lock/lock.json 1536b030…`, `lock/predictions.jsonl 24b73344…`,
  `score/test.json 723a4730…`, `score/verdict.json dc886910…`,
  `cue_rule.py ab219669…`, `cue_summary.py 0a44d4d5…`, `cue_worlds.py 114160be…`,
  `oracle_exact.py 257844c0…`, `oracle_prices.py eab2dd6e…`.
- Truncated prefixes `66f9a4c13…` and `24b73344…` match the main commit and
  `predictions.jsonl` respectively. `lock.json` content matches `predictions.jsonl` sha256
  `24b73344…` and count 272,000 per the stored `results_67_add1` provenance.
- Evidence: `verify_digests.py` + `digest_verification.json` in the report directory (re-runnable
  with `python3 -B verify_digests.py`; reads only bytes/Git blobs).

## 2. Reference outputs: mapping and missing fields

- **Sources bound in the JSON:** `results_69_add3.json` (commit
  `4be2b285d8bdebba630ef3f05ad1eabc82ecb00a`, path
  `reports/20261219-69-addendum-3-signal-reliability-design/results_69_add3.json`, sha256
  `b5d610944c6022031bb0f8e49f4ce58ad0e50f38f437d0325567af3953367ac3`) and
  `results_67_add1.json` (commit `bcb77d28c9f309046dacc70a3740bd62bc26b464`, path
  `reports/20261219-67-addendum-1-science-revise/results_67_add1.json`, sha256
  `0a71752018c4ac5ea7cde153396aeafa5069835dfcdcea0931381b20496d8b85`). Both hashes are
  asserted by the builder script before reading fields.
- **Mapping** (also embedded as `field_mapping` in the JSON):
  - `rules[rule].groups[group].{G,B,H,M}` ← `levels[L].loss_<rule>.<group>.{G_gain,B_gain,H_gain,M_gain}`;
  - `counts.{B,H,M,neutral,other_agree,agree,switch,raw}` ← `loss.<group>.{B_count,H_count,missed_count,neutral_count,other_agree_count,agree_count,switch_count,raw_count}`;
  - `mass.{B,H,M,neutral,other_agree,agree,switch}` ← corresponding `*_mass` fields (`M` ← `missed_mass`);
  - `G_full`, `G_full_minus_G`, `H_plus_M` ← `G_full_gain`, `G_full_minus_G`, `H_plus_M`;
  - identities ← `identity_G_eq_B_minus_H`, `identity_Gfull_minus_G_eq_H_plus_M`, `mass_sum_check`;
  - ratios ← `levels[L].ratios.{G_obs_G_full,G_fit_G_full,G_fit_G_obs}` (JSON `null` → `"undefined"`);
  - fitted per seed ← `levels[L].learner_uncertainty.per_seed_{G_fit,B,H,M}`; means ←
    `learner_uncertainty.{G_fit,B,H,M}.mean`; stored uncertainty copied under
    `learner_uncertainty_as_stored`;
  - current-level cancellations ← `results_67_add1.loss_accounting.<rule>.<group>.cancellation`
    and `loss_accounting.cancellation_worlds`; current-level ties ← `results_67_add1.ties.<rule>.<group>`
    plus `loss_accounting` `immediate_tie_count`/`terminal_tie_count`;
  - checks ← `results_67_add1.provenance.{weighted_coverage,prediction_verification}` and
    `h3_detail`; per-level raw checks ← `results_69_add3.checks` and
    `loss_full.all.raw_count`.
- **Builder:** `make_reference_outputs.py` (sha256
  `a5b2977e900c241bd93411f70800c492764cd0f334d2bbdc406f9a68cae42d68`); it copies fields and
  adds the explicit `"undefined"` ratio string, with no arithmetic on scientific quantities.
  Output `reference_outputs.json` sha256
  **`4f41ebd41b2bbe94b9aab12f2f0434e6d247ba294c52e6e149b1116f7707a04d`**.
- **Missing SPEC fields are listed inside the JSON** (`missing_spec_fields` and per-level
  `missing_spec_fields`) and are not recomputed here; summary in the five-line result above.
  Current-level ties/cancellations are filled from `results_67_add1` and labelled as such;
  other levels are `null` with the missing field named. No M1 values, no new draws, no
  retraining, no canonical edit.

## 3. Observable rule check (explicit)

- `design_69_add3.py` lines 168–180 (`posterior_for_rho`) use `weights[ti][xi] =
  dist_rho(t_ti, rho)[xi] = P_t(x)` for all `ti in range(37)`; `Z = Σ_t P_t(x)`;
  `post_t = P_t(x)/Z`; `ec = Σ_{t=0}^{36} post_t * C[t][bi] = E[C_t | x]`.
- `boundary_k` (lines 35–41) counts margins `m` in ascending `MARGINS = tuple(F(j,192) for j
  in range(-8,9))` with **strict** `m + ec > 0`, and `margin_summary` keeps iff
  `m + threshold > 0` (discard on zero). Since `q_t = m + C_t`, this is `E[q_t | x] > 0`.
- No profile/group identifier enters the posterior or action; `tgroups` appears only in the
  post-action group accumulation. At disclosure, the observable rule is given profile `t`
  (`obs_stats = full_stats`), as SPEC §3 specifies. Verdict: **exactly SPEC §3**.
  Evidence `observable_rule_check.json` (sha256 `77e4beb3…`) records the checked code lines
  and `cue_worlds.py` hash `114160be…`.

## 4. Running `compute/20261218-63` preserved (P0, first)

- **No stop, no wake; do not start anything twice.** Live as of 2026-12-19T00:38Z:
  deepthought2 tmux `pbc-20261218-63c-continuation` (%2 PID 2646823),
  `pbc-20261218-63c-watch-2` (%4 PID 2664232), `pbc-a4c-anchor-2` (%0 PID 2633041); Mac
  `pbc-20261218-63c-relay` (%77 PID 77734); continuation rc file absent.
- Watcher `2026-12-19T00:35:55Z` iteration 49: `complete_attempts=142`, `attempt_dirs=143`,
  `pair_checks_pass=47`, `pair_checks_nonpass=0`, `retried_arms=0`, `stopped_terminals=0`,
  `last_verified_campaign=digits_mlp__s11100047`, `pair_hours_used=8.300986996822887` of
  `243.313125`, `return_code=null`, `services_alive=2`; relay `00:34:25Z SHARED_VERIFIED
  files=71 list_sha256=e26e1422…`. Handoff file `reports/20261218-63-a4-confirmation-handoff.md`
  remains the live record (no update due yet: <100 campaigns and <12 h since 00:29Z).
- `-63` locks, budget, blinding, analysis, resources, watch, pins, STOPs, attempts, limits and
  remote jobs untouched; no audit started; no file of the running confirmation read or
  written; no B GPU/host CPU used (this task was Mac CPU only).

## 5. Slots, branches and inherited temporary name

- **Report slot reused:** `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z`,
  clean detached at fetched `origin/coord/compute` tip
  `4be2b285d8bdebba630ef3f05ad1eabc82ecb00a`; `python3 -B
  /Users/wongdowling/Documents/agent_paper_B/tools/worktree_budget.py --check-reuse` passed
  immediately before reuse; report pushed from detached HEAD to
  `HEAD:refs/heads/coord/compute` without force.
- **Zero new worktrees, zero new local branches.** Shared counts unchanged: worktrees
  **321/32** (inherited excess; additions frozen; reserve from 24), local branches **24/20**
  (inherited over-limit; Compute created none). No prune/delete/detach of another worker.
- **Inherited temporary local name (not released):** worker home
  `/Users/wongdowling/Documents/agent_paper_B-workers/compute` remains on inherited local
  branch `compute-20261209-round155` at full SHA
  `b787b04b9bc52df53fcedafec55c928a1e639bcf`, with pre-existing staged/WIP changes preserved
  untouched. Remaining dependencies for Coordinator collection after acceptance: pre-existing
  worker-home staged/WIP state and live `-63`; no code branch delivered by this task.
- **Tier/review/tests.** Tier 1 (development reference mapping; Mac CPU only); no science
  review, technical acceptance or author signature requested. Verification scripts above
  passed (digest confirmation, builder hash assertions, JSON structural check: 5 levels × 3
  rules × 4 groups with rational strings, 32 per-seed values per level, ratios `"undefined"`
  only where stored `null`). No full suite (no repository code changed). `-63` remains first;
  next is `-68` addendum 4.
