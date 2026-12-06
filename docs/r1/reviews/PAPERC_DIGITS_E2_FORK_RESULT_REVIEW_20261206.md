# Independent tier-E review: Paper C digits E2 paired-fork result (attempt `20261205T0000Z-fork01`)

| Item | Value |
|---|---|
| Candidate | `compute-20261206-02-fork-result` @ `3b9f8f1b5d031fb7d050836fa07306e22e034482` |
| Contains | launch branch `compute-20261206-02-fork-launch` @ `39d42e5ef5cd8e654acc6868ac632a6993a0b84e` (ancestor), driver commit `c96e2a1a5966b786347825e7776684dfca052c46` |
| Base | published `main` `8bc3669aba31fb49133d0a1e05359238e3b014c2` (merge base); merges cleanly onto current `origin/main` `4921c787` (`git merge-tree`) |
| Scope of diff | 165 files, all under `docs/r1/reports/paperc_digits_e2_fork_20261206/`; nothing outside the report directory |
| Authority | PLAN §10 `R1-PAPERC-E2-FORK-LAUNCH`; signed note `docs/r1/authorizations/paperc_digits_e2_fork_20261205.md` |
| Reviewer | independent tier-E, fresh scratch clone; committed bytes only; no host access, no sealed payload beyond the committed copies, no credentials |

## Verdict summary

No BLOCKING and no MAJOR findings. The run matches the signed note. It launched after the launch
row was published, stayed inside every hard ceiling and the per-root envelope, and its selection
replays byte for byte from the committed eligibility record. Every committed copy matches the
final seal receipt, and every committed manifest verifies with full coverage. The record makes no
Q1 claim. Three MINOR gaps are about receipt completeness and evidence retention. None affects the
sealed numbers.

## 1. Binding to the signed note and launch timing

Recomputed SHA-256 (this clone):

| Object | SHA-256 | Matches |
|---|---|---|
| Signed note (tree and `git show 8bc3669:`) | `93142c61a98fe4e6d346e566a369e1eedec84fcdf125755ac46443d8ca8d86af` | note, PLAN row, `launch/captures/published_note.md`, sealed `authorization.json` |
| Spec (repo, `launch/fork_spec_ec2fb159.json`, `launch/attempt/spec.json`, sealed `spec.json`) | `ec2fb159a5ce877e6c3c83be0636d6d65520b3ecb6e88eb2b15177826fe95026` | note |
| Seed manifest (repo, `launch/attempt/`, sealed copy) | `055a64c8f5498fb1298d0ef11809aa9fc947cf3a876754a43648623b455e2d5d` | note |
| Binding review capture | `a8e9ba63fb64be04e6cb9c1349066dda0ab6f6eb49919927f472f9280c97ee64` | note |
| Preflight capture | `7eba35287bd5d2fc090364fff237e57c80a757e7970a69bff08491f27d6e4031` | note |
| `launch/captures/published_PLAN.md` | byte-equal to `git show 8bc3669:docs/r1/PLAN.md`; row `R1-PAPERC-E2-FORK-LAUNCH` at line 1889 | — |
| `run_fork_launch.sh` | `e8ba8359e1ecfbcedaa0d9885e99554be95b5c5e54730eeee8cb02d45ebe8523` | LAUNCH/RESULT |

- Executable `d5892031942b29b5b36e84011f6f3b2b29152466` is an ancestor of `8bc3669`. All 23 spec
  `pins` (including `e2_fork.py` `7e7df89a…` and `e2_fork_run.py` `d405e898…`) rehash equal at `d5892031`.
- Spec fields match the note: attempt `20261205T0000Z-fork01`, harness `a3fedbbd…`, `audit_k = 10`,
  `max_forks = 24`, repetitions `[120226, 120227]`, `continuation_keep_rule = default/v1`,
  `reference_keep_rule = bayes_threshold/v1`, `charged_retries = 0`, `transport_attempts = 1`,
  missing-pair and truncation-imbalance thresholds 0, limits 1,920/504 and 7,680/3,840, aggregate 9,600/4,344.
