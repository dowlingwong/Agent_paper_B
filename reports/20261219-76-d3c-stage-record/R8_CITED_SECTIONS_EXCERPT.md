# Cleared D.3c R8 record · exact cited passages with line numbers

Source: `docs/r1/authorizations/D3C_PREDECLARATION_DRAFT_20261215_R8.md` at commit
`aec206c3a1dc42f8d15e98a2d4ad2f1ff9e1e808` (branch `writer-20261215-01-r8-production`); file sha256
`ab8aa74498b1fb30817dfb0ec776c037ef1d1f9a36cdc3c34b8b8ba8ec97225b`. Line numbers are from that file.

## R8 lines 1–32

```text
   1  # D.3c production pre-declaration · R8 · 15 December 2026
   2  
   3  **Unsigned Tier E draft for review.** This document grants no access, launch,
   4  retry or analysis. The coordinator signs only after independent acceptance.
   5  A separate reviewed production launch note is required. **Not ready for
   6  signature.** The author settled the four design questions in
   7  [PLAN §10, 15 Dec (d), R1-D3C-PRODUCTION-AUTHOR-RULINGS](https://github.com/dowlingwong/Agent_paper_B/blob/25c9355c9397dbaee27ee41f5073632fd9524faf/docs/r1/PLAN.md#L2306-L2310).
   8  The [joint Tier E review](https://github.com/dowlingwong/Agent_paper_B/blob/a83dece8e6433fe5871ba71c4c55f318dfb704d2/reports/20261215-d3c-production-r3-review.md#L631-L661)
   9  accepted the R7 code with changes. R8 binds Local’s revised driver.
  10  The Linux comparison remains open. Obtain joint
  11  acceptance of the declaration and code before signature. The live
  12  two-host rehearsal follows signature under separate engineering authority (§9).
  13  
  14  **For the author before signature.** We project **111.54 GPU-hours**
  15  for 144 campaigns including terminal audits with both GPUs reserved.
  16  Report usage at **150 GPU-hours** and continue unless a separate STOP
  17  applies. The stress case reaches 167.60 GPU-hours (§8.1).
  18  
  19  **Question.** On three code-editing tasks, how much does the final program
  20  improve over the starting program under each of four fixed policies? Each
  21  policy can use up to 20 worker runs and 80 proposer calls at each start.
  22  Ten fresh paired audits measure the improvement after search. The comparisons
  23  describe the complete policies on these tasks. They cannot isolate the value
  24  of reading an edit. Terminal gain remains unmeasured.
  25  
  26  **Engineering evidence.** The two Fashion-MNIST smoke starts completed all
  27  eight campaigns and 160 worker runs in 263 calls. None of the 47 A5 forecasts
  28  fell back or overlapped training. This supports running the sidecar beside
  29  the worker, subject to the live memory checks in §8. The smoke had no terminal
  30  audits and contributes zero starts to the comparison. The §4.5 desk assessment
  31  in the engineering summary recommends retaining the four arms. A fifth margin
  32  arm would require a separate proposal and author decision.
```

## R8 lines 167–181

```text
 167  ## 1. Scope fixed by R1-D3C-SCOPE-Q1-Q8
 168  
 169  | Item | Fixed value | Implementation consequence |
 170  |---|---|---|
 171  | Q1 | (a) engine-file hook | Harness integration `51c4a169` descends from `0af0a49c` and G5-7 `cbf7a003`; `diff_support.py`, `runner.py` and `noise_floor`'s import closure stay unchanged. |
 172  | Q2 | (b) A0 executes applicable duplicates | `execute_duplicates=True` is the A0 no-controller path. Inert/no-op diffs remain unexecuted; controlled arms keep the rule layer. |
 173  | Q3 | 12 instances per node | 3 nodes × 12 instances × 4 arms = 144 campaigns. |
 174  | Q4 | (a) W = 20 worker runs plus 80 proposer calls | `counted_in_w`: the baseline is one of the 20 worker runs; proposal, retry and verify charges remain inside W. |
 175  | Q5 | (a) `history` memory | Disclosed as different from T0's memory mode; the C4 prompt/features use the same 80-call horizon online and offline. |
 176  | Q6 | (a) beside the TASL-2 worker | Load the sidecar only for A5. Keep it idle throughout training. Verify fit at admission. No automatic move to another card. |
 177  | Q7 | (a) R1-D3-OUTCOMES2 (b) and (d) only | Compute/accounting and mechanism counts; no Y(w) curve. |
 178  | Q8 | 150 GPU-h reporting threshold | Use max(150, reviewed central projection including audits). See §8.1 for the audit allowance. Report before signature and notify the author immediately on reaching the line. Continue under R1-NO-TIMEOUT (3). |
 179  
 180  The stage uses validation-only search metrics. It produces no training data,
 181  selects or tunes no arm, and reads no test label or evaluation value.
```

## R8 lines 188–211

```text
 188  ### 2.1 Baseline policy
 189  
 190  `baseline_policy: counted_in_w`
 191  
 192  The accepted C2 engine executes and charges one baseline inside each campaign's
 193  W = 20. C5 and C7 support this policy directly. The unused
 194  `separate_shared_setup` alternative remains refused by C5 and would require a
 195  separate reviewed adaptation; it is not part of this stage.
 196  
 197  ### 2.2 Verify-seed policy
 198  
 199  `verify_seed_policy: per_call`
 200  
 201  A0 is verify-less. A2, A3 and A5 use a fresh pair at each verify action's
 202  proposer-call index `j`:
 203  `[verify_seed(instance, j, 0), verify_seed(instance, j, 1)]` from §5. The harness
 204  provider and C5 wiring are bound in §3 and §7. The accepted verify-block schema
 205  is unchanged; the enclosing ledger step records the proposer-call index and the
 206  block records the pair. No prior call's seed is reused.
 207  
 208  `fixed_verify_call_index: null`
 209  
 210  The `fixed_pair` alternative remains implemented for compatibility but is not
 211  selected and has no fixed call index in this stage.
```

