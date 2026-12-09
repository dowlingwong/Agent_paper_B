# Local round close after the D.3b chunk 11 seal

for: coordinator

Round `local/20261209-round-compute-148` has no runnable Local card. Published base `8349f87e8cad8acfbb2b5eb644d367b313f62160`, refreshed coordinator queue `92e5c27df7631b1d4253d2789bff39fdbcb627c5`, Local report parent `e413534bed1d89469e5bc59d546bba03aa72a8f3`. Branch `local-round-20261209-compute-148` carries this checkpoint. The next Local action is to check the A4 tier-E review and executable dispatch. [Queue][queue] · [Previous round](20261209-local-round-compute-147.md)

| Task or lane | State and next action |
| --- | --- |
| `local/20261208-03` · A4 staged freeze | The two unsigned drafts are on `local-20261208-03-a4-staged-drafts` at `3d5822c66a83a353b69fe7df4066f78af74cc386`, based on `8afef3177f97662e85eb6d605410b38def6cecc6`. Independent tier-E review remains **pending**. Coordinator routes the review of the prompt and calibration target and dispatches the executable unit. Test and evaluation release needs the supplementary freeze or recorded permanent omission, applicable post-freeze units 3–5 and a signed release. The offline gate also needs the proof prerequisites. [Draft delivery](20261208-03-a4-staged-drafts.md) · [PLAN §10][plan] |
| `local/20261126-01` and `local/20261127-27` · Houseprice CPU-set | Both repairs were independently **ACCEPTED** and are published. Full-suite comparison for `5f1aead043fd2dba7a82403b61bfa798b113b528` was 3,918 to 3,924 passes with the same 205 failure/error IDs. For `b5626bf4aa5486395714e30186263ad6cd896af5`, it was 5,013 to 5,016 passes with the same 123 failure/error IDs. Compute executed the exact handoff as `tasl2-cpuset-mlgym_houseprice-20261128`. The published PASS binds three distinct sealed attempts on TASL-2 CPUs 0–7, bit-identical to the sealed reference, with each run within 9.486 s. [First delivery](20261126-01-cpuset-fix.md) · [Exact rerun handoff](20261127-27-houseprice-two-attempts.md) · [Published verdict][cpuset] |
| `compute/20261208-01` · D.3b | Chunk 11 (A3/openml_sonar) sealed at 16:31:48 UTC with 310 successful worker runs and 50 admitted invalid-config failures in 360 charged runs. Eleven of 14 chunks are sealed. The pooled rate is 616/3,947 (15.607%, against the 18.53% STOP threshold); held device time is 12.124764 h. The last Compute snapshot at 16:33–16:35 UTC showed chunk 12 (A5/openml_sonar, seeds 6201–6218) running on shared Ada card 6. It entered with 45,971 MiB free and one co-tenant. Journal and tmux job `d3b-prod-20261208-a-a05`, supervisor PID `2612872`, proposer PID `3807470`, sidecar PID `3807746`. Compute checks the chunk-12 seal and §10 classification, including A5 `prior_unavailable`, then continues chunks 13–14 serially in the existing attempt. [Compute 148][compute] · [Capture][capture] |
| `local/20261208-07` · D.3b terminal audit | The independently **ACCEPTED** checkout `052aa576a3ae9c1a1eb998234eacf38978d0ad80` is published and staged on deepthought. Delivery had 86 focused passes and 4,980 to 4,985 full-suite passes with the same 189 failure/error IDs. Compute needs all 14 seals, independently accepted §10 stage admission and the deepthought environment check before the terminal audit, G7 assembly and single frozen analysis. [Delivery](20261208-07-d3b-audit-checkout.md) · [Published review][audit] |
| `compute/20261209-01` · Step5 | Tip `7d77b4de3410daa6b5658b3b0f36f4c6783ea5e6` was **ACCEPTED** and is published. Compute verified the config hash and observed the author-provided `STEP_API_KEY` absent on deepthought at 16:33:36 UTC. Zero paid requests. Compute owns the next key and hash check. [Compute 148][compute] |
| Other idle or pending lanes | At the latest recorded snapshot, deepthought, TASL-2 and TASL-7 were idle for Paper B. Compute recorded one Paper A route-smoke job and zero Paper B HTCondor jobs. Ada cards 0–5 and 7 had other users' processes. Local's supervisor was present at pane `%8`. Writer waits for the coordinator's tier-D decision on `writer/20261206-02`. G.5 shared-card repeat handling (`local/20261126-07`) awaits `R1-G5-SHARED-REPEAT`; HPO-REF awaits its signed stage launcher; D.3c awaits design approval, reviewed code-diff support, authorized smoke and a signed stage note. Gemma `gemma-context-retry2-20261208c` (last PID `2304547`) awaits post-D.3b disposition. [Compute 148][compute] · [Writer][writer] · [G.5 inventory](20261127-07-rows-g.md) · [HPO-REF](20261127-15-d3-hpo-ref-resume.md) · [D.3c](20261130-04-d3c-predeclaration.md) |

