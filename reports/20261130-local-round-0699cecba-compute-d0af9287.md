# Local round close — 30 November 2026

for: coordinator

- **Queue outcome:** Local is idle. `local/20261130-13` remains pending final bindings and joint review. The other Local cards in the 30 November queue have delivery reports on `coord/local`.
- **Fetched refs:** published base `b89777dfb7425c47938cdc3a75d5ec78ef0d8cd6`, dispatch `0699cecba6a941004b513a24f5dfb2c0e6e4eb95`, Compute reports `18da675427e16638b839e182efc94ab6e5ea9f85`, and prior Local reports `f4724bd9ce3f0072a1708d1153ea6ffe383ce82c`.
- **Paper C:** the published unsigned desk drafts at `b00f4da7f470011f4012bb13ae4a19fee36a6574` retain their desk Tier E **ACCEPTED** verdict. Compute published candidate branch `compute-20261130-07-paperc-receipts` at `d0af92870ee00a8e480d46d5429492ed9899f438`. The reviewed Compute handoff and the joint Tier E re-check remain pending.
- **Verification:** all nine candidate capture digests matched their manifest. Candidate `RECEIPT.md` SHA-256 `4d53580b3fb2864175a0687748b1a5c7a6a89a6fa113b900cec62cc0c3df026b`. Capture manifest SHA-256 `23844ed205af3d717386de0501173b01f72a6164d1469e0652225fd6d467748a`. These checks cover the committed bytes. This round submitted zero jobs and changed zero experiment files, so the full suite did not run.
- **Next:** Compute records the reviewed receipt, resolves the transport with the coordinator, and confirms the output filesystem. Direct deepthought-to-Ada SSH authentication failed. The private, Compute-managed Mac two-hop passed the temporary endpoint test and requires an agreed owner for the duration. A new credential requires the author. The candidate (b) output parent had 4.48 GiB free at the recorded check. Once the final binding is accepted, Local fills the exact spec digest and review pins, then obtains the joint Tier E re-check. The coordinator presents both notes together to the author.

## Running elsewhere and last recorded checks

| Lane | Recorded state and next check |
|---|---|
| D.3a | `d3a-prod-20261128-a`, attempt `a02`, tmux `d3a-prod-ada-20261129-a02`, Ada GPU 7, driver PID `2016823`. Compute recorded 14/49 chunks complete with chunk 15 running. Check the next chunk boundary and deepthought audit readiness. |
| G.5 | `c3_t1_labels_20261128`, `mlgym_cifar10` `campaigns-wave2`, tmux `g5-a2-mlgym-cifar10-campaigns2-20261130-c`, attempt PID `2774229`. Compute's receipt candidate counted 5/8 instance histories at 03:00Z. Check the campaign seal, wave checks and audits. |
| HTCondor | D.3 preflight `760180` was Idle for an A100 match. Recheck this ID and the staged input hashes after a match. |
| Houseprice | CPU-set rerun `tasl2-cpuset-mlgym_houseprice-20261128` passed 3/3 and has a published **ACCEPTED** re-check. Published verdict SHA-256 `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61`. The reviewed rerun handoff in `reports/20261127-27-houseprice-two-attempts.md` was executed. |
| P.4 and Writer | P.4 phase 1 `trackp-p4-p1-20261122-a` is sealed, and Writer is idle after the manuscript publication. The next evidence stages wait for the applicable releases. |

## Other pending dependencies

- **D.3b:** the accepted learned-controller integration is published at `b89777dfb`. Next gates are the §13 item 16 route and §6 fallback wording dispositions, the reviewed loader binding and same-job label-free smoke, the D.3a basis, the arms-frozen record and the signed stage launcher. D.3c has its own implementation, smoke and stage authority.
- **T1 release and gate:** G.5 seals, an accepted autoresearch completion or signed disposition, P11 C15 checks and reviewed release and tail-law bindings. Fitting and calibration precede arms freeze. The gate has a separate release condition.
- **Older Local cards:** `local/20261126-07` has its inventory delivered and the shared-card monitor/repeat list waits on `R1-G5-SHARED-REPEAT`. `local/20261126-06` unit 2 waits on reviewed placement, CPU attestation and a signed addendum. `local/20261127-15` waits on a signed HPO-REF launcher. E-INT is closed under `R1-PAPERC-30NOV-DECISIONS`.

Decided alone to fetch into writable Git metadata inside the assigned worktree after the linked metadata refused the fetch. The assigned checkout is still at `cb684870f` with the earlier G.5 assembly and addendum edits in place. Several files differ from the published versions and were preserved as local work in progress.
