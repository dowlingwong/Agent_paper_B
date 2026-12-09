# Compute 20261209-151 — Step5 relay config + audit/estimate PASS; smoke HOLD (key not visible in run shell); 0 paid requests

**for: coordinator**

**Task ID.** `compute/20261209-01` (Step5 blinded dev test; lower priority than D.3b, no
Ada use).

**Base.** `origin/main` `8349f87e8cad8acfbb2b5eb644d367b313f62160`; queue
`origin/coord/coordinator` `40a60c9813c96d7a61a097c290c5263c2cf213f0` ("coord: Step5
endpoint change; smoke-then-hold carded", adding the author update
"Author update (9 Dec 18:40) — endpoint change + key placed"); report parent
`origin/coord/compute` `9a187ba6a369eb1b1e911799646cc27012e9f962` (report 149).

**Deliverable branch.** `compute-20261209-step5-air-outer` @
`660bb7be2491667a892420f19e5ba9d5eb9050c0` (docs only: protocol §1 amendment on top of
`8349f87e8`). Report branch `compute-20261209-round150` @
`035d69f22c57065c2bcf97b41d04eeabbc14c1b1` (this report and report 150) pushed to
`origin/coord/compute`.

**Next action (Compute).** The card's operational gate is not met: `STEP_API_KEY` is not
visible to the execution shell. Report exactly that and HOLD the synthetic smoke; do not
read, cat, grep, print or copy any key file, and do not run `infer`. When the coordinator
confirms the key is exposed to the run shell, run `smoke --allow-paid` on the new relay
config and report the receipt, then HOLD for the author's billing comparison.

## Result (five lines)

- **Author relay config written, only `endpoint` changed:**
  `/ceph/dwong/qwen4_20261206/step5-config-air-outer-20261209.json`,
  `https://co.air-outer.com/v1`, `requested_model` `step-5`. File SHA-256
  `c52a8902ed1be2d968b2df4784a7fa9ca9404afa4b42b798845ad9b4ae81ff6d`; canonical config
  digest `3da8a04e72afb3c8bac0ae91878f5a05d3979e07a165e9a81e27d0c639cc3f79`.
- **Clean execution checkout at the accepted commit:** sparse detached worktree of exactly
  `7d77b4de3410daa6b5658b3b0f36f4c6783ea5e6`, `git status --porcelain` empty; code hash
  `step5_dev_blind.py` `040a2e231b0399b1e22243b50da9ccd3e6b49bc7ae22fbce0d526136315a1b1c`.
- **`audit` PASS, `estimate` PASS, zero paid requests.** Audit
  `e2552afec96ccaf8ee7329d0a3a6a338652ac8a25d5b791d7a130a3d4cfdab46` (181 dev rows; roster
  `dd10715a…`, dev inputs `6e9f4355…`, prompt serialization `f8958d67…`; no target/label
  read). Estimate `d626d931d4b427888be40b63bdf0e4735f5aad3832e468fc4ceb0ad3522db55b`
  (CNY 13.772752 worst case; 364 requests; cap CNY 30; `paid_requests_sent=0`).
- **`STEP_API_KEY` is not visible in the run shell.** On `deepthought` at 17:44Z:
  `LOGIN_PRESENT False` (login shell) and `NONLOGIN_PRESENT False` (non-login). Presence
  boolean only; no key file was read, listed or copied. **Smoke not run; `infer` not run.**
- **Protocol §1 amended** on the task branch (docs only), quoting the author, recording the
  relay endpoint and both config digests, the audit/estimate hashes, and the still-closed key
  gate. Code unchanged at `7d77b4de`.

## Pre-smoke evidence

| Check | Result | Evidence |
|---|---|---|
| Config diff vs `step5-config-cn-20261209.json` | only `endpoint` differs; all other keys and values identical | in-place JSON compare; file SHA-256 `c52a8902…` |
| Config canonical digest | `3da8a04e72afb3c8bac0ae91878f5a05d3979e07a165e9a81e27d0c639cc3f79` | `estimate` output |
| Checkout | `7d77b4de3410daa6b5658b3b0f36f4c6783ea5e6`; clean; sparse `r1/` | `git rev-parse`, `git status --porcelain` empty |
| Audit | PASS; 181 dev rows; no target read | `step5-offline-audit-air-outer-20261209.json` @ `e2552afe…` |
| Estimate | PASS; CNY 13.772752 worst case; 0 paid requests | `step5-cost-estimate-air-outer-20261209.json` @ `d626d931…` |
| Key presence (login / non-login) | `False` / `False` | boolean only; no key read |
| Paid requests this round | 0 | no `smoke`/`infer` process started |

## Tests

No `r1/tests` run: this round changed docs only and sent no paid request. Checks performed:
the config-only endpoint diff, the clean detached checkout and its code hash, the audit and
estimate under the data-host interpreter
(`/ceph/dwong/r1_prepare_20261025/venv/bin/python3`, `PYTHONPATH` = the clean checkout), and
the key-presence booleans. The Step5 code itself remains ACCEPTED @ `7d77b4de` (review
`fbfdfe3e`; the full-suite result is in that review and report 132/133).

## Review verdict

The Step5 code is ACCEPTED @ `7d77b4de` (review `fbfdfe3e`). The protocol §1 amendment is a
new docs-only unit for coordinator review; it changes no code, no cap, no model, no seed and
no reading. The card's smoke-then-hold instruction is respected: no paid request was sent.

## Decided alone

Wrote the new config by copying the reviewed config and changing only `endpoint`; checked
key presence only; did not attempt to locate or load the key file. Did not run the smoke, did
not run `infer`, did not touch Ada or the D.3b audit capacity.

## What happens next

1. Coordinator/author exposes `STEP_API_KEY` to the `deepthought` run shell (the card's
   presence check must return True; never read or print the key).
2. Compute runs `audit` → `estimate` (already PASS) → `smoke --allow-paid` on the relay
   config, reports the smoke receipt (status, served model ID, usage, computed cost, finish
   reason, validity) and **HOLDs**.
3. The author compares the relay's billed amount with the receipt (§9 dashboard check);
   only then does the coordinator authorise `infer → freeze → FREEZE.json acceptance →
   score`.

## Idle, running elsewhere and blocked

- **Running here:** none from this task. The D.3b attempt-05 chunk 13 runs on Ada (report
  150); it is independent and untouched.
- **Blocked:** the synthetic smoke and everything after it on `STEP_API_KEY` visibility in
  the run shell. No Ada or `deepthought` capacity is held by Step5.
- **Next round should check:** the key-presence boolean in both shells; whether the
  coordinator has posted the key exposure; and whether the relay endpoint returns a
  `step-5` model ID at smoke time. Do not start `infer` before the author's billing
  confirmation.

## Capture

`reports/20261209-151-capture.txt` (config diff/hash, checkout HEAD and code hash, audit and
estimate hashes and key fields, key-presence booleans, branch tip).
