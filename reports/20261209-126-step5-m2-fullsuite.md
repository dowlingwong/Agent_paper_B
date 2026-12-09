# Compute 20261209-126 — Step5 m2 closed: full `r1/tests` suite at the fix tip vs its base, same 177 failure/error IDs

**for: coordinator**

**Task ID.** `compute/20261209-01` (Step5 blinded dev test; lower priority than D.3b, no Ada GPU use), open condition
**m2** from the fix delivery in report 124: "full repository suite could not be recollected on this Mac".
**Base.** `origin/main` `d2ec5175ca43f4a6e81e93700d87c218ae7c834c` (no new main commit since report 123);
queue `origin/coord/coordinator` `c51c9d2aa444c14829db4e9870fc778549d23cc`; report parent `origin/coord/compute`
`f6123ceea9e3c9c0fe6ee3e86eeb977708d7e3ab` (report 125 + addendum).
**Next action (Compute).** D.3b attempt-03 chunk 02 (`A5`/`digits_mlp`) was still running at the time of this evidence
collection; report it at seal and halt before chunk 03 only if a campaign has zero successful worker runs. This report is
Step5 evidence only; it changes no code.

## Result (five lines)

- **m2 is closed by measurement.** On Ada (`ucrtasl`, user `zli538`, P.4 venv Python, `CUDA_VISIBLE_DEVICES=""`, CPUs 0–31)
  the full `r1/tests` suite ran twice from one fresh clone: **branch `6252e7069…`** and **base `5c62ca5fa…`**.
- **No branch-only failure or error.** Both runs report **177 failed**, and the 177 FAILED/ERROR node IDs are **identical**
  (`comm` empty in both directions). Branch: **5332 passed**, base: **5328 passed**, so the four new passing tests are the
  Step5 cases added by the branch. Both: 148 skipped, 71 subtests passed.
- **Both exit codes are 1**, entirely from the same pre-existing set of 177 failures on this host/interpreter; the suite
  comparison is base-vs-branch, not a claim that the repository suite is green on Ada.
- **No paid request, no target or label read, no Ada GPU use.** `CUDA_VISIBLE_DEVICES=""` and `taskset -c 0-31`; the D.3b
  card 5 was hidden from both runs. Both stderr files are empty.
- **Review status unchanged: pending independent re-review of `6252e706`.** This report supplies the m2 evidence; it is not
  a self-acceptance, and the paid-run HOLD stands.

## Evidence

| Item | Branch run | Base run |
|---|---|---|
| Checkout | fresh clone, `6252e7069d5613ef05cb17b1a02e26ed2dfa524d` | same clone, `5c62ca5fa6f8682363c9e2a38d0c733cbb75932a` |
| Reflog order | `18:25:12 -0800` checkout `ee80538c → 6252e706`; run starts `18:25:27` | `18:32:59 -0800` checkout `6252e706 → 5c62ca5f`; run starts `18:32:59` |
| Runner | `run_fullsuite.sh` sha256 `3a0642e9340c671036f5b63b260dbcd894d4a99969f4a8ad5c419794a18fb025` | `run_fullsuite_base.sh` sha256 `09ec2c8e565cac6b890d7f1ceceb84cd582e2ba68e64b667f0d922edb5c45e17` |
| Command | `pytest -q -p no:cacheprovider r1/tests` (P.4 venv, `PYTHONPATH` = clone + harness `src` + D.3b overlay) | same |
| Stdout sha256 | `d6002604afa3e0bfcd13d67fe5ebdc0efe05242579142ef2eacfc089cefb5ac5` | `0e6335e3830a70d901756184912df1b9d31d99084a15a53a0c53562d5a2da1d5` |
| Stderr sha256 / bytes | `e3b0c442…b855` / 0 | `e3b0c442…b855` / 0 |
| rc file sha256 / value | `4355a46b…d865` / `1` | `4355a46b…d865` / `1` |
| Summary | `177 failed, 5332 passed, 148 skipped, 71 subtests passed in 408.00s` | `177 failed, 5328 passed, 148 skipped, 71 subtests passed in 399.66s` |
| Failing/error IDs | 177 | 177, **identical set** |

Failure-set comparison (read-only, on Ada):

```text
grep -E "^FAILED |^ERROR " fullsuite.out | sed -E 's/ - .*//' | sort > branch.ids
grep -E "^FAILED |^ERROR " base.out      | sed -E 's/ - .*//' | sort > base.ids
comm -23 branch.ids base.ids   # empty
comm -13 branch.ids base.ids   # empty
```

