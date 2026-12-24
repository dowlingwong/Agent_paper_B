# E4: independent reading of the code before the lease

The code was written by Local. Compute read it in four parts (24 December 2026), Local then checked each reading, and the Coordinator decided with a test for every point. No root had been trained and no validation image opened.

| Part | Finding | Decision |
|---|---|---|
| Recovery | A kill between the synced final receipt and its two ledger entries made a finished root missing, or ran an empty root again | **Fixed** under ruling `quality-e4-admission-r2`: `enter_last_receipt` enters a receipt only if it names exactly what the ledgers hold. Tested at every kill point, also inside the repair, with 15 receipts that must be refused |
| Recovery | "Take the phase `empty` out of the phases before exposure" | **Refused.** Before the final record a prefix failure must restart once (section 9, `kill_at_prefix_failure`) |
| Card | The runner counted any process on the card as its own earlier runner. With a process of others, every open root would have become missing after an interruption. The wrapper would have waited to the end of the lease | **Fixed** under R1-CARD-SHARE and the same ruling. Found by the Coordinator |
| Seal | No path was found by which a sealed outcome shows in a name, size, count, digest or error text | – |
| Verification at use | Prefix records of a development root could be missing, extra, changed or exchanged without notice | **Fixed**, with tests |
| Verification at use | The body of a receipt could carry records for an arm that refers to N, or a failure record of another root. The writer cannot produce either | **Closed** as a second line of defence, with tests |
| Verification at use | Two `prefix-0.json` files exchanged by hand between two writes of the running stage are not noticed: the file carries no root tag | **Known limit.** The runner never does this. A change of the file form would touch the two independent programs as well |
| Order of events | "Prepared development roots are skipped after a kill" and "their units are charged twice" | **Refuted by a test.** Outside H2 a finished prefix without exposure is an interruption and restarts once |
| Charges | The pause between two starts was charged as CPU time if the second start died before its first charge | **Fixed**, with a test |
| Charges | If the runner is killed while it waits for a publication or fits, the seconds are entered under `start`. The total is right; the 900 s allowance for these phases begins again | **Known limit.** It can only lengthen a wait, never a cap |
| Order of events | If the ledger of the run itself is damaged, no terminal record can be written | **Known limit.** The wrapper then stops and asks for a decision |
| Wrapper | If the runner died and a process of its own group stayed, the wrapper waited to the end of the lease and then asked for a decision | **Fixed**, with a test. Only the group that the wrapper itself started is ended |
| Wrapper | A kill before the first line of `run.jsonl`, or between the record of a start and the start, ended the stage although continuation is mandatory | **Fixed**, with tests. It goes on without `run.jsonl` only if the runner was killed and the output folder holds nothing of a stage. A runner that ends by itself, or a lost ledger, still asks for a decision at once. **Known limit:** if the whole folder is lost during the first start, this looks like a stage that never began |
| Wrapper | If others filled the card at the end of the lease, no closing start followed and no terminal record was written | **Fixed**, with a test: the closing start trains nothing and needs no room. An unclear answer of the driver still fails closed |
| Verifier | A changed `checkpoint.pt` was not reported if the receipt did not name the file | **Fixed**, with a test |
| Verifier | After the terminal record, a durable receipt that is missing in one of the two ledgers passed as a missing root without a finding | **Fixed**, with a test |
| Verifier | A development receipt that leaves out a planned arm passed | **Fixed**, with a test |
| Verifier | The permitted state at the checkpoint was reported as an outcome if a kill left it in a part file | **Fixed**, with a test and a broken control |
| Report | The table of roots counted every engineering, D1, D2 and D3 root as missing, because only H2 and H1 got a status. No estimate, interval or decision line used these numbers | **Fixed**, with a test. Found by the independent recomputation program on a synthetic stage, after the first design digest and before the lease; the second design digest replaces the first |

**Independent recomputation.** A second program, written by Compute from the request without the scoring code, was run on two finished synthetic stages, one of them with ten failed branches. 791 and 793 values agree, among them all fits, estimates, bootstrap intervals and tables per endpoint. What is left are the wording of one label and three counts whose rule the request does not state.

The restoration gate at all six pairs of prefix and checkpoint, one kill with automatic continuation through the real command line, and the kill tests under the deployed wrapper and verifier are part of `r1/tests/test_sgd_dl_e4.py`.