- Timing. The signature commit `1cd8d190` and merge `8bc3669` are at `09:04:40Z`/`09:04:42Z`. The driver
  starts at `09:17:55Z`, `AUTHORITY_OK published=8bc3669…` follows, then fresh ready admission
  (`admission_ready.json` `8bec401b…`, sealed `admission.json` `checked_utc 09:19:17Z`,
  `route_state ready`, `paper_b_clear true`), and inert `--preflight` rc 0 `dispatch:false` (stdout
  `a76ff273…`). The final authority recheck at `09:19:15Z` shows `published_main_at_execute.txt = 8bc3669…`,
  and the signed `--execute` runs at `09:19:18Z`. The launch followed publication.
- Seeds. References are 54072–54095. In all 96 branches, the replicate proposer cursors equal the manifest's
  `proposer_seeds_by_trial_and_revision` for trials `t+1…20`. Worker cursors use the replicate train
  seed (56000–56047, offset `2i+j`) and split seed = root. Every audit row's `audit_seeds` equals the
  replicate's 10 manifest joint seeds (block within 10560000–10560479).
- Selection rule. `e2_fork.selection` at `d5892031` uses `Fraction(size, M*m_i)` with `size = min(24, M)`, which is
  the published `min(24,M)/(M*m_i)`. With M = 24 and m_i = 20 every point logs `p_select = 1/20` and weight `20/1`.

## 2. Spend against hard ceilings

Recomputed from the committed sealed ledgers (`reference/charges.jsonl` `52f7b03f…`, byte-equal to
`sealed_reference/charges.jsonl`; `forks/charges.jsonl` `81734713…`). Each ledger line is a durable
reservation. The `charge` field is a phase-cumulative counter, contiguous from 1 with no gaps, for calls and
for CPU executions separately.

| Phase | Calls (reserved) | Ceiling | CPU executions | Ceiling |
|---|---:|---:|---:|---:|
| Reference (24 starts + 480 candidates) | 480 | 1,920 | 504 | 504 |
| Forks (908 candidates + 1,410 audits) | 908 | 7,680 | 2,318 | 3,840 |
| Aggregate | **1,388** | 9,600 | **2,822** | 4,344 |

- No overrun. The reference CPU phase ends exactly at its own 504 ceiling (24 × (1 start + 20 candidates)),
  as RESULT discloses. That is equality, not excess.
- Per root, the reference has 20 calls, 20 candidates and 1 start. Every fork branch reserved exactly `20 − t` calls
  and `20 − t` candidate runs (Σ = 4 × (480 − 253) = 908). Each branch's `prefix_budget` shows
  `t` used and `20 − t` remaining, so prefix + suffix is at most 80 calls and 20 candidate executions per root.
- Calls equal candidate runs in every branch and root, so no revision or parse-failure calls occurred.
  Uncertain calls would appear as reservations without a matching trial. None exist: reservation counts equal
  `suffix_trials`/`runs` everywhere. There are 1,410 audit reservations over 141 measured (root, rep, role)
  configs × 10 seeds. That equals the 141 non-reused rows in the 24 `audit_join.json` files (51 reused).
- Time and GPU. GPU card 0 was leased from server start `09:18:00Z` to cleanup `12:29:31Z`, about 3.19 L40S-hours.
  The driver elapsed time is 11,498 s. That is about 5.8 % of the note's ~55 h planning figure. The figure assumed the full
  ceilings at 7 s/call and 30 s/CPU. The run used 14.5 % of the call ceiling and 65.0 % of the CPU ceiling, and
  worker runs took about 1 s (e.g. `prefix_budget.worker_seconds` 14.48 s for 14 runs at s54089). RESULT does
  not make this comparison (MINOR-2).

## 3. Seal, selection, readout and dispositions

