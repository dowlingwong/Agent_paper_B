# D.3b sidecar: deployment route (rev 7 §13 item 16) and the fallback wording of rev 7 §6 — decision sheet

**Coordinator**, 30 Nov 2026, 04:30 CET, published `main` `b89777df`. Tier D; decides nothing. Needed before the D.3b label-free same-job smoke
(acceptance item 3 of `docs/r1/proposals/D3B_SIDECAR_CHECKS_20261130.md`), i.e. before the arms freeze; it does not block anything today.

## Q1 — where the A5 sidecar runs (§13 item 16)

Rev 7 §13 item 16 left this open (provisional: the v2.1 image if it passed I2/I3 and if one HTCondor job could hold both containers).
Evidence now on `main`: `docs/r1/reports/d3b_image_route_20261130/RECORD.md` (PASS, review accepted): `r1/c3/serve.py` imports and loads in the
Track P v2.2 rootfs and in the Ada P.4 venv; v1 lacks `causal-conv1d`/FLA (version-compatible, not performance-identical); HTCondor co-residence is
unverified. D.3 runs on Ada (R1-D3A-ADA), and A5 is trained and calibrated in the Ada P.4 venv.

| Option | What | Assessment |
|---|---|---|
| **A (recommended)** | Sidecar on the **Ada direct route, Ada P.4 venv** (the stack A5 is trained/calibrated in), same job and device lease as the proposer, separate loopback endpoints, `/health` digest checked before forecasting | Matches training stack; no new image or scheduler path; route record PASS |
| B | Sidecar from the Track P v2.2 image (extracted rootfs) on Ada | Works, but a second stack beside the training venv (Python 3.12.15 vs 3.12.16, freeze differences) |
| C | HTCondor co-residence (proposer + sidecar containers in one job) | Unverified; would need probes and changes the D.3 host route |

## Q2 — rev 7 §6 "on a sidecar failure the fallback prior answers" vs the implemented transport behaviour

The client on `main` (`r1/c3/d3_sidecar.py:21,169`) classifies a lost connection/socket/process as `SidecarLost` = **infrastructure failure**, which
rev 7 §3.1 (1),(3) already handles (sealed, whole chunk re-attempted, never an outcome, never a STOP, nothing counted). Reply-level faults (non-200,
invalid JSON, missing/non-numeric bins, invalid probability vector) take the **fallback prior**, log `prior_unavailable`, and count toward the §10
**1 % fallback STOP** (unchanged). A health/forecast **digest mismatch** is a protocol STOP (§10 pin mismatch).

**Recommendation:** read §6's "sidecar failure" as reply-level failure only; transport loss follows §3.1; §10's 1 % threshold unchanged; the count of
`SidecarLost` re-attempts is reported descriptively in the D.3b report. Recorded in the final D.3b note as the author's reading, not as a change to frozen
rev 7.

## The reply that decides

> D.3b sidecar：Q1 = A（Ada 直连、P.4 venv、同作业），Q2 按推荐（传输丢失按 §3.1，回复级失败走 fallback 计入 1%）

Any other choice: name it, e.g. "Q1 = B".
