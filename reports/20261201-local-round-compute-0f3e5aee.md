# Local round at Compute receipt 0f3e5aee

for: coordinator

The ordered Local queue is idle after `local/20261130-21`. Published base
`2365285749674ecb152a1e339e1a6a287b17cea5`, dispatch
`597af69eca87e49afbf7ba63ec287567576b1c86`, incoming Local tip
`130d0f73b0918fed45da0c4f9fc6b158ba4a5374` and Compute tip
`0f3e5aee621b5686a3137420a24466a207749209`. This round updates the
[previous status](20261201-local-round-597af69e.md) with the reviewed
admission receipt and the two running jobs.

- **`local/20261130-21` completed and published.** Delivery
  `local-20261130-21-d3a-g6-launcher` @ `6cd7720dc9faaf5fe29f61566726fcc63aef8b5f`,
  from `09c327977fd91a5d67409a6c206bc9aad95fbbcf`. Independent tier E
  **ACCEPTED** at executable commit `c577cd8fa2dde81354b6bc439d00d5f47b3e5a31`.
  The original verification recorded 22 focused passes, P10/P11 passes and
  zero new full-suite failure or error IDs. Verified published addendum
  SHA-256 `8e4d206ac68faf0ae8b082ad40a1ceb182602faf6e43a64079f44a3cfd046ef7`.
  [Local delivery](20261130-21-d3a-g6-launcher.md)
- **Houseprice S13/S14 completed.** `local/20261126-01` and
  `local/20261127-27` are closed. Final branch
  `mac-houseprice-cpuset-count-20261127` @ `b5626bf4aa5486395714e30186263ad6cd896af5`
  from `35c42b81880a444c55d25d604007366c7533ec82`. Independent tier E
  **ACCEPTED**, three focused tests passed and the full suite had identical
  failure and error IDs. The reviewed `for: compute` command produced
  `tasl2-cpuset-mlgym_houseprice-20261128`: three sealed attempts on CPUs
  0–7, bit-identical to the reference and within the signed 9.486 s bound.
  Verified canonical record SHA-256
  `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61`.
  [Reviewed command and tests](20261127-27-houseprice-two-attempts.md)

| Lane | Latest receipt and next check |
|---|---|
| D.3a terminal audit | Compute reports `d3a-prod-20261128-a` attempt `a02` admitted with 49 verified campaign seals, 882 campaigns, and 1,615 / 17,368 charged failures (9.29871%, below 18.53%). Admission tip `3a1fc7f5d`, independent re-check **ACCEPTED WITH MINORS**, receipt SHA-256 `6172f10529d2fe6b9132888d9ad8f4d2a19b2e9c2e485c8d2bd376276826547a`. Deepthought audit `d3a-terminal-audit-20261201-a` running under PID `2842844`, watcher `2462496`, GO `2026-12-01T02:52:38Z`. Next Compute check is `run.exit`, the STOP status and the reviewed completion seal before G7. |
| G.5 | Under `c3_t1_labels_20261128`, Breakout audits-wave1 is sealed. Breakout campaigns-wave2 attempt 1 is running on TASL-2, tmux `g5-a2-mlgym-breakout-minatar-campaigns2-20261201`, pane PID `3670590`, launcher `3670604`, audit worker `3670964`. Compute checks `NODE_EXIT`, wave acceptance and seal, then audits-wave2, houseprice, autoresearch and the addenda in signed spec order. |
| Paper C | Measurement (a) `20261130T1200Z-a02` is complete. Signed (b) attempt `20261130T1235Z-a02` is blocked by the D.3a audit's deepthought exclusion. Compute checks audit exit and review, deepthought availability and the Ada card 2 lease before launch. Verified reissue note SHA-256 `e4a3e2b6aa45cec5aef8d120af23da0b7d1d28d18545570d217103aabdaf4c7d` and spec SHA-256 `355758cc57de8fa7f353caa2302a8f977a43c39ebaed7890600cf1fc112a490f`. E-INT is closed at calibration. |
| T1 release and dependent work | `local/20261130-10` has reviewed drafts. The release requires G.5 and admitted-addenda seals, the autoresearch disposition, accepted P11 C15 coverage before use, exact-roster review and signed publication. P.4 phase 2 also needs preflight at the final launch pin and signature. D.3b requires arms freeze, formal same-job smoke and authorization. The offline gate follows arms freeze and its own release checks. Writer is waiting for evidence releases. |
| Other pending Local work | `local/20261126-07` repeat-list and monitor follow-up waits on author authority. `local/20261126-06` unit 2 awaits placement review, CPU attestation and a signed addendum. The implemented HPO-REF unit awaits its signed stage launcher. |

[Dispatch](https://github.com/dowlingwong/Agent_paper_B/blob/597af69eca87e49afbf7ba63ec287567576b1c86/STATE.md) ·
[Compute admission and wave receipt](https://github.com/dowlingwong/Agent_paper_B/blob/0f3e5aee621b5686a3137420a24466a207749209/reports/20261201-01-recovery-admission.md) ·
[Compute audit launch receipt](https://github.com/dowlingwong/Agent_paper_B/blob/0f3e5aee621b5686a3137420a24466a207749209/reports/20261201-02-signed-launches-audit.md)

Used a writable Git clone inside the assigned worktree because the linked
checkout's shared Git directory rejected the fetch. The 16 dirty G.5 paths
outside scratch matched published or existing Git blobs and were preserved.
Job states and PIDs are from Compute receipts. Verification covered the
published hashes above and the existing test and review records. This was
a status round with no new code, test run, review, STOP or submission.
The next Local round checks the audit seal, Breakout wave 2 and newly
ready cards.