## R8 lines 409–412

```text
 409  `0.0040357128669948296`, and `mlgym_breakout_minatar` =
 410  `7.7516153743556515`. A2 constants and A3/A5 entries are exactly those in the
 411  immutable arms-frozen record; D.3c performs no refit, selection or calibration.
 412  
```

## R8 lines 502–512

```text
 502  For roster index `i = 0..35`, instance seed `s`, audit index `k = 0..9`,
 503  proposer-call index `j = 1..80`, and pair index `p = 0..1`:
 504  
 505  ```text
 506  audit_seed(s, k)     = 72001 + 10*i + k
 507  verify_seed(s, j, p) = 73001 + 160*i + 2*(j-1) + p
 508  ```
 509  
 510  The initial training and split seeds are the instance seed. All four arms of a
 511  node/instance use the same initial code, dataset fingerprint, proposer and seed
 512  stream. Audit seeds are shared across the four arms.
```

## R8 lines 559–583

```text
 559  Run one fresh repetition for each node/instance/arm. A0 executes applicable
 560  duplicates, skips inert/no-op diffs, uses the default strict-improvement keep
 561  rule and never verifies. A2 uses the rule layer, table prior, screen, verify and
 562  keep logic. A3 and A5 use the same A2 control with the frozen T1 forecasters.
 563  
 564  Each campaign starts with 80 proposer calls and 20 worker runs. A skip
 565  costs one call and no worker run. Charge the baseline once inside the
 566  20 runs. Keep every C5 charge for proposals, retries and verification.
 567  A two-pair verification runs candidate and incumbent on each seed and
 568  costs up to four charges.
 569  
 570  After a confirmed infrastructure loss, repeat the interrupted campaign
 571  from its original start, including its C6 audits (§8.4). Apply the same
 572  caps from that start. Only the single verified completion supplies the
 573  scientific ledger. Count each logical call once under R1-NO-TIMEOUT (1).
 574  Never combine credits, calls or results across attempts. Keep a separate
 575  physical record of every attempt, including all worker charges, calls,
 576  tokens, audits and costs incurred before a loss.
 577  
 578  C4 builds `trackp_prompt_t1/1`, the bounded diff excerpt, feature row, exact
 579  request bytes and cache key from the live ledger prefix. The D.3c horizon is 80
 580  calls: `budget_frac_left = 1 - prior_calls/80` and `budget_index` is the charged
 581  call index. Calls 21–80 extrapolate beyond G.5's 20-call training horizon; this
 582  is a disclosed transfer condition. Offline and live paths must be byte-identical
 583  at calls 20, 21, 79 and 80.
```

## R8 lines 596–646

```text
 596  ### 6.1 A5 sidecar failure, fallback and card-ownership contract
 597  
 598  The A5 sidecar uses `d3_sidecar_failures/v2`. Preserve the fixed A1 table
 599  prior from the §4 constants. The [D.3 adapter](../../../r1/c3/d3/adapter.py#L388)
 600  (`ca3988810dc6a0b3e07cf78d13d1d4917c18563ca7a18595a452d7dde8a62c76`)
 601  uses `build_prior("A1", node, constants)`. For Fashion-MNIST this selects
 602  `nodes.mlgym_fmnist.A1`, the entry named in R2 and exercised in the smoke.
 603  Before signature, verify the same lookup against `nodes.mlab_cifar10.A1`
 604  and `nodes.mlgym_breakout_minatar.A1` in the production fixtures. Refer
 605  any departure from the frozen rule to the author.
 606  
 607  A malformed or error reply logs `prior_unavailable` and uses that fallback. Strictly
 608  more than 1% fallback among fresh A5 forecasts on admitted attempts is a STOP;
 609  E1 and fresh E2 forecasts count, while E2 reuse does not. A deployment-digest
 610  mismatch is a protocol STOP. Seal a confirmed lost connection as an infrastructure loss under §8.4.
 611  Count the cost outside admitted campaigns. The production driver must
 612  remove inference read deadlines as specified in §8.5.
 613  
 614  For R1-NO-TIMEOUT (2) and R1-CARD-SHARE, "a card to itself" means no **foreign**
 615  compute process under C8. The campaign worker and its own idle A5 sidecar are own
 616  PIDs. A budget hit or worker OOM on a proposal with only owned processes
 617  and an idle sidecar counts as a proposal failure if the campaign has had
 618  no foreign process. Preserve baseline, audit and service STOP rules.
 619  If the sidecar exceeds its reserve or overlaps training, stop on the
 620  placement violation. Apply §8.2 to any shared campaign.
 621  
 622  **Placement differs from the smoke.** The [smoke driver](../../../r1/c3/d3c_smoke.py#L2281)
 623  kept the service loaded across all four arms. Under PD-6, load it only
 624  for A5. Verify it is absent for A0, A2 and A3. Record service residence,
 625  peak memory, available memory and owned and foreign process counts by arm.
 626  With the §8.1 idle load and reserve, A5 has about 14,802 MiB left for
 627  the worker and other overheads. The other arms have about 24,162 MiB.
 628  An edit that fits in memory under the other arms could fail under A5.
 629  Report charged proposal failures by arm alongside the gains. Keep
 630  infrastructure losses separate under §8.4. The comparison cannot separate this memory effect
 631  from differences in the edits the policy chooses.
 632  
 633  **Controller inputs.** As in the [smoke driver](../../../r1/c3/d3c_smoke.py#L1717),
 634  set `sigma_local = sigma_structural = sigma_node` and `delta_n = 0.0`
 635  for each task. Use its frozen controller scale in C4 and the controlled
 636  arms. C7 alone divides the audited gain by the §4 `sigma_joint`.
 637  Test both scales separately on each node. Fit neither from the smoke.
 638  
 639  | Task | Controller `sigma_node` | Outcome `sigma_joint` |
 640  |---|---:|---:|
 641  | CIFAR-10 | 0.02126268458898224 | 0.018578266872881336 |
 642  | Fashion-MNIST | 0.004375999475774913 | 0.0040357128669948296 |
 643  | Breakout | 8.438601792785187 | 7.7516153743556515 |
 644  
 645  Any difference from the signed D.3b fallback or card-ownership treatment
 646  returns to the author.
```