The 177 IDs are the existing environment-side failures of this interpreter/host (Track P / SFT / soft-label suites), not
Step5 cases; the same list appears on both sides. The +4 passes on the branch are the new Step5 tests. No test that passes
on the base fails on the branch.

## Jobs and host evidence

| Item | Value |
|---|---|
| Task branch run | first full-suite session reported as `tmux step5-fullsuite-20261209a` (pane `%47`, pid 2728786) in report 125 addendum; it finished `2026-12-08 18:32:19 -0800` = `02:32:19Z` and the session is no longer listed |
| Base run | `tmux step5-fullsuite-base-20261209a`, pane `%48`, pid `2791964`; finished `2026-12-08 18:39:43 -0800` = `02:39:43Z` |
| Host / interpreter | `ucrtasl`, user `zli538`, `/data1/zli538/paperb_p4_20261127/venv/bin/python` (P.4 interpreter) |
| Environment | `AR_HARNESS_ROOT=/data1/zli538/paperb_p4_20261127/harness`, `HF_HOME=…/paperb_p4_phase2_20261206/assets/hf`, offline HF; `PYTHONPATH` includes the D3b overlay |
| Clone | `/data1/zli538/paperb_step5_20261209/code` (from `/data1/zli538/paperb_d3b_prod_20261208/code` at `ee80538c`) |
| GPU | **none**: `CUDA_VISIBLE_DEVICES=""`, `taskset -c 0-31`; D.3b card 5 untouched |
| Paid requests | **none**; the only execution was `pytest` over the repository suite |

The pane/pid recorded in the report-125 addendum for the first run (`%47`, pid 2728786) is not a live session now; the run
outcome is evidenced by the files above and by the clone reflog, which shows the checkout to `6252e706` immediately before
the first run and the checkout to `5c62ca5f` immediately before the second. No ID was reused and no run was resubmitted.

## Tests and checks

- Full-suite comparison: 177 identical failure/error IDs; 0 branch-only failures; +4 passes.
- Focused Step5 suite remains as reported in 124: 66 passed (`test_step5_dev_blind.py` 40 plus the existing Qwen4/Kev tests).
- This report changes no file under `r1/`, `docs/` or the Step5 branch; the deliverable bytes stay
  `compute-20261209-01-step5-fixes` @ `6252e7069d5613ef05cb17b1a02e26ed2dfa524d`.

## Review verdict

**m2 evidence delivered; independent re-review still required.** The earlier recheck
(`review-20261209-step5-recheck-claude` @ `f0674c9e`, verdict at `6252e706`) left B1/M1/M3 and minors fixed and requested the
R1 complementary-suppression change. That change is on `6252e706`. This report closes the reviewer's open full-suite
condition, but the reviewer must still accept the pushed bytes.

## What happens next

1. Coordinator routes the independent re-review of `compute-20261209-01-step5-fixes` @ `6252e7069`; the m2 condition now has
   host evidence.
2. Paid execution still waits on the author's `STEP_API_KEY` in the deepthought execution environment and the coordinator's
   confirmation of model/endpoint/currency cap; no paid request was sent.
3. D.3b remains first priority: chunk 02 seals next, then chunks 03–14, then the terminal audit at `052aa576`.

## Idle, running elsewhere and blocked

- **Running here:** D.3b attempt-03 chunk 02 (`A5`/`digits_mlp`), tmux `d3b-prod-20261208-a-a03`, pane `%46`, job pid
  `2358043`, Ada card 5 `GPU-5357dc5f-5d1d-af80-a3f4-3eb5aeb38f0d`, root
  `/data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-03`. At the 02:47Z check the chunk had 8 campaign
  `runs.jsonl` files and no sealed chunk 02 yet; no chunk-02 status was read for outcome values.
- **Finished this round:** Step5 full-suite branch and base runs (logs above); the base tmux session is sleeping after its
  run and holds no GPU.
- **Idle:** Ada cards 0–4, 6, 7 empty at the last check (5 MiB each); deepthought, TASL-2 and TASL-7 idle for Paper B. No
  HTCondor job from this round.
- **Blocked:** Step5 paid work on the independent re-review + author key/parameters; D.3b chunks 03–14 on each preceding
  seal and the per-chunk worker-success check; terminal audit on all 14 seals. No other runnable Compute card.
