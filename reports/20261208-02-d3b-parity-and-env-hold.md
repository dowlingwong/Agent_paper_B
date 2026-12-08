# local/20261208-02 — D.3b launch parity and environment hold

for: coordinator

**Published base** `18af12b7883d55715985f4beed33b15e8f8c2cef`.
**Candidate** `local-20261208-02-d3b-parity` at
`8be8f38a047e379b7870e1ca54894b16a46f89f9`. Restored D.3a's 64–79 CPU
affinity and FD-8 lease with matching thread environment, added an explicit
P.4 sidecar `PYTHONPATH`, checked the initial CUDA assignment for every
live PID in the job tree, and made both token fields positive for each
charged manager call. FIXR3/EGATE bypassed the harness usage-event emitter.
The smoke now checks a real synthetic manager event, beyond the existing
raw server token receipt. [Candidate branch][tip]

**Tests and review.** 108 targeted tests and 18 subtests passed, using
harness `9bb416805175149eb87b71f28d77530572aa4bce`. The five local
package hashes and ten Compute manifest entries verified.
The full suite `python -m pytest -q -p no:cacheprovider -rfE r1/tests`
compared 5,200 → 5,219 passes, with the same 164 failures, 3 errors
and 166 skips. All 167 failure/error IDs matched (SHA-256
`9103d691ea7f4e45863086ff587587da17b8a547539e56783af83fe41604e378`).
The previous tier-E review at
`e1982a32` accepted launch prep with minors and required changes to the
environment. The revised lock and parity tip were ACCEPTED WITH MINORS at
`72b9a7a4`. The stage-b successor report records the m6 disposition. [Previous review][review] · [Independent recheck][recheck]

**Environment hold.** The draft binds Compute's revised eight-package
candidate at `9613641409c0a2b5e74ecdd2c231607ebde28f0e` and its scratch
overlay rehearsal. The A3 comparison covered 6,658 gate-source slots,
the full gate roster (including held-out proposal slots), and reports
3,697 exact rows and max absolute difference `1.1102230246251565e-16`.
The card specifies label-free train/dev coverage and exact zero. The
receipt reports no label access. Ask Compute to establish the exact
input/split scope and reproduce on the admitted train/dev projection.
If a residual remains, route the exact result for disposition before
presenting `R1-D3B-ENV` for signature. The scratch record and candidate
comparison are bound as such. The accepted environment receipt remains
unset. [Compute environment record][env]

| Binding | SHA-256 |
| --- | --- |
| Candidate lock | `d0c167878bebf28b80979f18657f1c6d5ebdec22c944a4cc08560f137fc1ba06` |
| Scratch rehearsal | `b6241aed40a83847a4e693602865c6535d1a80901f232c87bb9e01c9499a8d3e` |
| Candidate A3 comparison | `db021ddbb1ef7bafd50fe56d2560b30f89ae0a00d622bc24a55b9816acf9bf70` |
| Draft manifest | `f86d029a792788cec44fea838f2d40720ebdde796f8c1554f6989748195a7e28` |
| Draft deployment | `2565a86948918ca11cc540b79bb1a30e5ed2f0fb734a997617f08e68864714ee` |
| Draft note | `b8e7f1a0bb73133388968b84c210ea58c1c3dac098e5d936dc31c2f07787391d` |
| Smoke specification | `abc7abdca6628abbb1e1538a5ff2d13862b3b71f1353934713303ec43bc08dae` |

**Next.** Coordinator routes the recheck of the parity candidate and
the environment/receipt disposition. Bind the accepted lock and receipt
in the exact author decision. The official same-job smoke still needs
the arms freeze and its own admission. The proposed production ID
`d3b-prod-20261208-a` remains unreserved.

**Decided alone.** Used the exact D.3a CPU set and lease in the draft and
kept the reported scratch comparison separate from the authorization
receipt. The corrected overlay candidate supersedes the five-package
proposal. The coordinator owns publication.

[tip]: https://github.com/dowlingwong/Agent_paper_B/commit/8be8f38a047e379b7870e1ca54894b16a46f89f9
[review]: https://github.com/dowlingwong/Agent_paper_B/commit/e1982a32019c691f40fe0441009510ff8f8570d9
[env]: https://github.com/dowlingwong/Agent_paper_B/blob/9613641409c0a2b5e74ecdd2c231607ebde28f0e/docs/r1/reports/d3b_env_lock_20261208/RECORD.md
[recheck]: https://github.com/dowlingwong/Agent_paper_B/commit/72b9a7a4cedaaf9c5ee5c1e4f5751fa206700a5a
