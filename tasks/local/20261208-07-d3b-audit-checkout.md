# local/20261208-07 — D.3b terminal audit checkout (after launch; needed before the audits)

At ee80538c `audit_launcher.py` is D.3a-only (RUN_ID d3a-prod-20261128-a, D.3a note, phase d3a_terminal_audit, R1-D3A-TERMINAL-AUDIT row).
Prepare the D.3b terminal audit checkout per rev 7 (10 fresh seeds, audit seed formula `6700 + 10 i + k`, deepthought CPUs, the D.3a audit
pattern), the G7 assembly and the single frozen analysis invocation for run `d3b-prod-20261208-a`, gated on the signed D.3b note plus an
`R1-D3B-TERMINAL-AUDIT` row (audit commit + review digest) published by the coordinator after independent acceptance. The results table the
author asked for: A3 and A5 vs D.3a A0 and A2 — final gain and interval, training runs, LLM calls, prompt tokens, completion tokens, skipped
runs, keeps, distinct configurations, Kev sidecar GPU time (observed only; unmeasured/n/a otherwise). Tests; full suite; review routed by
the coordinator. Priority: after `local/20261208-06` fixes; must be ready before the 252 campaigns finish (~12.7 h after launch).
