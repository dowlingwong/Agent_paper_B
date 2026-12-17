# Attack local -53 on candidate 614999267: judgement · 17 Dec 2026, 16:00 CET

Report 51689d645, tests on branch `local-20261217-53-a4-audit-stop-attack` (b80d529a4). 10 of 15 attacks found nothing. The five findings:

| Finding | Judgement |
|---|---|
| 1. Fit with unconfirmed end **and** state file not writable: the state keeps only the reservation | No way to a repeat in the deployed job: `cmd_audit` takes the larger of records and state (`a4_job.py` 2078 to 2080); the records hold the whole allowance, so the repeat is refused. If the records are missing too, the scope check refuses while any process of the earlier audit lives. Advice |
| 2. The released runner turns a failed training into `RuntimeError` | **Not so.** The test replaced `run_config` by a function that raises. The real one leaves the loop first (`r1/c3/audit.py` 386, before 393). Run with the real worker on deepthought, pinned interpreter, engineering seed 901: a training script that raises and one that exits with 1 both give `AuditFitFailed`, class `worker_failure`; the normal script gives a result. Script: `real_failed_training_check.py`; no metric printed |
| 3. Failed row for a foreign seed | Not reachable (Local agrees): the released function copies the requested seed into the row. Advice |
| 4. State write fails before a fit: records count one fit more than the state | The larger count is used. No fit started. Advice |
| 5. State write fails while a CPU limit is charged: other class name | Audit stops, no N; the larger charge is used. Advice |

No change of the candidate. Advice 1, 3, 4, 5 goes into the confirmation code.

Linux regression of the candidate (v7, v8, v40, pilot batch, v6, D.3 audit tests): 188 passed, 1 skipped; the 24 new tests pass.
