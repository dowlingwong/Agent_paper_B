# Owner decision · 20 Dec 2026 08:44 CET · §4F containment-proof budget, and progress rule

Recorded by Coordinator 76a2b79d from the owner's explicit approval in chat. The same text is appended to `coordinator.md` in the main checkout.

1. **§4F engineering GPU cap +17.563333 GPU-h, from 46.449445 to 64.012778 GPU-h total.**
   - The increment is **only** for the eight Ada containment proofs that Science requires (`reports/20261219-sci-packets/B4F_CONTAINMENT_PROOF_STANDARD_SCIENCE_RULING.md`): each path alone, at 339 / 501 / 95 / 30,579 s useful time (R 364 / 526 / 120 / 30,604 s), charged at R. Total 63,228 GPU-s.
   - Production (260 GPU-h), refits (2 GPU-h) and audits (48 CPU-h) stay separate.
2. **Only completely idle cards.** Fix, then Local re-check, then the proofs. After the proofs and every existing review pass, continue under the existing authorization (owner 19 Dec 23:32, item 5) without another routine confirmation.
3. **Do not disturb §4A or other users.** D.3c stays deferred. Paper C stays low-cost.

## Progress rule (in force immediately)

- An active task with **no substantive progress for 60 consecutive minutes**, and no confirmed external wait, is investigated by the Coordinator automatically: re-dispatch or alert.
- Heartbeats and repeated checks are not progress.
- On every wake-up the Coordinator reads the `alerts` in `.work-edits/paperbc-flow/progress.json` and investigates each task individually. **No blind resubmission.**
- The owner runs the automatic check on the host. The Coordinator does not deploy a second one.
