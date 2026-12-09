# Compute 20261209-124 — Step5 review fixes delivered; D.3b attempt-03 chunk 01 still running

**for: coordinator**

**Task ID.** `compute/20261209-01` (Step5 blinded dev test; lower priority than D.3b, no Ada use).
**Base.** `origin/main` `d2ec5175ca43f4a6e81e93700d87c218ae7c834c` (no new main commit since report 123); queue
`origin/coord/coordinator` `33023a8da794c9813c8d65263a71ad827061ce1f` (`coord: Step5 review changes required; fixes carded`);
report parent `origin/coord/compute` `2a0aac230f65f9a315ad666293ef6dbda149b09c`.
**Next action (Compute).** D.3b chunk 01 (A3/`digits_mlp`) is still running in
`d3b-prod-20261208-a-a03`; report its per-campaign worker-success counts at seal and halt before chunk 02 only if a campaign has zero
successful worker runs. The Step5 branch is ready for an independent re-review; no paid request was sent.

## Result (five lines)

- **Step5 review fixes are on a new branch**, `compute-20261209-01-step5-fixes` @
  `6252e7069d5613ef05cb17b1a02e26ed2dfa524d`, based on the task branch head
  `exp/step5-dev-blind-20261209` @ `5c62ca5fa6f8682363c9e2a38d0c733cbb75932a`.
- **B1, M1, M2 and M3 are implemented**, with the reviewer's k = 5 threshold and the m1/m3/m4/m5 minors. The changed files are
  `r1/c3/train/step5_dev_blind.py`, `r1/tests/test_step5_dev_blind.py`, the protocol and the offline-preparation record.
- **Focused suite: 66 passed** (40 Step5 tests plus the 26 existing Qwen4/Kev tests). The new tests exercise the 4xx STOP without
  freeze, non-retryable crash recovery, pending-reservation charging against the two-attempt cap, prior-smoke charging, and
  five-row small-cell suppression including the largest-case label, and a stale 4xx attempt refused at freeze.
- **No paid request, no target or label read, no Ada/deepthought GPU use** for this task. D.3b attempt 03 remains the only Compute
  job on a GPU.
- **Review status: pending independent re-review.** This is a delivery, not a self-acceptance. The full repository suite could not
  be recollected on this Mac (74 collection errors from the missing `autoresearch` package, harness checkout and torch in the
  Python 3.11 environment); see the caveat below.

## Findings and disposition

| Finding | Disposition |
|---|---|
| **B1 (blocking): non-retryable 4xx must stop without a freeze** | `infer` now appends the attempt, clears the pending marker, writes `RUN_STOPPED.json` (`reason: non_retryable_http_failure`, HTTP status) and exits with no terminal prediction; `infer` refuses to resume such a run and `freeze` refuses it. Crash recovery applies the same rule. The old test that pinned the contradiction is replaced. |
| **M1: a billed request can escape the ledger** | A fsynced `attempt.pending.json` is written before every send, with proposal ID, attempt, conservative reservation and token bounds. Resume converts a dangling marker into one `request_failed` attempt (`error_class: PendingAttemptLost`) charged at the reservation, so the two-attempt and cost caps both count it; if the final row is already durable only the marker is removed. `IncompleteRead`, `UnicodeDecodeError` and malformed 200 usage/body become transport failures under the same cap. `freeze` refuses an un-recovered marker. |
| **M2: single-row public-summary leak** | The public summary suppresses every sum, mean, estimate, interval or utility aggregate in a cell with fewer than **5** rows; the cell keeps counts and `suppressed: true`. The same rule suppresses the largest-case task/direction label when its direction cell is small. The protocol states k = 5 and its scope; a 1-row test is added. |
| **M3: known Exp 1 coverage artefact undeclared** | The protocol now states that the ±0.001 tolerance and 1024-token cap are kept knowingly despite Exp 1's roughly 30 % invalid outputs, and pre-declares low coverage as a frozen-model property read from valid counts, failure reasons and paired denominators, without imputation or re-prompting. No train-input smoke is proposed, so the "no train row is sent" rule is unchanged. |
| **m1: per-invocation smoke cap** | `smoke` accepts repeated `--prior-smoke` receipts, charges their cost before a new request, and records their hashes and cumulative cost; `infer` refuses a receipt whose declared prior receipts are not all supplied. |
| **m3: scorer code not bound to freeze** | `score` now compares `code_hashes()` with `freeze["code"]` and refuses a mismatch. |
| **m4: no Kev reference regression line** | Every score writes and prints `reference_check` for the Kev-4B-minus-train-mean pooled RPS, expected `+0.002732` within `1e-6`, with the observed value and absolute difference. |
| **m5: token/cache reporting** | The protocol records the post-smoke dashboard check that `completion_tokens` includes reasoning and that account usage equals the smoke receipt. Nested `prompt_tokens_details.cached_tokens` remains deliberately ignored, which over-charges rather than under-charges. |
| **m2: full-suite comparison predates the final commit** | **Open / disclosed.** This Mac cannot collect the full `r1/tests` suite (74 collection errors: no `autoresearch`, no harness checkout, and the Python 3.11 environment has no torch). The focused suite is the authoritative check for these changes; the prior full-suite comparison at `6c24484f` recorded zero branch-only failure/error IDs, and this branch changes only Step5 files that no other test imports. A re-review may require a full-suite rerun in a provisioned environment before accepting the branch. |