## R8 lines 648–717

```text
 648  ### 6.2 Paired terminal gain
 649  
 650  For each campaign, average the oriented final-minus-start validation metric
 651  over its ten matched audit seeds, then divide by that task's `sigma_joint` from §4.
 652  When start equals final, C6 runs the ten start-tree audits once and reuses them
 653  as the final audits: **10 runs, not 20; D.3 runs none**. `Y = 0` remains enforced;
 654  the audit is not shortcut. Report per node:
 655  
 656  - arm means for A0, A2, A3 and A5;
 657  - paired A2−A0, A3−A2 and A5−A2 with 95% intervals;
 658  - A3−A0 and A5−A0 as descriptive context;
 659  - complete-pair and campaign coverage, failures and `ended_on` counts;
 660  - R1-D3-OUTCOMES2 (b) compute/accounting and (d) mechanism counts only.
 661  
 662  The analysis is C7 `analyse` at `r1/c3/d3c_outcome.py` SHA-256
 663  `da298be13b8a38a8339dfa1c3de67484da7a4031cd2d58cc36e65faa717466ca`:
 664  10,000 paired whole-instance bootstrap draws within node, NumPy
 665  `Generator(PCG64)`, bootstrap seed `20261211`, linear 95% percentile intervals.
 666  No Holm adjustment, p-value, confirmatory verdict or D.3a/b family inference is
 667  assigned. A stage STOP leaves coverage and resource accounting only.
 668  
 669  **GPU sharing.** Under R1-D3C-PRODUCTION-AUTHOR-RULINGS, include
 670  campaigns marked `card_to_itself = false` in the full analysis above.
 671  Report the shared count by task and arm. Carry the §8.2 flag with each
 672  task, start and arm. Check it against the sealed run and admission
 673  records. Resolve any missing or conflicting flag before analysis.
 674  Never infer exclusive use from a missing flag.
 675  
 676  **Sensitivity to sharing.** Once C7 validates the full table, report all
 677  five contrasts above separately for each task. Join the verified flags
 678  to the full table by task, instance seed and arm. For a contrast A−B,
 679  keep a start exactly when both A and B have `card_to_itself = true`
 680  through their audits. Sharing by a third arm does not remove that pair.
 681  Sort by increasing instance seed. For each retained start compute
 682  `d = Y_A − Y_B` using the same normalized gains as above. Give each
 683  start equal weight. Never replace, impute or pair across starts.
 684  
 685  | Retained pairs n out of 12 | Estimate | 95% interval | Status |
 686  |---|---|---|---|
 687  | 0 | null | null | `no_pairs` |
 688  | 1–5 | Mean of the n differences | null | `too_few_pairs` |
 689  | 6–11 | Mean of the n differences | Paired bootstrap below | `reduced` |
 690  | 12 | Copy the full C7 estimate | Copy the full C7 interval | `full` |
 691  
 692  For each row with 6–11 pairs, initialize a new NumPy generator
 693  `rng = Generator(PCG64(20261211))`. Draw `rng.integers(0, n, size=(10000, n))`
 694  once. Each index selects a whole paired start with replacement. Average
 695  the n differences in each draw, counting repeated indices each time.
 696  Use the 0.025 and 0.975 quantiles of the 10,000 means with linear
 697  interpolation. Never resample audit seeds or arms independently.
 698  The six-pair reporting floor requires at least half the assigned starts.
 699  It gives no assurance of precision. Sharing may depend on duration, so
 700  these descriptive rows cannot establish what would have happened if
 701  every campaign had run alone.
 702  
 703  Emit 15 rows in §5 task order and the contrast order above. Each row
 704  contains `node`, `contrast` (e.g. `A2-A0`), `n_total` (12), `n`,
 705  `n_excluded` (12 minus n), `estimate`, `ci95_bootstrap` (lower and upper
 706  bounds or null) and `status`. Retain the paired seed lists and reasons
 707  for exclusion in the verification record. Show the counts and status
 708  even when the gain or interval is unavailable. A missing campaign or
 709  unresolved flag blocks analysis and cannot reduce n.
 710  
 711  The [frozen C7 calculation](https://github.com/dowlingwong/Agent_paper_B/blob/ee61745c33d7785e67b15570b914d3e4f40a3746/r1/c3/d3c_outcome.py#L833-L861)
 712  requires twelve pairs per task and contrast. Leave its inputs and output
 713  schema intact. Before any analysis, independently review and bind the
 714  separate sensitivity code by commit and SHA-256. Test n = 0, 1, 5, 6,
 715  11 and 12, asymmetric sharing across arms, repeated draws, identical
 716  differences, and invalid or duplicate keys. Require exact agreement
 717  with C7 at full support. The stage STOP rule applies to both analyses.
```

