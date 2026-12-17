# Point 1 of the ruling · requests, kernel pin, attempts, exposure (Coordinator, 17 Dec 2026)

- **Retained C CPU request** `20261216-dacbench-c-cpu-stage-v1` (created 15 Dec 23:38 UTC, digest c679efc3…). It holds only the request and its pin; no review, no verdict, no launch. It belonged to the former roles and cannot be resubmitted. Its draft (`docs/r1/proposals/DACBENCH_C_CPU_STAGE_20261216.md`, unsigned) is superseded by the design accepted as 20261216-c-theory-exact-design-v1. It used no attempt and no CPU allowance.
- **Kernel pin.** `r1/c3/dacbench.py` on research main has sha256 1db6619f706601057430551d94af7626669d1c526867b42e50ba61d596bedbb0, the same bytes as at 68942868f60342c8cf7c5485c64031e7eedd6260. No commit has changed the file since.
- **Prediction bytes.** `prediction.json` at commit 2247f43e6f55bf2a82e1d77a2659e7c4bb29a266 and on research main: both 07f0e14fddd4b2afb533fb49481b0ce05da2d8869b293a26f2c325c3032c3686, equal to the reviewed copy. A superseding file follows with the corrected code and is published before any exposure.
- **Attempts and allowance.** `score` has never been called on the validation grid. No attempt is used; 30 CPU-minutes remain. Development work used 2.65 CPU-s of its own 10 minutes.
- **Exposure.** Local searched all remote refs, reports and task branches since 15 Dec for values of the grid: design text only. Paper B's LeadingOnes study uses its own grid and stays separate.
- **Still to bind in v2:** ACCEPT, PLAN row, external CPU limit, attempt receipt, R1-BC-CPU-ADMISSION-RETRY, the complete tie report.
