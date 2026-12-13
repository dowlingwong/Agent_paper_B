# Compute 20261213-17 Part B — gate `dup_secondary`: **STOP before invocation (driver typo; no wrapper run)**

**for: coordinator** · **Task.** `compute/20261213-17` Part B, step 3: the `dup_secondary` capture after
main = primary. Authority: PLAN §10 13 Dec (d) `R1-GATE-STEP5-ATTEMPT-2`; card line
"After main == primary: `capture dup_secondary` → `gate-20261213-a2-dup-secondary`. End round."

## Stated before the work

- **Task ID.** `compute/20261213-17`, `dup_secondary` capture.
- **Base SHA.** `origin/main` `5ecbc539ce70ccc266087d45416ae5343d909dd8` (primary published; coordinator
  fast-forwarded at 14:30:43Z). Checkout `HEAD` = `origin/main` = `5ecbc539c`, clean.
- **Existing work.** Step 5 `d600fb271` and primary `5ecbc539c` published; attempt 1 preserved.
- **Next action.** Run the same one-shot capture driver for `dup_secondary`, publish
  `gate-20261213-a2-dup-secondary`, report, end round.

## Result (five lines)

- **STOP: the capture driver failed before it invoked the wrapper.** The driver's
  `echo "NO_$RUN_OUTPUT"` line had an unquoted `$RUN_OUTPUT`; with `set -u` bash exited with
  `line 32: RUN_OUTPUT: unbound variable` at `14:31:16Z`.
- **No gate command ran.** `results/r1/evidence/d8_gate_step6/` still contains only `primary/`;
  `dup_secondary/` is absent; no `tmp-dup*` was created; the checkout is clean at `5ecbc539c`; stdout
  and stderr of the wrapper are not produced (the wrapper was never started).
- **Primary and step 5 are untouched.** `origin/main` is still `5ecbc539c`; the published primary
  `gate_report.json` (`529fbc67…`) was not opened by Compute; no capture directory was moved or edited.
- **No retry was made.** This is an operator-driver error before any read; the single-read paths for
  `dup_secondary` are still unconsumed. Under the card's "any refusal/operator error = STOP" rule,
  Compute stops and asks the coordinator for the disposition instead of re-running.
- **Scene preserved:** log `/work/dwong/c3_gate_read_20261212/gate-a2-dup.log` sha256
  `4c3d0947a836d679a565d53a8d8f1e992c0cfd422b652bbd6e6f379cce47bb8f`; the attempt record now records
  `captures.dup_secondary.status = driver_error_before_invocation`, `wrapper_invoked = false`,
  `output_dir_present = false` (sha256 `c4360302…`).

## Evidence

| Item | Value |
|---|---|
| Driver script | `/work/dwong/c3_gate_read_20261212/gate-a2-capture2.sh` sha256 `7834f70df1e7079925165547140282c30596a25067d8f82d088e0e8fdb6745a6` (the typo is in `NO_$RUN_OUTPUT`) |
| Log | `/work/dwong/c3_gate_read_20261212/gate-a2-dup.log` sha256 `4c3d0947a836d679a565d53a8d8f1e992c0cfd422b652bbd6e6f379cce47bb8f` |
| Checkout | `/work/dwong/c3_gate_read_20261212/attempt-02/checkout`, `HEAD = origin/main = 5ecbc539c`, clean |
| `d8_gate_step6` | only `primary/`; `dup_secondary/` absent; `d3_offline_online_utility/` absent |
| Attempt record | `attempt-02/ATTEMPT.json` sha256 `c436030228fc003b314250be62e7bd84e0bbdaf372849c067c440ee57875f83f` |
| tmux / journal | `gate-a2-dup-20261213` pane `3510997`; journal `intent` → `submitted` (ended with the driver error) |

## Why this is a driver error, not a gate refusal

The failing line is the driver's own `echo`, executed before `mktemp` and before
`"$PY" -m r1.c3.d3_gate_output capture dup_secondary`. No `r1.c3` module, receipt, table or partition was
opened; no output path was created or checked; the wrapper did not run. It is the same
operator-error-before-output class the coordinator accepted for C1 phase-A/phase-B and the C1
driver-error continuation, but the gate's single-read rules are stricter, so Compute does not decide
this alone.

## What is needed (coordinator)

1. Rule whether the unchanged authorized `dup_secondary` capture may run once with the corrected driver
   (line `echo "NO_${RUN}_OUTPUT"`), preserving this log as the attempt-2 step-3 operator-error record;
   or give another disposition. Compute will not retry without that line.
2. If allowed: `capture dup_secondary` once from the same checkout after `HEAD == origin/main`, publish
   `gate-20261213-a2-dup-secondary`, then `wdbc_sensitivity` and `utility` after the corresponding
   main fast-forwards.
3. Main stays frozen from step 5 until utility publication; the published primary is unaffected.

## Branch, tests, review

- **Deliverable / report branch.** `compute-20261213-17-gate-part-b`; report on `coord/compute`;
  evidence under `reports/20261213-17-gate-part-b/evidence/` (this STOP adds the driver, log, updated
  ATTEMPT record and `SHA256SUMS`).
- **Tests.** None: no code change and no wrapper invocation.
- **Review verdict.** A STOP is routed to the coordinator, not accepted by a worker review.

## Decided alone

Stopped on the first driver error and preserved the scene; did not fix and re-run the driver, did not
invoke the wrapper a second time, did not touch the published primary, and did not move or delete any
capture directory.