## R8 lines 757–823

```text
 757  ### 8.1 Worker environment, placement and cost
 758  
 759  Use `/home/dowling/r1_tracks/t1_tasl/envs/torch312/bin/python` for the two image tasks
 760  and `/home/dowling/r1_tracks/t1_tasl/envs/jax312/bin/python` for Breakout.
 761  The preflights used Python 3.12.16 and NumPy 2.5.4 with torch 2.6.0+cu124
 762  or JAX 0.4.35. Re-stage each node from the pinned harness and verify the
 763  runtime, manifest list and data hashes before admission. Record the exact
 764  environment in the launch binding.
 765  
 766  | Node | Environment | Observed peak (MiB) | Manifest-list SHA-256 | Data-manifest SHA-256 |
 767  |---|---|---:|---|---|
 768  | `mlab_cifar10` | `torch312` | 1,110 | `1693274e5c77288a4c62c0a3d1338ca2bf3db32a50aba8ab2aaae81d01754e46` | `43fdf860d14167926815428e09cb507f491cc7504fec8fd228bc2d8974f408a3` |
 769  | `mlgym_fmnist` | `torch312` | 990 | `a53c0d8e4a1ec4e814a0b3d71dccc5d04ebcfab32262887d2de1718cd72a02bd` | `24cb34483c5a23b4e7a198ac2840044171f2668d4f8cb3fe8b5e53ac69cadc32` |
 770  | `mlgym_breakout_minatar` | `jax312` | 952 | `36cd924f98e66b3c82664ee1b540551d766fea36044b184fce122102d667094e` | None (gymnax simulator) |
 771  
 772  CIFAR-10 passed three seeds after an import-order failure on the first
 773  attempt. Preserve both records. Breakout passed three seeds. Fashion-MNIST
 774  has the eight-campaign smoke and the separate worker peak measurement.
 775  These checks establish feasibility only.
 776  
 777  Reserve **at least 1,110 MiB** for the worker on every task and keep
 778  2,048 MiB of headroom. The smoke worker reserve fell 86 MiB short on
 779  CIFAR-10. A5 also needs a 9,360 MiB sidecar reserve. The measured
 780  increment was 9,346 MiB (9,748 total less 402 idle), only 14 MiB below
 781  that reserve. Apply these minimum free-memory checks before placement.
 782  
 783  | Arm | Worker + headroom + resident service (MiB) | Minimum free (MiB) |
 784  |---|---:|---:|
 785  | A0, A2, A3 | 1,110 + 2,048 + 0 | 3,158 |
 786  | A5 | 1,110 + 2,048 + 9,360 | 12,518 |
 787  
 788  Raise the required total by any increase in the worker reserve. Recheck
 789  actual memory after loading A5, verify the reserve and remaining worker
 790  capacity, and enforce zero forecast/training overlap. Require §8.2 for
 791  every arm. These thresholds do not guarantee that each edit will fit.
 792  
 793  **Cost including terminal audits.** The published 77.68 GPU-h central
 794  estimate covers search and its staging allowance. It omits C6. At 48
 795  campaigns per task, C6 adds 1,440 runs if all final programs equal their
 796  starts and 2,880 if all differ. No campaign borrows another’s audit.
 797  Using the §4.1 `projection.json` full-run estimates in seconds, the larger
 798  case adds `48 × 20 × (6.9155 + 13.2841 + 43.2958) / 3600 = 16.9321`
 799  worker GPU-h. The smaller case adds half. Neither is an audit measurement.
 800  
 801  Compute’s `audit_inclusive_projection.json` gives the following totals.
 802  Each range runs from all finals unchanged to all finals distinct from
 803  their starts. The task mix for audits stays fixed in every row.
 804  
 805  | Search scenario (GPU-h) | Before audits | Worker only during audits | Both leases during audits |
 806  |---|---:|---:|---:|
 807  | Lower, one staging period | 61.89 | 70.36–78.82 | 78.82–95.75 |
 808  | Central | 77.68 | 86.15–94.61 | 94.61–111.54 |
 809  | Full calls at Breakout speed | 133.74 | 142.21–150.67 | **150.67–167.60** |
 810  
 811  Plan for **111.54 GPU-h** in the central case until a reviewed schedule
 812  shows the idle proposer can be released during serial audits. The stress
 813  case crosses 150 GPU-h with both leases even if every final equals its
 814  start. With only the worker held, the all-distinct case also crosses.
 815  These estimates omit extra losses, restarts and queue waits. Before
 816  signature, review the projection and lease schedule and report
 817  `max(150, reviewed central projection)` to the author. The current line
 818  is **150 GPU-h**. At the first crossing, notify the author immediately
 819  and continue unless a separate STOP applies.
 820  Count each physical card’s held time once, including staging, idle periods,
 821  failed attempts and retries. Separate deployment, verification, sidecar
 822  and audit costs. The smoke used 13.56 GPU-h across all attempts including
 823  staging. Keep those engineering charges separate from production.
```

## R8 lines 825–866

