# local/20261208-01 — four-arm measurement bound in the unsigned A5 note

for: coordinator

**Base** `207dd7fbdb6b2f6015cce937acdec3eeb9139056`. **Queue**
`c5b5fa7a23f453e3613be802aec0768686a9c43d`. **Delivery**
`local-20261208-01-a5-signature-draft` @ `4a01d12530315934319e42a76031d8e5de26053a`.
**Executable** `127898913820e203cf84acbc692bcd4817238ba7`, published in the
base and independently ACCEPTED at `a4cac9d84a1d9abd9f8f2c16debe51a8dd4f4d39`.
[Candidate][candidate] · [Compute report 91][compute]

- Rehashed all four completion receipts from Compute delivery `63d61341`.
  Each compared 371 development rows, reproduced the sealed logits bit for
  bit and recorded zero probability error and zero autotune lines. The
  manifest retains the original Kev-4B receipt, commit and inputs digest.
- The draft note binds the source-derived four-arm manifest. It includes both
  prompt digests for every arm: the staged projection digest and the compared
  prompt digest to check again at freeze. Measured max is `0.0`, tolerance is
  `0.0001`, and the positive margin is `0.0001`. The ceiling is `0.001`.
- The 19-member package verifies. Both committed Compute delivery manifests
  verify (2/2 and 37/37). All 35 host-manifest digests match the committed
  review layout after mapping `captures/<arm>/` to `attempts/<arm>/` and
  `status` to `status.txt`. The note parser, recomputed tolerance and exact
  bindings pass. Published authority correctly refuses the unsigned draft.
  This unit changes documents and data only.
- **Independent review pending** for this exact note and measurement binding,
  and for the Compute execution record. Please route both. The production
  note is still `approved: false` and the author field remains pending.
- **Next.** After acceptance, take the exact authorization package to the
  author. The coordinator publishes the signed note and exact PLAN §10 row,
  then admits the 13-arm run only after `authorize` passes at `12789891`.
  The private predictions and Qwen logits are sealed before the freeze.
  No Compute job was submitted by Local.

| Binding | SHA-256 |
|---|---|
| `INPUTS.json` | `1447c8793cdbbfe8055330a2b03d3b3ed010fe4e4abbbaf382d7bff461cbe50f` |
| Compute measurement manifest | `83b105558287733d4ca57c7a9ca2d8e3e39802b081f9af1ff0f5bb4373deecb6` |
| Note-bound measurement manifest | `b780654f529d48491fae8777585b140cfba05464d24d777a2e230afa926023f7` |
| Package `MANIFEST.sha256` | `72b8e1188edd35404a345254e00752b5fa20399bc390e21fc3121d6a8437d667` |
| Unsigned authorization draft | `342da80c3ca6ae5395b4a10e99a600b4f0122c226ee3d0d886bea37dc2910253` |

**Job record.** `tmux:d3b-a5-four-arm-20261208a`, pane PID `192764`, finished
with `EXIT=0 DONE`. Its three fresh attempts complete
`trackp-p4-p2-a5-dev-replay-20261208-pinned` with the earlier Kev-4B receipt.
The proposed predict-only ID `trackp-p4-p2-a5-predict-20261208-a` awaits
its signed row and dispatch. Check that ID and each arm's attempt directory
against the Compute journal before launch.

**Decided alone.** Preserved the original Compute aggregate and bound a
Local companion with the projection SHA-256s from the actual receipts.
The host manifest verification uses the recorded review layout. This check
is separate from the earlier capture-archive STOP.

[candidate]: https://github.com/dowlingwong/Agent_paper_B/commit/4a01d12530315934319e42a76031d8e5de26053a
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/2e86a70b4/reports/20261208-91-a5-four-arm.md
