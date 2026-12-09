# D.3b author table (from `results.json` only)

Source: `results.json` sha256 `a6e8839709e4da18a690e85dc5f5fa2ddcf391832f819d549ac0f112bd104be0`, copied from FINAL_OUT seal `14d24ef5d08fcdc35bfcf4a0c199c1367b9c032b39f7e095cf79df9aa5124fe1`.
Arm rows and paired intervals are filled field by field from that file; no value was recomputed, rounded or re-derived. `unmeasured` and `n/a` are written exactly as in the file. The infrastructure line is labelled with its own sources below.

## Arm rows

| Arm | campaigns | mean_audited_final_gain_sigma | worker_runs | llm_calls | llm_tokens_prompt | llm_tokens_completion | rule_skips | value_skips | keeps | distinct_configs_executed | kev_sidecar_gpu_seconds | kev_sidecar_service_seconds |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A0 | 126 | 0.5046104706865205 | 2520 | 2555 | 3030663 | 358805 | 0 | 0 | 501 | 2060 | n/a | n/a |
| A2 | 126 | 0.4644354310289096 | 2500 | 3360 | 4892739 | 467395 | 628 | 196 | 532 | 2155 | n/a | n/a |
| A3 | 126 | 0.5611582049404285 | 2504 | 3316 | 4697135 | 459757 | 513 | 261 | 631 | 2164 | n/a | n/a |
| A5 | 126 | 0.695362298857331 | 2508 | 3295 | 4613805 | 457663 | 435 | 307 | 775 | 2175 | unmeasured | 324.79061948601156 |

## Paired gain intervals (file order)

| contrast | estimate | ci95_t | ci95_bootstrap | p_holm | reject_holm | n_instances |
|---|---|---|---|---|---|---|
| A3 - A2 | 0.09672277391151884 | [-0.05036897986279404, 0.24381452768583173] | [-0.038034945994822676, 0.24565891511488452] | 0.3908281723324152 | false | 126 |
| A5 - A2 | 0.23092686782842134 | [0.028454808895886335, 0.43339892676095637] | [0.04511040759153793, 0.436354294806825] | 0.1287200727952671 | false | 126 |
| A3 - A0 | 0.05654773425390785 | [-0.11016991475013649, 0.2232653832579522] | [-0.10024164437766667, 0.21779865478711485] | 0.5031302142618629 | false | 126 |
| A5 - A0 | 0.1907518281708104 | [-0.0068980811907340955, 0.3884017375323549] | [0.009429908615540336, 0.3903217916734077] | 0.23364388740559083 | false | 126 |
| A5 - A3 | 0.13420409391690252 | [-0.01767314531731254, 0.2860813331511176] | [-0.00811801889618752, 0.2866844394001724] | 0.24825092857305367 | false | 126 |

## Infrastructure

Production attempts (journal; `r1_d3_outcome_v2.json` rows `infra_attempts` for A3/A5, `analysis.json` `usage.*.infra_attempts_above_one` for A0/A2):

| Chunks | Attempts | Sealed root |
| --- | --- | --- |
| 01 | a02 (void, host PATH), a03 | a03 |
| 02 | a02 (void, §3.1 host environment), a03 | a03 |
| 03–07 | a03 | a03 |
| 08 | a03 (admission refusal, no chunk directory), a04 | a04 |
| 09–14 | a05 | a05 |

a01 (`run-20261208a`) was an admission STOP before any campaign and produced no chunk; a02 was void (§3.1); a03, a04 and a05 carry the sealed chunks. `infra_attempts` in `r1_d3_outcome_v2.json`: A3 and A5 each list 2 for the 18 `digits_mlp` campaigns (the chunk-01/02 re-attempt) and 1 for the other 108. A0 and A2 have no D.3b rows; `analysis.json` gives `infra_attempts_above_one = 0` over their 126 D.3a campaigns each, so every one of their rows is 1.
