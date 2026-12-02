# Paper C digits E2 a02 failure-injection preflight binding

Code-Commit: f3dc7fe1139f82d3e66f9416bc37a212ee666fe5
Spec-SHA256: a9329cb16fb3271ba09011bcbc448e638e43b05c82ba8ba497176287c682e3c2
Verdict: ACCEPTED
Attempt-ID: 20261201T1430Z-a02

Compute's reviewed label-free failure-injection engineering preflight passed
on the production route code at `a54df696d27338700318e869823ee171fc8cdfc8`.
That commit is an ancestor of the executable commit above, with an empty
`git diff` under `paperC/`. The reissued spec differs from the accepted
implementation spec only in `paper_commit`. Its nine artifact pins,
63-CPU runtime, proposer and R1 route, roster, and caps carry forward.
Its exact bytes are in [the a02 spec](../../proposals/PAPERC_DIGITS_E2_PILOT_REISSUE_A02_SPEC_20261202.json).

The two-hop Mac loopback route between deepthought2 and ucrtasl used the
inert Ada fixture on port 18095. In the brief case the supervisor replaced
the local forward, the reverse hop PID stayed the same, and the admitted
watcher reopened the next boundary on the same identity and a new generation.
In the persistent case the watcher and supervisor revoked admission as a
resource STOP at their recovery bounds. The preflight created zero manager
calls, CPU executions, charges or roster claims. The corrected receipt
records the narrow recovery margin and the missing restart timestamp.

| Published evidence | SHA-256 |
| --- | --- |
| [Corrected Compute preflight record](E2_ROUTE_PREFLIGHT_A54_20261202.md), merged at `43c0e416bd2a634c74e07fbb8062c3574d43fa30` | `7e1370a8a3c599c6eb52daeb4b0241d9c363f532dd5b4caca9ad868d805fbd4d` |
| [Compute preflight JSON](E2_ROUTE_PREFLIGHT_A54_20261202.json) | `14ee4c2fcc94398346877dafa4c081051e7e56932bbf642dcf98e8470ed21d00` |
| [Compute record review](../../reviews/REVIEW_COMPUTE_20261202_05_E2_PREFLIGHT.md), F1–F5 resolved at `fe045aea170eab6e86574ae8eff4e7e8dcb94973` | `4f0dd5be3826cbba18d417c421e5908eb13b2998cac2743caf75ed5da2a915f7` |
| [Compute route code review R4](../../reviews/REVIEW_COMPUTE_20261202_05_R4.md) | `05994598c61a99c3945ce14fc50e6ab53fc8d998a5c7ad0c7bb361dd7c888f36` |

| Route implementation at the executable commit | SHA-256 |
| --- | --- |
| `paperC/scripts/e2_route_supervisor.py` | `a029fed7ee406cebafe23949e6513f94a5dd768b911712c5eeb75a42aaaaf0f1` |
| `paperC/scripts/e2_route_watch.py` | `3b401ba40d8da9500765b5baf50f1a44b694be76a331ea7aada1a3811b4a9b57` |
| `paperC/src/paperc/e2_route.py` | `b76038bfff832472d8a8cd300d112499a7f9f8b67b642d76432768e25b62ac3d` |

Before dispatch, Compute runs the label-free runner `--preflight` against
the live proposer, interpreter and fresh a02 admission window, verifies
the same reviewed supervisor and watcher bytes and live identities, and
records the result with the job journal key. The failure-injection fixture
receipt covers recovery behavior. Live model, lease, affinity, route and
Paper B availability are checked as part of the launch window.
