# compute/20261219-75 add. 137 · Ada CPU-only A/S/δ attempt 2 · SUBMITTED (detached, once)

| Field | Value |
|---|---|
| Authorization | add. 137 (Coordinator ae161e8f0), attempt 2 once; re-checked at a6b94e500 (add. 138, code-only, no revocation) right before the intent and the submission |
| Condition 1 | probe proved locally with no outer `AR_HARNESS_ROOT`, committed first (5d13c652c, `PROBE_PROOF.md`) |
| Condition 2 | `cpu.sh` sha256 `fbe5d835d6345a104ca7bf9f06c9906034cf54325c1b61c15f4a634c3ff84998` exactly; **new** key and job dir; intent recorded 18:19:11Z, before the submission; spacing guard ok (306 s) |
| Host / kind / key | ada_server · tmux · `pbc-20261220-75-r178-ladder-a2-01e23e4cc` (job dir of the same name in the b4f scratch area; launch refuses if the dir or session exists) |
| **Remote ID** | **`tmux:pbc-20261220-75-r178-ladder-a2-01e23e4cc 3229493`**, started 2026-12-20T18:25:01Z (epoch 1797791101); journal `submitted` recorded |
| Code / harness | `01e23e4ccfa5002f765b8bd9b762d991933b9725` (code manifest `d58c5241…bb1c`, identical to attempt 1) / `9bb416805175149eb87b71f28d77530572aa4bce` |
| Payload / launch | `305e075c63a3db0c8ac068731425e707384ed7ccc225cc975b58fb3c5a8f5a52` (9,572,935 B) / `13f814a9b9602c46e85be777d6ae7469060f1a00815ffdc5e0900e2d6f40f747` |
| Link | round link and fresh health link equal to the round's connection id, `issues: []` |
| Scope | unchanged from attempt 1: no GPU (`CUDA_VISIBLE_DEVICES` empty), no lease, no card, no lane, loopback only, no fetch; scratch job dir; real b4f roots listed read-only before and after |

**Process note (no remote effect).** My first submission command at about 18:19Z was refused locally by the tool
permission layer, before ssh ran: a trailing `echo "rc $?"` needed approval. Nothing reached Ada. A spacing
stamp I issued in parallel recorded that non-contact. I did not reseed the guard; I waited for it to clear
(300 s) and submitted once with a plain command. That is one Ada contact in this turn.

**Next:** read the result on the next turn (one read-only contact, ≥ 5 min spacing). **If attempt 2 STOPs for any reason,
there is no attempt 3** (add. 137 item 3): report it and keep the provisional bounds (A 606 s, S 10 s, δ 6 s).
