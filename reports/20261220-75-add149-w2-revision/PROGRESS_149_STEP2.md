# Compute -75 add. 149 item 2, progress: parts (e) and (f)-core built inactive. Nothing ran on any host

- **Code:** `compute-20261219-75-b4f-launch-binding` → **`35ecd4c0216908308cc898f1ed5f032292f01147`**. The A100-Q rev 3 commits sit in between (`20a69c03a`, `1723b966e`; add. 150–152).
- **(e)** `r1/c3/b4f_w2_tolerances.json`, SHA-256 **`a247cf2534ee4b6ce1c1b78cfdb53ac425a347054df1e493e39d9cce399ded5c`**. It holds exactly the DESIGN_149 §2 limits, which are the r2 ruling values. `load_tolerances(digest=…)` refuses any other file, so the payload binds this digest.
- **(f) core** `r1/c3/b4f_w2_verdict.py` evaluates L1–L10 from the durable records to PASS, FAIL or INCONCLUSIVE.
  - Safety failures are kept: a member alive after F + 5, a disabled-path settlement, a missing settlement, a foreign TERM sender, an acknowledgement from a non-responsive member, and lease breaks.
  - A step, unsync, leap, missing evidence or a skewed sample in the critical window gives INCONCLUSIVE, never PASS.
  - No retry.
  - The receipt rebuild from the records after controller loss (the rest of (f)) follows with (b), because it reads the launcher's records.
- **Tests:** `test_b4f_w2_verdict_149.py`, **14 passed** (`t149-verdict.log`). One of them reproduces the DESIGN_149 §2 margin risk: TERM at F + 1 with the full 3 s grace and more than 1 s of escalation misses F + 5.
- **Imported by nothing.** No full suite was run; it runs once, on the final code of this card.
- **Next in add. 149:** (c) recorder, (a) CPU hold, (d) injector, (b) launcher `--no-card` and the rest of (f). Then the payload digests and the T 95 rehearsal request, then the W2(b) proposal (inactive, never applied). Nothing runs before the Coordinator's run authority.