```text
 825  ### 8.2 Card sharing and monitor failures
 826  
 827  Apply R1-D3C-FOREIGN-SHARE. Require zero foreign processes at admission
 828  and each campaign end. Wait for a busy card before admission. An end
 829  check that fails cannot admit the campaign. Monitor every worker run
 830  and every physical C6 audit run, including the ten start audits when
 831  the final tree is unchanged. Record start, intermediate and end samples
 832  with index, time, count and memory in `co_tenancy`. Omit foreign PIDs.
 833  
 834  A mid-run sighting alone allows work to continue. Mark that run and its
 835  campaign `card_to_itself = false`. Carry the flag through the last audit,
 836  even after the other process leaves. Reset it only at a new campaign
 837  attempt. A sighting confined to an audit still excludes the campaign
 838  from the paired sensitivity rows that use it. It stays in the full
 839  analysis if it completes.
 840  
 841  Before classifying a resource failure or reporting exclusive use, match
 842  the monitor IDs and counts to the worker intervals and charged ledger
 843  (baseline, proposals, retries and verification). Reconcile audits
 844  separately against the C6 execution record, counting reused results
 845  only once. Recompute foreign presence from raw samples and check the
 846  run and cumulative flags. On missing or contradictory records, withhold
 847  classification and stop for reconciliation. Never default to exclusive.
 848  
 849  A proposal or audit that times out or runs out of memory (OOM) on a shared
 850  card counts as an infrastructure loss under §8.4. This holds even
 851  if the foreign process left after an earlier sighting in the campaign.
 852  For an audit, record the loss before applying §9.4 and recover the
 853  campaign with all its audits. Exclude the lost attempt
 854  from the results. Only an exclusive campaign can incur a proposal
 855  failure from the G.1b time budget. Preserve baseline and exclusive audit
 856  STOP rules. A kill, reset or lost connection also follows §8.4 when
 857  confirmed as infrastructure loss.
 858  
 859  R1-D3C-MONITOR-RETRY still bounds sampling. On an OS error, nonzero exit,
 860  signal, five-second probe timeout or unparsable result, retry the failed
 861  sample at most three times with 0.5, 1 and 2 seconds of backoff. Log every
 862  error and retry with foreign PIDs removed. The initial probe and three
 863  retries bound the nominal gap at about 23.5 seconds. Three failed retries
 864  STOP. A successful sample follows the sharing rule above, which supersedes
 865  the earlier immediate STOP on any sighting. This retry applies only to
 866  monitoring and never repeats a scientific observation.
```

## R8 lines 980–1037

```text
 980  **Release timing.** The threaded service uses a five-second handler
 981  timeout. The nominal release budget after the last heartbeat is
 982  20 s silence + 0.25 s polling + 15 s graceful shutdown + 5 s forced
 983  shutdown + 10 s lease wait = 50.25 s before recording. An in-flight
 984  heartbeat can add time. Measure loss to recorded release in Gate A.
 985  Never reuse the smoke watchdog, runtime, attestation or lease.
 986  
 987  1. On TASL-7 start with `9>&-` and close inherited descriptors above
 988     stderr. Bind the watchdog only to the Tailscale interface. Keep the
 989     token private (mode `0600`). Verify staged health with `released=false`
 990     and `armed=false`. At driver start require a successful authenticated
 991     `POST /heartbeat` and verify `armed=true` before dispatch.
 992  2. Review the proposed argument vectors below. Angle brackets identify values that
 993     Compute must resolve and bind in the reviewed launch materials.
 994     Supply the script interpreter and paths by absolute path. Match the
 995     wrapper’s interpreter for the sender. Bind the token file path only.
 996     Record the two PIDs and their process identities at creation and
 997     check both identities on every beat. A surviving sender must cease
 998     when either process dies. A stalled request must never delay expiry
 999     past the end-to-end release bound.
1000  
1001     ```text
1002     <python> <wrapper> --driver-python <driver-python> --driver-script <driver>
1003       --watchdog-url <url> --token-file <path> --heartbeat-sender <sender>
1004       --token-env D3C_WATCHDOG_TOKEN --heartbeat-interval 5.0 --heartbeat-timeout 5.0
1005       --max-failures 3 --freeze-grace-s 5.0 --
1006       --note <note> --note-sha256 <digest> --binding <binding> --binding-sha256 <digest>
1007       --launch <spec> --runtime <runtime> --out-root <fresh-root>
1008  
1009     <python> <sender> --url <url> --token-file <path>
1010       --wrapper-pid <wrapper-pid> --driver-pid <driver-pid>
1011       --wrapper-identity <wrapper-identity> --driver-identity <driver-identity>
1012       --interval 5.0 --timeout 5.0 --max-failures 3
1013  
1014     <watchdog-python> <watchdog> --proposer-dir <proposer-dir> --lease <lease>
1015       --bind <interface-address> --port <port> --token-file <watchdog-token-path>
1016       --adapter-marker d3c_health_adapter.py --server-marker llama-server
1017       --heartbeat-timeout-s 20
1018     ```
1019  
1020     Each paragraph is one argument vector with visual line breaks.
1021     Verify the driver can import the bound checkout in script mode.
1022     The runtime checks agreement between declared argument lists.
1023     They cannot by themselves establish which processes actually ran.
1024  3. Preserve the driver exit code. On exit or catchable termination
1025     (`EXIT`, `INT`, `TERM`, `HUP`) request authenticated `POST /release`.
1026     Follow the heartbeat rule above. If the watchdog dies,
1027     freeze dispatch, log and alert. Check ownership via G8-2 and use
1028     the owned manual release path if needed. A network partition can trigger release during a live run.
1029     Reconcile the job and lease before classifying a confirmed lost
1030     connection under §8.4. Uncertain ownership is a STOP.
1031  4. Gate A must send SIGKILL to the test wrapper alone and
1032     observe `trigger = "heartbeat_timeout"`. Also test driver loss, a
1033     stalled client and failed release. Require release within **60 s**
1034     of loss, including detection, shutdown, lease check and recording.
1035     Verify the successful release record, absence of the owned processes
1036     and free lock independently even on exit zero. A missing or FAILED
1037     record blocks dispatch and requires escalation.
```

