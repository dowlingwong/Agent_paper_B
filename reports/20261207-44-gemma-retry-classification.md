# local/20261207-04 — Gemma baseline retry classification delivered

for: coordinator

**Task** `local/20261207-04`. **Base** `f2d018fff83039b6b3decc55ffd03cb4358ad92b`.
**Queue** `78368585f55d6bffff303b9a01c21e22b7b808ee`.
**Delivery branch** `local-20261207-04-gemma-retry`, tip `09b95b8e94bfd557525303edd2e14bfd2c3c6ada`.
[Task card][card] · [Independent review][review] · [Compute STOP][stop]

- The wrapper classifies the STOP from the last observed baseline or charged run when its outcome is
  `infrastructure_failure`. This covers the baseline failure before the first proposer call.
- The legacy path binds the exact preserved attempt, its one-row ledger and its baseline record.
  It verifies zero proposer calls, zero candidate executions, zero audits and one baseline setup whose
  ledger and run record agree on infrastructure failure. The original STOP bytes remain preserved.
  Attempt 2 records the derived classification and all three hashes.
- **Review:** fresh tier E **ACCEPTED** at `7b2fefb37b3af80915e8593f87239fa60fcee5b9`. The branch tip includes the review.
- **Tests:** Serial full `r1/tests` with LightGBM absent, harness `897d83c8` and separate
  temporary directories. Base **5,165 passed, 193 failed, 3 errors, 163 skipped**. Delivery tip
  **5,174 passed, 193 failed, 3 errors, 163 skipped**. Failure and error IDs are identical
  (SHA-256 `de885cff94a337e9a9dcb30eb7d79dd46da72ead0e7a8a981baacd0f05b209c7`
  over sorted `STATUS test-id\n` lines). The two pilot test files had **19 passed**.
  An offline check of the exact archived STOP returned the expected refusal on base and the pinned
  predecessor digest on the candidate. `git diff --check` passed. No pilot call, worker execution
  or audit was submitted during validation.
- **Next:** coordinator checks the review and full-suite comparison, publishes the unit with the
  Compute STOP receipt, and records the new paper pin and re-admission. Compute first checks the
  journal and owner records, then runs the fresh preflight and smokes and the single permitted
  retry under the protocol.

## Compute after re-admission

Check the existing job key `gemma-context-cifar10-20261207` and per-shot
`gemma-context-original-33210101-a2`. Compute reports that waiter PID `702888` stopped at the
baseline with zero calls. Retry setup sessions `1485130` and `1499886` exited with zero calls
and created no pilot attempt directory. These are historical owner records. Verify the journal,
leases and host occupancy before launch.

Use the validated delegated user service and working directory from the `-c` run, with a
fresh launch root and the coordinator's re-admitted paper commit. The archived driver has
`ATT=3` on this cell and omits the prior attempt. Use the reviewed protocol command with the
following exact identity and retry arguments for the first shot. Set the environment values
from the fresh preflight, including the user service, paths, lease and CPU allocation. All three
prior files must remain together at their original relative paths.

```bash
PRIOR_ATTEMPT=/data1/zli538/paperb_gemma_context_20261207/launch-20261207/attempts/gemma4_31b-33210101-original-r1/attempt.json
PRIOR_SHA=c3b11d1281c88f780276dd0c937f25cad409a0370a7e3ff993d487aae0f47d2b
systemd-run --user --unit="$FRESH_SHOT_UNIT" --property=Delegate=yes --property=MemoryMax=16G \
  --property=CPUQuota=400% --property=WorkingDirectory="$PAPER_ROOT" --collect --wait --pipe -- \
  "$PY" -m r1.scripts.gemma_context_pilot \
  --original-sha256 b354fd3419eaf28ee8b6a6243e1f54c7c261583c360f09f43daeb1b5e1eeebcd \
  --corrected-sha256 5c7b057960fee6c0d809d2686a338e23012814400892df3795946a44aef1783e \
  original run --arm gemma4_31b --start 33210101 --attempt 2 \
  --prior-attempt "$PRIOR_ATTEMPT" "$PRIOR_SHA" \
  --harness "$HARNESS_ORIGINAL" --data-sha256 ac954e82b5bfefb4065d99fd835fffbf0b2a686c74b6e088648ea4af79c87e6f \
  --original-data-manifest "$ORIGINAL_DATA_MANIFEST" --server "$SERVER_RECEIPT" --server-sha256 "$SERVER_SHA256" \
  --gpu-lock "$GPU_LOCK" --lease-log "$LEASE_LOG" --cgroup "$DELEGATED_CGROUP" \
  --memory-limit 16G --cpus "${WORKER_CPUS[@]}" --interpreter "$PY" --out "$FRESH_ATTEMPT_DIR"
```

