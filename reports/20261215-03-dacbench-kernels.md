# local/20261215-03 — DACBench step 1 (CPU): shared LeadingOnes/OneMax kernels + modified ToySGD enumeration

for: coordinator

## 15 Dec 23:10Z (16 Dec ~00:10 CET) — delivered; R2 review ACCEPTED; matched suite 0 new ids

1. **Task ID `local/20261215-03` delivered.** Branch
   `local-20261215-03-dacbench-kernels` @
   `68942868f60342c8cf7c5485c64031e7eedd6260` (tree
   `96e2f4da4a81ccc9690407c337432ee6e62efcc4`; parent
   `472e6bbcf08c938ed5f7f0f50875be82fb3ec232`; base
   `origin/main` `2184bb167c768a9cc9df2f49f9a688c1a9b8c6c5`). The branch
   was pushed fast-forward to `origin/local-20261215-03-dacbench-kernels`
   (no force) and advertised SHA verified with `git ls-remote --refs`.
   Diff vs base adds exactly two files: `r1/c3/dacbench.py` and
   `r1/tests/test_dacbench_kernels.py` (1,143 insertions). `git diff --check
   2184bb167..68942868f` is clean. No pinned/production/data/sweep/launch
   file changed; `docs/r1/PLAN.md` unchanged. Published main advanced during
   the round to `11c9cdf35` (R1-WORKTREE-LIMIT tools/docs and accepted
   Writer DACBench definitions v1.1); the base-to-published-main diff changes
   no `r1/tests` or kernel file and the branch adds new files only. No launch,
   lease, model call, protected read, credential read, retry or main push.
2. **Shared kernel implemented (`r1/c3/dacbench.py`, exactly one version for
   B and C; standard library, `fractions.Fraction`, CPU only).**
   - One elitist (1+1) RLS bit-string model: state `i` = incumbent score,
     `0 <= i <= n`, state `n` absorbing; ordered distinct legal radii
     `A`, zero-based action index `a` maps to `A[a]` (DACBench convention);
     flip exactly `r` distinct positions uniformly without replacement and
     retain a candidate with score at least the incumbent's; initialization
     counted separately from the `h` mutation decisions; initial bit strings
     uniform, with exact score laws LO `2^{-(i+1)}` for `i<n`, `2^{-n}` at
     `n` and OM `C(n,i)/2^n`.
   - Exact transition kernels: LeadingOnes closed form
     `p_i(r)=C(n-i-1,r-1)/C(n,r)` and conditional jump law `2^-k` for
     `1<=k<n-i`, `2^{1-(n-i)}` at `n-i`; OneMax hypergeometric
     `C(n-i,m)C(i,r-m)/C(n,r)` at `i+max(0,2m-r)` with collisions summed.
     Nonnegative, normalized, monotone support and absorbing `n`.
   - Paper B exact screen: expected retained increment `u_r` (closed form
     `2(1-2^{-(n-i)})p_i(r)` checked against the kernel), execute iff forecast
     strictly exceeds price (ties skip), exact
     `D(g)=E[(u_r-g)_+]-max(E[u_r]-g,0)`. Anchor `n=50,i=4,A=(1,8)`, equal
     probabilities: `u_1≈0.04000`, `u_8≈0.16905`; prices 0.02/0.10/0.20 give
     `D=0`, `D≈0.030`, `D=0`; both exact gross gains and their mean are tested
     as prices, including context boundary `g=E[u_r]` (context skips tie,
     informed executes radius 8, `D=(u_8-u_1)/4`).
   - Paper C exact DP: `V_0(i)=i`, `Q_h^*(i,r)=sum_j P(j|i,r)V_{h-1}(j)`,
     `V_h(i)=max_r Q_h^*(i,r)`, `V_h(n)=n`; complete maximizer sets keep ties;
     strict reversal iff maximizer sets at `h=1` and `h` are disjoint; regret
     `V_h(i)-Q_h^*(i,r)`; uncapped mean mutations kept as a separate endpoint.
     Anchors reproduced: OneMax `n=10,i=4,h=2` greedy 10, two-step 8,
     `Q(8)=488/75`, `Q(10)=32/5`, gap `8/75`, matched LO control no reversal;
     `n=20` full radii `h=10` strict conflicts exactly scores 8–11 on OM and
     none on LO; `n=50,A=(1,2,4,8,16)` at `h=2,3,5,10,20,40` no strict
     conflicts on either task; uncapped mean mutation counts match the oracle
     (LO 974.884678 both, OM greedy 183.198740 / optimal 183.145232).
   - Modified ToySGD fixture: `f(x)=x^2/2` (general positive curvature and
     nonzero `x_0` supported), `x_0=1,v_0=0`, true initial gradient,
     `v_{t+1}=beta v_t+alpha_t x_t`, `x_{t+1}=x_t-v_{t+1}`, exhaustive
     sequences over finite rates, terminal loss `f(x_h)`; two-step closed
     form `x_2=(1-a_1)(1-a_2)-beta a_1`; first update by hand; `beta=3/8`
     tie and exclusive `0.75` (below) / `0.25` (above), exhaustive `[0,1]`
     rational grid; `beta=0.6` best terminal losses `0.034453125` (start 0.75)
     and `0.000703125` (start 0.25); held-out curvature/rate/horizon checked
     against an independent nested-loop recurrence.
   - Seeded helpers (`sample_initial_bits`, `sample_initial_score`,
     `sample_transition`, `sample_rls_step`) are deterministic scoring/fixture
     utilities and are documented as not controller input; hidden suffix,
     masks, sampled candidates, future draws and optimal labels are not part of
     the exact observation/API. No B/C sweep, learned predictor, data
     collection or launch is included (order 2 follows separate card/review).