## R8 lines 1043–1137

```text
1043  ### 8.4 Attempt integrity and retries
1044  
1045  **One unit is one campaign and its C6 audits.** R1-D3C-PRODUCTION-AUTHOR-RULINGS,
1046  R1-CARD-SHARE (3) and R1-NO-TIMEOUT (1) govern recovery. Schedule all
1047  four arms and their audits together for each task and start. Identify
1048  each campaign by stage digest, task, instance seed and arm. A campaign
1049  is complete only when its required audits and checks have passed and
1050  its completion is sealed. A loss during an audit interrupts that unit
1051  even when search has finished.
1052  
1053  - Pause dispatch. Seal the incomplete attempt, including the point of
1054    interruption, logs, receipts, sample counts, memory and costs. Preserve
1055    it for reconciliation only. Verify an allowlisted infrastructure cause,
1056    terminal job state, unique ownership, charges, reservations, leases,
1057    unchanged inputs and a fresh path under the signed conditions. Hold
1058    any ambiguity for review. Never choose by performance.
1059  - Verify each prior completion and its audits against their sealed hashes
1060    and the manifest. Import them as immutable inputs with their original
1061    flags and charges. Never reopen them, even under another ID spelling.
1062    Stop on a tampered record, duplicate key or unexplained gap.
1063  - Under the reviewed operator procedure, rerun only the interrupted unit
1064    from its initial state in a new attempt directory. Keep the same command,
1065    assignment, seeds, pins, hardware class and caps (§6). Run its audits
1066    afresh. Never resume a partial ledger, repeat just one operation or
1067    reuse a partial audit. Continue with untouched units in roster order.
1068    Reconcile charges across attempts once per physical execution. Require
1069    exactly one verified completion for each of the 144 campaign keys
1070    before sealing the analysis input.
1071  - A valid scientific failure, invalid proposal, failed or nonfinite
1072    audit under §9.4 or signed STOP is ineligible. Classify a shared-card
1073    audit timeout or OOM under §8.2 before applying that audit rule.
1074  - Separate operator recovery from automatic batch retries. R1-CARD-SHARE
1075    places no numerical limit on confirmed infrastructure losses. They
1076    produce no scientific outcome. Automatic retry is disabled for this
1077    stage. Any future authorization enabling automation must retain
1078    BATCH_EXECUTION §4, including
1079    the one-retry ceiling and the stop before retrying the second consecutive
1080    distinct failed root in manifest order across batches. A second loss
1081    on the same unit stops automation. Escalate for reconciliation before
1082    any further action. Neither the batch guard nor a failed monitor sample
1083    grants a new scientific attempt.
1084  - A refusal, operator error, unknown job state, conflicting receipt or
1085    unreconciled cost blocks recovery. Preserve all prior STOP records and
1086    commits in a hash-linked history. Never resume into an old directory.
1087    Before signature, reconcile the manifest and reviewed driver on
1088    the recovery unit and the W ledger.
1089  
1090  **Which losses can qualify?** The [driver allowlist](https://github.com/dowlingwong/Agent_paper_B/blob/a9d93b127f4b3844de34dd7d3290cf9572e5abc8/r1/c3/d3c_production.py#L208-L239)
1091  limits the causes an operator may consider. A recorded type still
1092  requires independent confirmation and all the checks above.
1093  For watchdog or monitor losses, retain `loss_source=structured`,
1094  `loss_type` and `structured_loss_evidence` from the sealed STOP,
1095  including when a runner wraps the original exception.
1096  
1097  | Recorded type | What to verify |
1098  |---|---|
1099  | `confirmed_lost_connection` | Watchdog transport failed or the matching watchdog reported `released=true`. Retain the endpoint and error type or the release event. Verify ownership and release. |
1100  | `monitor_lost` | A co-tenancy sample failed after all three retries in §8.2. Preserve the errors and retry count for worker or audit runs. Other monitor warnings alone remain hard STOPs. |
1101  | `confirmed_kill_or_reset` | Check the signal or loss of the wrapper during a freeze against host records. |
1102  | `shared_card_resource_loss`, `card_share_timeout_or_oom` | Verify the resource loss and sharing history under §8.2, including audits. |
1103  | `lost_verification_run`, `manager_transport_loss` | Confirm a lost verification run or manager connection. Preserve every charge. |
1104  | `host_or_kill` | Reserved for the operator reconciliation record in §8.5 when no terminal record exists. |
1105  
1106  The [health check](https://github.com/dowlingwong/Agent_paper_B/blob/a9d93b127f4b3844de34dd7d3290cf9572e5abc8/r1/c3/d3c_production.py#L3222-L3277)
1107  checks PID, proposer directory and lease path before interpreting
1108  `released`. Any mismatch, invalid response body or invalid heartbeat
1109  is a hard STOP. The client also catches HTTP status exceptions as
1110  transport failures. A 403 on a heartbeat can therefore carry
1111  `confirmed_lost_connection`. Inspect the cause. Refusal, authentication
1112  or configuration error bars recovery even with that label.
1113  
1114  **When a sealed STOP has no loss type.** Only the coordinator may
1115  classify a previously unclassified infrastructure interruption after
1116  reviewing independent evidence. Leave the original `STOP.json` and
1117  seal intact. Bind one separate [record](https://github.com/dowlingwong/Agent_paper_B/blob/a9d93b127f4b3844de34dd7d3290cf9572e5abc8/r1/c3/d3c_production.py#L2366-L2427)
1118  with exactly these fields.
1119  
1120  - Set `schema` to `r1_d3c_loss_reclassification/v1`. Match the positive
1121    integer `attempt`, original file digest `stop_sha256` and the launch
1122    binding’s `note_sha256`. Require the canonical roster `campaign_id`
1123    matching the failed unit. Use JSON null only when no unit was active
1124    and the sealed record has no failed unit. Verify the completed prefix
1125    and next pending campaign independently in that case.
1126  - Give `reclassified_loss_type` as one string from the table excluding
1127    `host_or_kill`. Require `signed_by`, `signed_utc`, `reason` and
1128    `evidence`. Verify the signer against the coordinator decision.
1129    The driver checks for a nonempty name. A name alone proves no authority.
1130  - In the bound prior-attempts receipt, add the absolute `path` and
1131    `sha256` under `loss_reclassifications`. Reject duplicates, unmatched
1132    records, changed bytes, a classified STOP or a reconciliation record.
1133    Retain `original_loss_type` and `loss_reclassification_sha256` in
1134    the history. Check `recovery.loss_reclassification_record_sha256`
1135    for a reclassified last attempt.
1136    This step cannot override a hard STOP, permit an automatic retry or
1137    replace the separate second-loss escalation in §8.5.
```