- Seal. The committed `SEAL_RECEIPT.json` (`f16b7f12b04336780dc695997f5af93217d7d8c47f299437e9f0c290d800d835`)
  has 7,320 entries, matching `verify.log` (`coverage_equal True`, `missing 0 extra 0`, `digest_mismatches 0`).
  All 109 committed sealed copies are keys in the receipt, and every digest matches (0 mismatches, 0 absent).
  The reference receipt `5d7f6fd849470fd58e7dee99628f2fa2405b99007a47e7a511da50d6bd464a0f` is itself sealed.
  It covers its `charges.jsonl` and `eligibility.json` with matching digests and equals `selection.reference_seal_sha256`.
  The receipt has no `STOP`/`FIDELITY_STOP`/`DEFER`/`YIELD` key. The other 7,211 sealed files are not in git. As required,
  their verification rests on Compute's `verify.log`.
- Selection replay. Re-running the exact algorithm (PCG64 key 60112, sampling without replacement and then one
  `choice` per root) on the committed `sealed_reference/eligibility.json` (`bcad9659…`; all 24 roots eligible
  at trials 1–20) reproduces `selection.json` byte for byte (`51edbda0…`). This holds under NumPy 2.4.4 (the bound
  version, isolated venv) and 2.4.6. Shortfall is 0.
- Readout recomputation (independent script over `audit_join.json`, `point.json`, `rep-*-pair.json`). All 48
  replicate `q`, `immediate` and `d` values are exactly equal to `paired_readout.json`. `variation` is exactly equal for all six
  numbers. Every `point.json` and pair file equals its `paired_readout` entry. The four-way join is complete
  (identity, snapshot, `p_select`, seeds, 10 finite scores). Each reused row has an earlier measured row with
  identical `config_sha256` in the same replicate and identical scores. No config was measured twice in a replicate.
- Dispositions. `stage_summary.status = COMPLETE` and `pooled_contrasts_suspended = false`. Missing pairs are 0 and
  truncation imbalance is 0. All 96 branches end at `candidate_run_cap`. `zero_suffix`, proposer-cursor
  divergence and worker-cursor divergence are each 0/48. Recomputed strata (`[keep-policy, remaining > 10]`) are
  `[F,F]` 28, `[F,T]` 18, `[T,F]` 2. `[T,T]` is unoccupied. These match `stratum_coverage`.
- Claims. RESULT calls the numbers descriptive development feasibility and says it is "not an effect estimate".
  It makes no Q1, RL go/no-go, gate, test or label claim. That complies with the note.

## 4. Manifests and ignored files

- `SHA256SUMS.result` (repo-root relative) verifies: `RESULT.md` `5e7e467f…`, `CAPTURES_SHA256SUMS` `569adf8e…`.
- `captures/CAPTURES_SHA256SUMS` lists 112 files, all `OK`. The listed set equals the set of files under `captures/`
  (exact coverage, nothing missing or unlisted).
- `launch/captures/admission_{preexisting,ready}.sha256` match their JSON files (`434418a1…`, `8bec401b…`).
- `git ls-files -ci --exclude-standard` reports 9 ignored-pattern files, and all are tracked (force-added). They are
  `verify.log`, the three `charges.jsonl`, `reference_charges_snapshot.jsonl`, `execute.out`, `preflight.out` and both
  `driver.log` snapshots. All 165 files on disk in the directory are tracked.

## 5. Paper B priority and foreign processes

`paper_b_procs_before.txt` is empty, and the admission reads `paper_b_clear true`. The driver kills only its own server,
watcher and runner PIDs. The foreign card-1 process `847292` (13,598 MiB) is present before the run, at ready, in
`verify.log` cleanup and in `post_run_state.txt`. The post-run state shows card 0 at 0 MiB, the port closed, the lease
unheld, no run processes and no tmux session. Published `main` during 09:17–12:29Z carries only T1 readings-amendment code and reviews, a manuscript pin, a test-portability fix and a
runbook-only queue edit, with no Paper B compute launch. No interference is evident.

## Findings

### BLOCKING
None.

### MAJOR
None.