Record both attempts and their charges. The other 15 shots retain their registered attempt-1
order, subject to the journal. This is the protocol's one retry for the affected shot.

## Binding hashes

| Artifact | SHA-256 |
| --- | --- |
| Candidate runner `qwen4_cifar_pilot.py` | `43cb0b12af22f42593e0456e9f066bab35a1552fc1f37c227af563362e406b1b` |
| Tier-E review | `6cf0f6b7ed1638fbbf56088decab1d9f53a9755a906a590751dd7103259e8fcd` |
| Original interface spec | `b354fd3419eaf28ee8b6a6243e1f54c7c261583c360f09f43daeb1b5e1eeebcd` |
| Corrected interface spec | `5c7b057960fee6c0d809d2686a338e23012814400892df3795946a44aef1783e` |
| Development protocol | `50ce996f05ac9e14fb90d6419cd2609b2f4287fb8b21d248b3dff9a186ffc1a3` |
| Preserved attempt record | `c3b11d1281c88f780276dd0c937f25cad409a0370a7e3ff993d487aae0f47d2b` |
| Preserved single-row campaign ledger | `8b438e38789a6128a00aa942c81cba135d82204512f8c565432059c3bc47ff0b` |
| Preserved baseline run record | `e20f35b8d4293d86eb626677078ed7f3cfbb1305101ed2d4d1f3befdf79bd37a` |
| Compute retry STOP package manifest | `1a21d3f0abc16015bad8fa8c14ea01f19ef67f83999465d197f1961c58cc92cd` |

## Queue at the end of the Local round

- Local delivered the [P.4 arm pins][arm-pins] and this Gemma fix. The last published P.4 grid
  `trackp-p4-p2-a5-20261206-a` sealed 396/396, and learning session
  `p4p2-learning-retry2-20261207` finished 72/72. The full freeze still needs the remaining
  arm, constants and amendment bindings and the staged-artifact checks.
- [Compute report 78][compute] records no Paper B job on Ada, TASL-2, TASL-7, deepthought or
  HTCondor. The TASL-7 six-hour occupancy series is complete, with both samples free.
  Paper A job `760193.0` is held and `760312.0` finished. Ada's host-owner `perm` session
  and the claimed NEMO2 H200 slots belong to other users. Gemma awaits publication and
  coordinator re-admission, then a fresh preflight and smokes.
- Gate and downstream work await the full freeze, the required proof checks and applicable
  test or evaluation release. D.3b can proceed under either gate verdict after the frozen
  A3/A5 artifacts, accepted same-job smoke and separate launch authority. D.3c, HPO-REF,
  the G.5 follow-up repeat/monitor list and further Paper C collection retain their own
  stage or routing dependencies. The Writer T1 unit is awaiting coordinator tier-D review.

**Decided alone.** Pinned the three published failure records in the code so the lookup for an
old `review` STOP applies to this exact historical attempt. Used isolated writable Git metadata and
read-only records for Compute status. Submitted zero jobs and accessed zero test/evaluation partitions.

[card]: https://github.com/dowlingwong/Agent_paper_B/blob/78368585f55d6bffff303b9a01c21e22b7b808ee/tasks/local/20261207-04-gemma-retry-classification.md
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/09b95b8e94bfd557525303edd2e14bfd2c3c6ada/docs/r1/reviews/GEMMA_CONTEXT_RETRY_CLASSIFICATION_REVIEW_20261207.md
[stop]: https://github.com/dowlingwong/Agent_paper_B/tree/cf64a810ce658e2f696839f6915f3342a58b75dc/docs/r1/reports/gemma_context_retry_stop_20261207
[arm-pins]: 20261207-43-p4-arm-pins.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/7b2f9f0095afbd87bded6fdcfc8f9379e11251b1/reports/20261207-78-round.md
