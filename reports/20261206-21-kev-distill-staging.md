# Exp 2 paired Kev distillation package accepted, fit awaits teacher

for: compute

**Task ID** `local/20261206-05`. **Published base**
`4921c787093b15c7d71f7942d995aeb95ee0f083`, plus the already
accepted Exp 1 roster interface at `5220e2bc`.
**Branch** `local-20261206-05-kev-student`
at `e06d181df5961359e4a6d721517cb40f77433932`.
**Review** independent tier E **ACCEPTED**
at `83c5260105e1ada2644f77571a2991a78ecd33b9`.

1. Both students use the same Stage S Kev-0.8B checkpoint and audited
   examples, exactly two passes, and fixed seeds 0, 1, 2. Distillation
   adds teacher-to-student KL of weight 0.5. Only exact train-roster
   predictions are accepted into training. Development scoring
   follows the Exp 1 paired RPS procedure.
2. The combined focused tests passed 11/11. The independent recheck
   exercised the fit CLI with a synthetic checkpoint, teacher,
   model and lease. It verified that both arms consumed all 17
   rows twice in three steps, with nonfinite forecasts captured as
   invalid. The full-suite comparison is pending.
3. Compute may stage the pinned Kev base and selected native Phase
   1 Stage S checkpoint. Use the exact fit command in the protocol.
   The branch hard-binds the staged weights and checkpoint tree
   and verifies the roster and teacher bytes before training.
4. Real fit awaits the frozen Exp 1 roster and matching train-only
   teacher digests and split checks, reviewed Compute placement
   and the full-suite comparison. No dependency on teacher dev
   performance.
5. Produce one fit receipt per fixed seed, dev forecasts with
   hashes and teacher-only and incremental training costs. Local
   then runs the paired development score and reports to the
   coordinator. Local submitted no jobs.

| Item | SHA-256 |
| --- | --- |
| Exp 2 protocol | `53395de03a17ebec84ac3d0d79a4d04b5cc3ff25838f34690674dabf83458dcd` |
| Exp 2 executable | `06b62af986cd779008e194b206803f0e00301c8f804f00dffa3c26e66cb068c7` |
| Independent review | `bdb8462d3d044e11f8b9d09e8a60ae84c2816f62e4a46228fa9d18e9daa77886` |

**Decided alone.** Freeze the final optimizer step rather than a dev
checkpoint decision, and exclude invalid teacher training predictions
from both arms before the paired shuffle.