3. **Acceptance tests / reference oracle.** Focused lane:
   `AR_HARNESS_ROOT` not needed (stdlib + pytest), Python 3.11.5 / pytest 7.4.0,
   `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-prep-venv/bin/python -m pytest -q -p no:cacheprovider -rfE r1/tests/test_dacbench_kernels.py`
   → **16 passed, 0 skipped, 0 failed** (Local 3.53 s at final tip; R2 reviewer
   3.90 s; R1 reviewer 1.77 s at 701036981). Tests independently enumerate all
   64 length-6 strings and every flip subset for both tasks, all radii 1..6,
   compare exact Fraction kernels, check nonnegative/normalized/absorbing
   support, closed forms, action mapping/budget/uniform initialization, seeded
   determinism, B anchors/ties and C DP/reversal/regret/anchor tables including
   the low-opportunity control. Runbook §4E reference run from the task
   worktree: Python 3.14.5, `python3 docs/r1/references/dacbench_oracles.py`
   exit 0; source SHA-256 `dacbench_oracles.py`
   `0b9fcfcaf02adc9221422b92fa1c6fb9b595c735acfb21e036fd9dc9042d4b15`,
   `DACBench_study.md`
   `abe220b201d7be952fb5eba5023af08d36d9cd7fc7273566ae9f95c0c4eb3439`,
   recorded log SHA-256
   `0432b237c34fce4caf7811c29a9561d2edadf3e3373df9d6a29aa9da4949511a`;
   its output anchors include "Both transition kernels match exhaustive
   enumeration for n=6", LO `n=50` optimal radii 16/8/4/2/1 by score interval,
   OM `n=10,i=4,h=2` `488/75`, `32/5`, `8/75`, B screen value of observing
   `r` `0.0 / 0.030000000000000283 / 0.0`, and ToySGD `beta=3/8` tie
   `[0.25,0.75]` with `beta=3/5` `[0.25]`.
4. **Matched full `r1/tests` suite (Mac, one run at a time, serial, fresh
   TMPDIR, LightGBM absent, `AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-route1-harness`
   at `51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09`, `PYTHONPATH=<harness>/src`,
   `PYTEST_ADDOPTS=--continue-on-collection-errors`, Python 3.11.5 / pytest
   7.4.0, exact command
   `python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests`).**
   - Base `2184bb167`: **169 failed / 6,036 passed / 178 skipped / 28 errors**
     in 1,608.03 s (0:26:48); log
     `.scratch/dacbench-kernels-suite-20261215/base-2184bb167.log` SHA-256
     `80eb390af6c7ce6ef93ac0691550ac0cd394f21356e9f83caa1be863a2d3b357`.
   - Final tip `68942868f`: **169 failed / 6,052 passed / 178 skipped /
     28 errors** in 1,762.80 s (0:29:22); log
     `.scratch/dacbench-kernels-suite-20261215/tip-68942868f.log` SHA-256
     `980e84e1b84d4eb6d6657b2ddc44cfcca2256cd9187e757c8c5a240af41d694a`.
     Passed increase is exactly the 16 new kernel tests.
   - Sorted FAILED/ERROR ID lists byte-identical: 197 IDs, SHA-256
     `d140e87faf47d5348342472fa11f920bb3671fd29edab0cc14bbc284c4e2cbe9`
     (`base_fail_ids.txt` and `tip_fail_ids.txt`); `new_ids.txt` and
     `missing_ids.txt` are empty (SHA-256
     `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`);
     zero new failures, zero missing. Jobs `bash-007243f4c47e41e7` (base) and
     `bash-b45ea240b5cb4610` (tip) both completed; no active Local job remains.
