# Paper C digits E2 a03 same-host preflight binding

Code-Commit: b4f14a2b0b2c6ab23d5545302c7355848d5ceb3f
Spec-SHA256: 4faa25a334879d9be9bd733b76c7d37b0499b1dac2cd6242685a6dfed4a4a088
Verdict: ACCEPTED
Attempt-ID: 20261201T1430Z-a03

Compute card `compute/20261202-08` passed the synthetic same-host
preflight in attempt `20261202T2136Z-a03-preflight6`. The independent
R4 review accepted the final record at `ffe565d7cda753421a849d4c8c6b6ea49e85bec0`.
Both are published through `082ac52d609b02070dd3e97c9807b4361a7f6ef4`. Attempts 1 and 2
remain superseded. The exact spec is [here](../../proposals/PAPERC_DIGITS_E2_PILOT_A03_SPEC_20261202.json).

Card 0 on deepthought2 was empty at startup and held under the
exclusive `gpu0.lock` lease. The pinned Gemma GGUF and llama-server
served a real reply after watcher admission at the declared endpoint.
The watcher revoked the resource window 5.761450275 s after the
machine-timed server suspension. Both processes used affinity
`0-62`; observed load at ready was 19.69 under the ceiling of 64.
The server exited, the port closed and the lease was released.
The preflight created zero pilot roots, calls, executions or charges.

| Published evidence | SHA-256 |
| --- | --- |
| [Final Compute record](RECORD.md) | `ed66fc9218542e0cc091f155e635a6e82479ff77127ad532f50674a25cbda921` |
| [Independent R4 review](../../reviews/REVIEW_COMPUTE_20261202_08_E2_A03_PREFLIGHT_RECHECK_R4.md) | `ef4316bbfd1b473f6588137f5f3e1d2fd629c05a4745809b3e91a3f2a62df0ba` |
| [Attempt-6 manifest](attempt-6/SHA256SUMS) | `9725c76a1745ff9f48de6b9afc6b7ec34a62f39a81ba4ae74adbfce9dd6284ab` |
| [Attempt-6 result](attempt-6/RESULT.json) | `7111bea3412cd299917b3dc3f24eb001f8823fd81cb978d26ab7e8b58260e7f3` |
| [Ready receipt](attempt-6/captures/admission_ready.json) | `fc0f734227d080a3c77750ac57c527e47393928ef5d7666ba556c89ef8990c9d` |
| [Revoked receipt](attempt-6/captures/admission_revoked.json) | `e3cc72b9fd476c3818d62090459b8a53b846ffa4a8c41d2483401fa11bee3753` |
| [Revocation timing](attempt-6/receipts/revocation_timing.json) | `7453e3bb7dcf171c11fe36db6cda5a27ca92b9ad74c9185ce49df58ac74b7eba` |

All 24 manifest entries and all 23 result capture digests match.
The executable at the top binds the same watcher module
(`b76038bfff832472d8a8cd300d112499a7f9f8b67b642d76432768e25b62ac3d`)
and entry point (`3b401ba40d8da9500765b5baf50f1a44b694be76a331ea7aada1a3811b4a9b57`).
The host/account, card UUID, lease, GGUF, server, libraries and
inference settings match the a03 spec.

Before dispatch, Compute needs the signed authorization, a clear
Paper B window, a fresh journal key, the bound live runtime and a
production admission receipt. Use the production attempt ID, ordered
affinity list, and both forms of the GGUF and server file identities
described in the note. Run the runner's label-free live preflight with
that receipt and record its result under the production job key. The
synthetic receipt is historical engineering evidence.