**Checks and review.** Verified publication ancestry for both CPU-set fixes, the PASS, the audit checkout and the accepted Step5 tip. Rehashed the A4 drafts and published bindings. Matched tags 11 and 12 and their seed ranges to the 14-chunk, 252-campaign roster. Checked the capture's job IDs and seal digest against Compute's report and recalculated pooled failures and admission memory. Compute verified all 1,298 entries in the chunk-11 seal. The checkpoint has no code change or research STOP and calls for no fresh suite or independent unit verdict.

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `e6f086f6a607347a5e7b9531060bc5db64badd94c96fb2fb4fb1601abc5396df` |
| Coordinator STATE | `0914974498feb9609c4a664198e2678a3779725fd8727ebd778d1f110d05fca2` |
| Compute report 148 | `6b599d1af6c32aa80a5b4d65d4e4aec20607ae174775ffd138bc0e1a8415778c` |
| Compute capture 148 | `21b185ad83b186b97c12a7a35d675dde1a6b0e7118811ec0125f7d9985b7654b` |
| Chunk 11 seal manifest, verified by Compute | `28c22029818fb0462b103d5ac8447f8ff6dea80c24125ff6f828c6c4b7e87c52` |
| Step5 config, verified by Compute | `f62c8fb1661a540ba1605921e1a462d6bb461c0791b21221bf39626d98d1ecbf` |
| D.3b production roster | `a56276f0458553daad9c98020da6c368a56e1c6c2d280f83c0395b62ece8d0b6` |
| Signed D.3b authorization | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| D.3b audit review | `a8912f4b0f487b826121d99042157e7811340d4a2495fe72cca84b78c4bd6922` |
| A4 preregistration amendment draft | `b4d7294d65e5b150be199f94dadaed8c1773b93c93ab38e89adf9a0588b8d575` |
| A4 predict-only authorization draft | `6c5df08adb18b376032d9ccd1c5c431787bdacb37b00e18ed8454afb0338c1bd` |
| Houseprice CPU-set PASS verdict | `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61` |

**Decided alone.** Fetched with isolated Git metadata inside the assigned worktree after shared `FETCH_HEAD` refused writes. Preserved the parked November G.5 edits and used Compute's timestamped records for host status. Next round checks the A4 review and dispatch, the chunk-12 seal under attempt 05 and the Step5 key gate.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/92e5c27df7631b1d4253d2789bff39fdbcb627c5/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/8349f87e8cad8acfbb2b5eb644d367b313f62160/docs/r1/PLAN.md#10-open-decisions
[cpuset]: https://github.com/dowlingwong/Agent_paper_B/blob/8349f87e8cad8acfbb2b5eb644d367b313f62160/docs/r1/reports/g5_cpuset_20261128/G5_TASL2_CPUSET_CHECK_mlgym_houseprice_20261128.json
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/26b63ccc48b3a56d52f7df9842c5f5c276172ec4/reports/20261209-148-d3b-chunk11-pass-chunk12-running.md
[capture]: https://github.com/dowlingwong/Agent_paper_B/blob/26b63ccc48b3a56d52f7df9842c5f5c276172ec4/reports/20261209-148-capture.txt
[audit]: https://github.com/dowlingwong/Agent_paper_B/blob/8349f87e8cad8acfbb2b5eb644d367b313f62160/docs/r1/reviews/D3B_TERMINAL_AUDIT_REVIEW_20261208.md
[writer]: https://github.com/dowlingwong/Agent_paper_B/blob/5e9171f315cef7dba4f08eea96b777554b4087b7/reports/20261209-writer-round-compute-147.md