## R8 lines 1152–1158

```text
1152  | Runtime | Walk every bound path, argv and hash including nested runtime references. Verify the launch-08 driver interpreter `/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3` and its LightGBM import separately from §8.1 worker interpreters. Verify both hosts and the routable adapter endpoint before Gate A. |
1153  | Isolation and data | Use sibling delegated scopes and a live fork/join probe. Exercise a non-evidence worker on each task inside the 8 GiB worker scope. Verify both image manifests, Route 1 snapshots, Breakout with no data directory and `XLA_PYTHON_CLIENT_PREALLOCATE=false`. |
1154  | Memory | Exercise the longest admissible history prompt at call 80, including the actual bounded C4 input. The call-21 fixture left only 14 MiB. Verify peak within reserve, both §8.1 admission thresholds, sidecar absence outside A5 and zero forecast/training overlap. |
1155  | Attestation | Require an observation at or after signature and at most 24 h old at launch. At each root verify health, identity, GPU, ownership, lease, model and a record no older than 24 h. Under PD-2, link each renewal to the prior digest within 12 h of the previous observation for the same live process. Test both 12 h and 24 h boundaries. Reject a gap, changed identity or stale record. Restart requires a new binding. |
1156  | Transport | Remove the smoke driver’s explicit 600 s LLM read timeout and override the harness default. Verify no LLM or sidecar inference read deadline throughout the client and adapter path. Test a reply delayed beyond 600 s with a simulated clock. Bound connection establishment and health probes. An operator may classify documented loss of progress under §8.4. |
1157  | Dispatch | Exercise §8.3 at campaign entry and before every worker, verification, audit and manager launch. Record start times, freeze and resume events, health checks and call counts. Verify that an in-flight call finishes without replay and the next call waits. |
1158  | Recovery | Exercise §8.2–8.4 with fabricated losses, failed probes, ambiguous acknowledgements, exhausted W, repeated roots, and recovery across a batch boundary. Require unique intents, no repeated admitted work and complete charge reconciliation. |
```

## R8 lines 1211–1263

