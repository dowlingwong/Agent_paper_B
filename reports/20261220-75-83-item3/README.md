# compute/20261219-75 add. 83 item 3 (§2 corrections): unit report

Task: `compute/20261219-75`, addendum 83 item 3 (Science 8h r3 ruling, handoff 3). Base `8fd1bb8099b6b425cdb34b04b0271792f67b2579` (add. 84 C10/C11).
Branch `compute-20261219-75-b4f-launch-binding`, tip **`378a20b7ce0a5448b0ff9c4932674c844e400c4d`** (fast-forward, tree `be0220f0cc5b1691bab4bbb9180504d2bff78d25`).
Tier 2, CPU only, inactive until launch. No remote job. No new branch or worktree.

## 1 · Attempted-call denominator (prediction r5 §2)

- **Discrepancy.**
  - r5 says: "attempted proposal calls … Divide length stops and all invalid proposals (including length stops once) separately by all attempted calls."
  - The code divided by "proposal calls answered by the proposer".
- **Fix:** `call_summary(calls, failed, reservation)`:
  - `denominator` = "attempted proposal calls (answered + failed); prediction r5 §2";
  - `length_rate`, `invalid_rate`, `invalid_proposal_rate` and `failed_call_rate` are each divided by `attempted_calls`, and are None at 0.
  - A failed call is one with no answer: a transport loss, an HTTP error after the bounded retries, or a send refused by the reservation (0 sends). It is still an attempted call.
- **Reconciliation per blinded arm:**
  - `attempted_calls`, `answered_calls`, `failed_calls`;
  - `sends` (every transport attempt), `retries` (sends beyond the first of a call), `failed_call_sends`, `refused_before_send`, `http_error_sends`, `dropped_sends`;
  - `prompt_tokens`, `generated_tokens`, `length`, `invalid`, `invalid_proposals`, `revisions`;
  - digests of the answered and failed records;
  - the reservation snapshot, checked: every send reserved, the ended calls equal attempted minus refused-before-send, within budget.
- **Missing usage blocks certification.** Any answered call without integer usage (or with `max_tokens` ≠ 1,024) raises. The executor then writes `proposal_calls.certifiable = false` with the error and STOPs the arm (`stop_class` `proposal_accounting`). The sealed `proposal_calls.jsonl` and `proposal_failed_attempts.jsonl` are kept.

## 2 · 1,024 throughout proposal replay

`replay(rows, …, failed=())` now:
- runs every sealed send of every call, retries included, through `ingress_guard(·, 1024)`;
- allows only the last send of a call to be answered (200), and no send after an answer. So a length stop is one invalid call: no edit, no worker, no free retry;
- counts failed calls in the denominator, with at most 80 attempted calls;
- recomputes the joint spend below and refuses above the priced arm.

## 3 · Joint prompt/decode bound, retries included (full-context reservation)

**Model.** This is the priced quote (8h r3 `quote.py`): manager seconds = 0.301912 n + 0.0013584 X + 0.028934645 Y, kept in integer ns.
- Each send has x + y ≤ 32,768 and 0 ≤ y ≤ 1,024.
- Decode is dearer, so any send, answered or not, costs at most `WORST_SEND_NS` = cost(31,744, 1,024) = 73,052,038,080 ns = 73.05203808 s.
- The priced arm is `ARM_BUDGET_NS` = 80 × WORST = quote `manager(80, 2,539,520, 81,920)` = 5,844.1630464 s.

**Mechanism** (`SendReservation`, one per arm, in `OptionBChat.invoke` before the transport):
- before a send: refuse with `BudgetStop("proposal_send_reservation")`, sending nothing, unless `spent + WORST × (80 − calls ended) ≤ 80 × WORST` and fewer than 80 calls have ended. Otherwise charge WORST;
- answered: re-charge the send at `cost(x, y)` from the sealed usage (≤ WORST, and x + y ≤ 32,768 is checked);
- a call that ends unanswered: its sends stay at WORST;
- `WireTap` grants **one permit per reserved send**. An SDK-internal resend without a reservation is refused before the socket.

**Proof.** The invariant spent + WORST × (calls not yet started) ≤ 80 × WORST holds after every operation:
- a first send of a call uses that call's own reserved share;
- a retry is admitted only if the slack covers a whole extra WORST;
- an answer can only lower spent.

So the modelled manager time of all sends of the arm, retries and failures included, is ≤ the priced arm (X ≤ 2,539,520 and Y ≤ 81,920 in the linear model). The response context check is no longer the argument.

**Assumption to bind.** An unanswered send is bounded by WORST only if the server's per-slot context is 32,768. This must be in the C11 proposer flags (`-c 32768 --parallel 1`, or the equivalent per-slot context).

**Consequence for Science.**
- A retry is paid only from slack left by earlier answered calls. One worst-case send of slack needs about two cheap calls; a call of 1,000 prompt + 100 generated tokens costs 4.5537765 s against 73.05203808 s.
- **The first call of an arm, and in practice the second, cannot be transport-retried.** A transport error there ends the arm with `BUDGET_STOP` and no free retry.
- Later retries are normally affordable.
- The alternative, pricing an explicit retry allowance, is not available: the cap margin is 0.002 s.
- Science can accept this or choose otherwise in the single recheck.

## Tests (Mac, compute venv, harness 9bb4168 clean clone, loopback)

- All `r1/tests/test_b4f*.py`: **451 passed**, 0 failed. At `8fd1bb809` it was 439; the +12 are new.
- New tests:
  - quote-constant identity;
  - the reservation fills exactly at 80 worst-case calls and refuses the 81st;
  - a retry needs slack (refusals counted);
  - an unreserved resend is refused at the wire;
  - attempted-call denominator and send reconciliation;
  - missing usage blocks (2 cases);
  - reservation reconciliation;
  - replay: 1,024 on every send, no resend after an answered length stop;
  - replay: failed calls and the joint bound (one send over the priced arm is refused; 81 attempted calls are refused);
  - manager: a refused call sends nothing and is sealed as an attempted call;
  - manager: answered calls reconcile with the reservation.
- Three earlier retry tests now start from a reservation with slack (two cheap answered calls). Their assertions are unchanged.
- C4 (full suite) is still to run on the final candidate tip.

## Changed files (SHA-256 at `378a20b7c`)

```
c5eed2f974b6d325ae27cfabf0545c5315642240dd4f28eab03b43ea43bb4bfc  r1/c3/b4f_executor.py  (= new PINNED_EXECUTOR_MODULE_SHA256)
38eda9369292374bdd784828d0689517bab27fd25e228b3dea831a53af422d86  r1/c3/b4f_proposals.py
bdad512702b88059bcfb490587785b7098ff35bd032466df948fa693271b604b  r1/c3/b4f_runner.py
e0d875bf039eb17ce28149cc7ef81a9cec735428e08ccd42aef81a187ad2d51c  r1/tests/test_b4f_option_b_live.py
772c07eb7b7c4d120489d6a2ece6fba197193b87c358f176be754752d3a03483  r1/tests/test_b4f_proposals.py
```

## Next (same card)

1. Local's single review now covers C10/C11 (`8fd1bb809`, report `20261220-75-84-c10-c11`) and this item 3 (`378a20b7c`).
2. Add. 83 items 4–6, CPU only: stage-condition evidence, consolidation extracts, the PLAN row draft. Then rebind on the final tree.
3. R6.3 place-only job on Ada: held until a round with a matching fresh health link. None this round.
4. C4 on the final tip; then the final candidate to the Coordinator.