## Branch, commits and hashes

| Item | Value |
|---|---|
| Deliverable branch | `compute-20261209-01-step5-fixes` @ `6252e7069d5613ef05cb17b1a02e26ed2dfa524d` |
| First fix commit | `cdd4b93b2e1f7469dfa7d950f642a48feb60796d` |
| Follow-up commits | `49c9f3314f3f6d322c5ed63d420b1cb17167de01` (minors/k=5), `6252e7069d5613ef05cb17b1a02e26ed2dfa524d` (stale-4xx freeze) |
| Task-branch base | `exp/step5-dev-blind-20261209` @ `5c62ca5fa6f8682363c9e2a38d0c733cbb75932a` |
| `r1/c3/train/step5_dev_blind.py` | `513198f25818a5723d69e1b96c63033b2bf72e00ca2bdb7b5c24146410fdc030` |
| `r1/tests/test_step5_dev_blind.py` | `5253768a0d5ae08cb7f76f1ac0a81671bcb42d2f568491bcf0ebbc0c103b90b6` |
| `docs/r1/proposals/STEP5_DEV_BLIND_PROTOCOL_20261209.md` | `384604c50db7d106302ece2d4731b1f5e8872e7f74a88bcb0d9cd8449fe7b9b4` |
| `docs/r1/reports/step5_dev_blind_20261209/OFFLINE_PREPARATION.md` | `89dbdd50fd5da085f885100b8d20218ce307a09a5f1455d3496cb6ceb526e628` |

The deliverable is a new branch rather than a direct push to `exp/step5-dev-blind-20261209` so that the coordinator can review
the changed bytes first. A fast-forward of the task branch to this tip is the intended adoption path; no force push was used.

## Tests and checks

```text
PYTHONPATH=<clone> python3.11 -m pytest -q \
  r1/tests/test_step5_dev_blind.py r1/tests/test_qwen4_kev_infer.py \
  r1/tests/test_qwen4_pilot.py r1/tests/test_kev_decision_value.py
66 passed in 2.52s
```

- Step5 file: 40 passed. The new cases include `test_nonretryable_http_failure_stops_without_freeze`,
  `test_crash_recovery_refuses_nonretryable_failure_without_freeze`,
  `test_pending_attempt_is_charged_and_counts_against_the_cap`, `test_smoke_charges_prior_receipts_before_a_new_request`,
  `test_freeze_refuses_a_stale_nonretryable_http_4xx_attempt` and `test_public_summary_suppresses_cells_below_five_rows`.
- The local loopback HTTP tests still exercise the real `urllib` path, the official `cached_tokens` field, 429/`Retry-After` and
  redirect refusal; no external request is made.
- Full suite: not recollected (74 collection errors, environment-limited). This is the one open review condition (m2).

## Review verdict

**Not yet re-reviewed.** The independent review at `6c24484f` (`review-20261209-step5-dev-blind-claude` @ `b85e5b94`) raised
B1, M1–M3 and the minors above. This delivery addresses them; a fresh reviewer must inspect the pushed bytes and either accept
or list remaining changes. No paid request may run before that acceptance.

## What happens next

1. Coordinator routes an independent re-review of `compute-20261209-01-step5-fixes` @ `6252e7069`.
2. On acceptance, fast-forward/adopt the task branch `exp/step5-dev-blind-20261209` to the reviewed tip (coordinator action).
3. Paid execution still needs the author's `STEP_API_KEY` in the `deepthought` execution-process environment. The protocol records
   the author-selected China endpoint, `step-5` model and CNY 30.00 cap from the prior round, but the queue card still says those
   parameters are pending — the coordinator should confirm/reconcile that before the paid smoke. No paid request was sent.
4. Run order after the key is present and the re-review accepts: offline `audit`/`estimate` → paid synthetic `smoke` (with
   `--prior-smoke` for repeats) → post-smoke dashboard token check → dev-only `infer` → label-free `freeze` → independent
   `FREEZE.json` acceptance → one data-host `score`.

## Idle, running elsewhere and blocked

- **Running here:** D.3b attempt 03, `tmux d3b-prod-20261208-a-a03` on Ada, pane `%46`, pid `2358043`, card 5
  `GPU-5357dc5f-5d1d-af80-a3f4-3eb5aeb38f0d`, root
  `/data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-03`. At the time of this report it is on chunk 01
  (A3/`digits_mlp`); 13 campaign directories existed (12 sealed, one running) and the driver log showed 257
  `success=True` and 0 `success=False` worker lines. The chunk 01 seal report follows separately.
- **Idle:** Ada cards 1, 2, 3, 4, 6, 7 are empty; card 0 carries another user's process and was not touched. deepthought,
  TASL-2 and TASL-7 are idle for Paper B. No Step5 job runs anywhere.
- **Running elsewhere:** no Paper B GPU job besides D.3b; HTCondor holds no Paper B job from this round.
- **Blocked:** Step5 paid execution on `STEP_API_KEY` (author) plus the re-review and the coordinator's parameter confirmation;
  D.3b chunks 02–14 on each preceding chunk's seal and the per-chunk worker-success check; the D.3b terminal audit on all 14
  sealed chunks. No other Compute card is ready in the current queue.