### MINOR
1. **Behavior support and forced actions are not summarised.** The note says to report the logged behavior
   propensity separately from the forced interventions. The decision draft says to record forced actions
   separately from natural support counts. The data is in the captures (`reference_propensity` per point), but
   RESULT does not state it. Behavior chose `discard` at 23 of the 24 selected points and `keep` at one (s54090 trial 10, 2 pairs).
   The `[keep, budget > half]` stratum is empty. RESULT should state this, together with the fact that only the
   forced actions give two-action coverage. A related gap: in 10 of 48 replicates the terminal keep and discard
   configs audit to identical scores on all 10 seeds (`q ≡ 0`), though only 1 pair has identical config bytes.
   In 12 of 48 the candidate and incumbent audit identically, and in 15 of 24 points the reference candidate tied the
   incumbent exactly. These ties drive the small paired variance and belong in the precision receipt.
2. **No cost receipt against the projection.** The note binds a ~55 h L40S / 36.2 CPU-core-hour plan.
   RESULT gives elapsed time but does not reconcile it. The run took about 3.19 GPU-hours (≈ 5.8 % of plan) because spend was
   14.5 %/65.0 % of the ceilings and worker runs took about 1 s, not 30 s. Later design uses this cost, so it should be explicit.
3. **Final host logs not committed.** `captures/final/driver_exit.txt` is a grep excerpt (line numbers 9914–10416) of the
   final driver log. That log is not in git, and neither are the final `execute.out`/`.err` envelope or the watcher log. As a
   result, RESULT's phase times (reference seal `11:10Z`, final seal `12:27Z`) and route continuity throughout the run
   (ready, generation 0, no Paper B demand) cannot be checked from committed bytes. No manifest lists them, so
   nothing manifest-listed is missing. Force-add the final `driver.log`, `watcher.log` and runner `.out`/`.err` (metadata only),
   or a hashed excerpt of the phase markers.

### NIT
1. RESULT §3's "repeated-bad proposal rate … mean 0.908 (… denominator 908 suffix trials)" is the unweighted mean
   of 96 per-branch rates (0.9079). The pooled rate over the 908 suffix trials is 816/908 = 0.899. The matching digits are a
   coincidence and the wording invites a misreading.
2. `LAUNCH.md` still reads "production launch (RUNNING)". RESULT supersedes it, but a one-line pointer would help.
3. Per-branch and per-node diagnostics (the note's "per branch and node") are only in the captures. RESULT gives
   aggregates. That is acceptable, but RESULT could say where the per-branch values are.
4. `paper_b_clear: true` in `identity.json` is an operator assertion written by the driver, backed by an
   empty `pgrep` capture. It is the same pattern the preflight review accepted, so this is not a new issue.

## Receipt numbers (verified)

- 24/24 references; M = 24 eligible roots × 20 eligible trials; 24 selected points, shortfall 0, `p_select = 1/20`,
  weight 20.
- 48/48 pairs (2 replicates × 24), 96 branches, all `candidate_run_cap`; 908 suffix trials; 0 zero-suffix, 0 missing,
  0 truncation imbalance, 0 cursor divergence; strata `[F,F]` 28, `[F,T]` 18, `[T,F]` 2, `[T,T]` 0.
- Variation (val_score), between-root variance of replicate means vs mean within-fork variance:
  `q` 5.330e-06 / 1.014e-05; `immediate` 7.242e-05 / 1.534e-06; `d` 5.572e-05 / 1.117e-05.
- Equal-weight (= inverse-weighted, since weights are uniform) means: `q` 0.001114, `immediate` 0.000168, `d` 0.000946.
  Per-point mean `q` ranges from −0.00223 to +0.00738 (16 positive, 5 negative, 3 zero).
- Spend 1,388 calls / 2,822 CPU (reference 480/504, forks 908/2,318) of 9,600/4,344. Audits: 1,410 measured,
  51 reused. Elapsed 11,498 s (about 3.19 L40S-hours).
- Seal 7,320/7,320; receipt `f16b7f12…`; reference receipt `5d7f6fd8…`; `stage_summary` `b6963c12…`;
  `paired_readout` `c73dc4c7…`.

FINAL VERDICT: ACCEPTED WITH MINORS @ 3b9f8f1b5d031fb7d050836fa07306e22e034482