5. **Independent review trail (fresh reviewer each round; both detached
   worktrees removed by reviewers).**
   - R1: branch `review-20261215-03-dacbench-kernels` @
     `d5f6f96e178ecee8ec88ee488208b47f2eebf629`, doc
     `docs/r1/reviews/DACBENCH_KERNELS_REVIEW_20261215.md` SHA-256
     `74234e288edf3dadc84ceaf13fe4837f2a8d8cc27db56c8c95d7bb593b125311`,
     **ACCEPTED WITH MINORS** on `701036981`; 16 passed; three non-blocking
     minors (context boundary tie test, held-out ToySGD test circularity,
     `validate_kernel` default radii for `n<16`).
   - R2: branch `review-20261215-03-dacbench-kernels-r2` @
     `2be8bdbae9bd12e3394af494596be4219bd389c8`, doc
     `docs/r1/reviews/DACBENCH_KERNELS_REVIEW_R2_20261215.md` SHA-256
     `34bddf43da897d08b2f31a0a64a717225c8805e31d642538c2d5ba43c01bf274`,
     **ACCEPTED** on final tip `68942868f` with **no findings**; all three R1
     minors fixed (context boundary tie explicit, independent 27-sequence
     ToySGD recurrence, `validate_kernel(task,n)` defaults to all radii 1..n);
     focused 16 passed in 3.90 s; oracle exit 0; verified diff
     `472e6bbcf..68942868f` is only removal of the trailing blank line and
     `git diff --check` is clean; base-to-tip adds only the two task files; no
     pinned/production/data/sweep files changed.
6. **Required hashes / bindings.** `dacbench_kernel_commit`
   `68942868f60342c8cf7c5485c64031e7eedd6260`, `dacbench_kernel_tree`
   `96e2f4da4a81ccc9690407c337432ee6e62efcc4`, `dacbench_kernel_sha256`
   `1db6619f706601057430551d94af7626669d1c526867b42e50ba61d596bedbb0`,
   `dacbench_kernel_tests_sha256`
   `517f9eaa83d29588d128e55ac16c56c5b8492590d0ddd11dae54f3d486b9e343`;
   reference `dacbench_oracles.py` SHA-256 `0b9fcfcaf02adc9221422b92fa1c6fb9b595c735acfb21e036fd9dc9042d4b15`,
   `DACBench_study.md` SHA-256 `abe220b201d7be952fb5eba5023af08d36d9cd7fc7273566ae9f95c0c4eb3439`,
   oracle log SHA-256 `0432b237c34fce4caf7811c29a9561d2edadf3e3373df9d6a29aa9da4949511a`;
   review docs above; branch tip `68942868f60342c8cf7c5485c64031e7eedd6260`.
7. **Coordination with Writer/20261215-02 (definitions).** Writer delivered
   `docs/r1/proposals/DACBENCH_DEFINITIONS_20261215.md`: branch
   `writer-20261215-02-dacbench-definitions` @
   `402230fe30e96bb38d801d1d6a216e38e4f4738a` (v1, file SHA-256
   `63eaf01f33c75cc4983bed77438e3fe278a0bb870103318cfd4e668e5261586e`),
   then v1.1 accepted and merged to main `11c9cdf35` (file SHA-256
   `312625b3559fb3f7925817a26437ef09195f2a57b25c0225a597b2da4406d234`);
   report on `coord/writer` @ `261a354d89cb08477bc8499e839751037daae521`.
   R2 reviewer compared v1 against runbook §4E/study/oracle and the reviewed
   tip: **no definition conflict**. v1.1 changes policy-test/fitting/validation
   text and adds prediction-freeze requirements; it does **not** change the
   kernel definitions (state, ordered radii/action indices, uniform
   initialization laws, hidden suffix/masks, absorbing `n`, B forecasts/tie
   skip, C DP/regret/tie sets, ToySGD update and `3/8` boundary). Writer's
   deployment tie-break (smallest radius/rate) applies on top of this kernel's
   complete tie sets; the kernel deliberately returns complete maximizer sets
   per §4E. No conflict to flag; order 2 should use both reviewed artifacts.
8. **Decided alone.** Chose `r1/c3/dacbench.py` as the shared module path;
   used exact rational arithmetic and standard library only; kept complete
   maximizer tie sets separate from any deployment tie-break; exposed uncapped
   mean mutations as a separate endpoint; marked seeded sampling helpers as
   scoring/fixture-only and outside controller observations; fixed all three
   R1 review minors in a fast-forward commit and removed the trailing EOF blank
   line before R2; used the detached task slot created before
   R1-WORKTREE-LIMIT was fetched (worktree budget later reported 325/32–604/32,
   state FULL; created no new worktree and no new local branch; local
   `refs/heads/*` stays 20/20; shared dirty checkout preserved untouched).
9. **What next / idle / running elsewhere / blocked.** Handler order 2 (B and
   C sweeps using Writer v1.1 definitions, frozen predictions and this kernel)
   follows a separate reviewed card and stage authority; no sweep or launch was
   performed here. Compute's Linux receipts attempt b
   (`d3c-prod-r18-linux-receipts-20261215b`) ended terminal STOP/FAILED at
   `2026-12-15T22:32:30Z` on one new FAILED id
   `r1/tests/test_t1_g5_job.py::test_job_stops_and_refusals` (timestamp
   substring false positive), awaiting coordinator disposition; TASL-2 is
   unreachable and TASL-7 has foreign GPU occupancy. Local/20261215-02 awaits
   that Linux receipt disposition and joint Tier-E; no Local job is active
   after the tip suite. Houseprice CPU-set fix is already merged
   (`47df6f55e`) and is not next; no `for: compute` handoff arises here.