```text
1211  **Gate A checks after signature and before production.** Use separately authorized engineering
1212  fixtures. Keep synthetic outcomes out of the evidence table.
1213  
1214  1. **Recovery and accounting.** Interrupt campaign k separately during
1215     search and during C6. Exercise all three signals, an uncatchable kill
1216     and a host reset. Test the first campaign and the interval between
1217     campaigns. Require byte-identical completions 1 through k−1, one
1218     fresh k with its audits and one execution of each remaining unit.
1219     Reconcile all 144 unique completions and every physical charge.
1220     Verify the imported worker ledger at each admission. Test missing
1221     and altered progress, duplicate imports, and two losses with and
1222     without the exact escalation record. Keep automatic retries disabled.
1223  2. **Sharing and STOPs.** Require `audit_monitoring=true` on import.
1224     Require `ledger_run_ids` and reconcile them with worker intervals,
1225     raw samples, boundary counts and the campaign flags. Missing IDs
1226     cannot support an exclusive classification. Check explicit error
1227     lists, unique nonempty run IDs, physical audit seeds and the failed
1228     unit snapshot. Exercise audit reuse, sharing on the last audit,
1229     a later timeout or OOM and a clean next campaign. Preserve the
1230     exclusive A5 rule and the §6.2 sensitivity analysis.
1231  3. **Runtime and identity.** Require integer `max_tokens=4096` and
1232     reject other positive values. Reject a wrong port, substituted lease,
1233     missing remote directory, second listener or stale prior watchdog.
1234     Verify TASL-7 lock ownership at every root against the observed
1235     holder. The renewal copies `lease_held=true`. A matching path alone
1236     cannot verify occupancy. Retain Compute’s G8-2 checks. Account for
1237     all 36 planned A5 starts and warm-ups plus recovery costs.
1238  4. **Heartbeat, release and tests.** Exercise a transient failure,
1239     successful resume, sender exit, identity change, failed marker write
1240     and all §8.3 release cases. Reject malformed, linked and dangling
1241     markers. Simulate a partition longer than 20 seconds. Observe
1242     watchdog release and exit, then a structured loss at the next
1243     dispatch. Verify the sealed STOP and operator recovery end to end.
1244     Exercise exhausted monitor retries and a signed reclassification
1245     with valid, duplicate, stale and mismatched records. Verify that
1246     identity and authorization errors block recovery under §8.4.
1247     Verify sidecar inactivity against training
1248     intervals. Require the [matched suite receipt](https://github.com/dowlingwong/Agent_paper_B/blob/a9d93b127f4b3844de34dd7d3290cf9572e5abc8/r1/c3/d3c_production.py#L1725-L1827)
1249     for the signed base and launch tip with `required_skips=0`. Check all
1250     [six focused entries](https://github.com/dowlingwong/Agent_paper_B/blob/a9d93b127f4b3844de34dd7d3290cf9572e5abc8/r1/c3/d3c_production.py#L84-L94)
1251     with zero skips on Linux. Preserve the harness comparison under
1252     G6-1 while the harness stays at `51c4a169`. Recheck §9 at launch.
1253  
1254  **Existing recovery limits.** In harness `51c4a169`,
1255  [`campaign_v2_diff.py`](https://github.com/dowlingwong/autoresearch_harness/blob/51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09/src/autoresearch/trackg/campaign_v2_diff.py#L788)
1256  stops on a lost verification run. Its ordinary worker loop defaults
1257  to two retries. The [manager](https://github.com/dowlingwong/autoresearch_harness/blob/51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09/src/autoresearch/trackg/manager_v2_diff.py#L146)
1258  stops on a transport exception. Neither the default loop nor catching
1259  a STOP implements §8.4. Bind the worker retry setting explicitly.
1260  Test lost verification and transport separately. Preserve the fixed
1261  four-charge verification contract and all terminal STOPs. If the
1262  implementation cannot respect these conditions, return the conflict
1263  for a decision before signing. No automatic replay of a partial pair.
```

## R8 lines 1267–1308

```text
1267  1. **Before signature.** Verify the implementation against
1268     R1-D3C-PRODUCTION-AUTHOR-RULINGS. Resolve every open field,
1269     verify the code and synthetic checks in §8.5, bind the Linux
1270     comparison in §3.4 and reconcile Compute’s proposed bindings.
1271     Confirm the exact base for the launch comparison. The proposed
1272     baseline `97417f5e` is an ancestor of the candidate. If the coordinator
1273     selects `25c9355c`, first integrate that revision, verify ancestry,
1274     update the pins and repeat the comparison on the exact pair.
1275     Report the 150 GPU-h line and 111.54 GPU-h central plan to the
1276     author (§8.1).
1277     Confirm the frozen policies, all §3–4 pins, §6
1278     fallback mapping, C6 audit reuse, launch machinery and projection.
1279     Rehash artifacts and resolve the watchdog conditions. Obtain fresh,
1280     committed Tier E acceptance of this declaration and the exact code
1281     under R1-PROCESS-TIERS. The coordinator records the stage decision,
1282     signature and PLAN row under R1-COORDINATOR-EXPERIMENT-AUTHORITY.
1283  2. **After signature, before production.** Require a healthy TASL-2,
1284     a free TASL-7 card, fresh proposer and watchdog attestations and
1285     the complete live Gate A rehearsal in §§8.3–8.5 under separate
1286     engineering authority. Require a separately reviewed, signed and
1287     published launch note and binding addendum. Bind the actual production
1288     driver, wrapper, runtime, argv, hardware, ownership and input hashes.
1289     Pin every `r1/batch` dependency used by this driver.
1290     At the final commits regenerate final and launch fixture receipts,
1291     check identity on all three nodes, exercise sidecar faults and verify
1292     the cost and audit paths. Require independent launch-commit acceptance,
1293     matched full paper and harness suites with zero new failures and no
1294     required test skipped. Smoke-only exclusions confer no new waiver.
1295  3. **Dispatch.** Apply R1-BC-BATCH-POLICY and [BATCH_EXECUTION](../runbooks/BATCH_EXECUTION.md)
1296     under the signed manifest. Keep each start with all four arms and their
1297     audits. Preserve order and enforce isolation, reservations, health,
1298     unique ownership and verified receipts. Resolve existing IDs before
1299     submitting. No automatic transition from smoke or into analysis.
1300  4. **STOP.** A missing or mismatched pin, invalid seed, failed pairing,
1301     wrong hardware, unchecked artifact, nonfinite audit or other audit
1302     failure after §8.2 infrastructure classification, budget
1303     violation, data-boundary breach or evidence change stops the line.
1304     A shared-card audit timeout or OOM follows §8.4 instead.
1305     Preserve and report the scene. The author decides evidence-validity
1306     STOPs and changes to claims or scope. Keep smoke and campaign data out
1307     of training and arm selection. Any protected access or supersession
1308     requires its own authority under R1-COORDINATOR-PROTECTED-AUTHORITY.
```

