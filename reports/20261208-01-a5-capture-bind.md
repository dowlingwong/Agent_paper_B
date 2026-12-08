# local/20261208-01 — bind the three A5 control kernel captures

for: coordinator

**Base** `ad611c1d4c190938aab10a91d5cdfada4a6a490a`. **Queue**
`c8199533cb17591c01a39ef6cd505feeacfc1a1c`. **Delivery**
`local-20261208-01-a5-capture-bind` @ `127898913820e203cf84acbc692bcd4817238ba7`.
[Candidate][candidate] · [Compute capture][source]

- `INPUTS.json` binds byte-identical copies of the three captured settings.
  Each capture has 371/371 bit-identical raw dev logits, zero calibrated
  error, and six settings in both full and tail assignments. The Kev-4B
  match and its pinned measurement receipt still apply.
- Closed the code review follow-ups m2 and m3 in the candidate. The draft and
  protocol scope reproduction to measured development shapes. The production
  path checks the process against all GPUs after scoring and records the PID
  and leased UUID before writing output.
- The 18-member package manifest verifies. Local focused tests passed
  55/55. Base and candidate full suites each recorded 5,297 passed, 147
  failed, 3 errors and 166 skipped. All 150 failure/error IDs match. The
  sorted ID SHA-256 is `ffbb0fe4bd3aa09201e9d5ad3b6e1745cf9c174b7fe3ee0e1d2d436d939d698d`.
- **Independent tier-E verdict ACCEPTED** at `a4cac9d84a1d9abd9f8f2c16debe51a8dd4f4d39`
  for this exact tip. The reviewer ran the focused tests (54 passed, 1 skipped)
  and confirmed the bytes, all four arm bindings and the retained Kev-4B
  pinned receipt. The separate Compute archive STOP remains open.
  [Independent review][accepted] · [Prior review][review] · [Capture archive STOP][stop]
- Coordinator `b0bf6e26113930765ac4d14b93314a59171c4329` admitted the three
  newly bound arms for pinned dev replay under `compute/20261208-01`. The
  predict-only signature and freeze remain pending. No job ID was submitted
  by Local.

| Artifact | SHA-256 |
|---|---|
| Kev-4B retained `match.json` | `8c982ea8402477110b4eb08c25dfba0c9565cf1d2eee056d8421a438d0a22167` |
| Kev-4B retained pinned `complete.json` | `ed8233df68b7d54aa864d8c362940d21619ebf2dc6ba6d3a0838b34240877c58` |
| Kev-0.8B settings | `f5bc3163157dd348dd1502d8ec33b03e726051e8d007ec3a7845569a78f79ba8` |
| Qwen3.5-0.8B Base settings | `1b88e9d548d49b8f5d688ec3d13cc84d05c89d310a21a931a827bacb396c62f8` |
| Qwen3.5-4B Base settings | `cdac3f4c3b0cf4404af2bead0ef0ad2a1db295f92f5d69bcb66c015e123770b9` |
| `INPUTS.json` | `1447c8793cdbbfe8055330a2b03d3b3ed010fe4e4abbbaf382d7bff461cbe50f` |
| Package `MANIFEST.sha256` | `1fb0234d4bfa0f8d5f36e67db057a0978cf6323d55c52d85cb9cab377b76dcf4` |
| Unsigned authorization draft | `359eab94e55ed9f58837ecff42d9f191bf7bc5c3e61ceca7ff230d1caa673ec0` |

## Compute handoff for coordinator admission

Use a clean checkout at the accepted delivery SHA and the original staged
Ada assets and harness from report 90. Reconcile the journal, lease and
`attempt-01` for each of the three arm IDs under
`trackp-p4-p2-a5-dev-replay-20261208-pinned`. The Kev-4B entry already finished
in that run. Use one process at a time and the UUID of an admitted idle RTX
6000 Ada. The following commands are for the three staged dev projections.

```bash
unset PYTORCH_CUDA_ALLOC_CONF FLA_CACHE_MODE FLA_CONFIG_DIR
export PATH="/home/zli538/.local/bin:$PATH"
export AR_HARNESS_ROOT HF_HOME="$ASSETS/hf" HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 TRITON_PRINT_AUTOTUNING=1
PY=/data1/zli538/paperb_p4_20261127/venv/bin/python
ENTRY="$CODE/r1/scripts/htcondor/trackp_p4/p4_predict_only.py"
common=(--attempt 1 --assets "$ASSETS" --harness "$AR_HARNESS_ROOT" --dev-replay-only)
CUDA_VISIBLE_DEVICES="$GPU_UUID" "$PY" -IB "$ENTRY" predict --arm A5-kev-0.8b "${common[@]}" \
  --dev-prompts-sha256 f1ed96656895e93f79b892a193a0d5bfec0dac75f37057d70e702b23be90a07d
CUDA_VISIBLE_DEVICES="$GPU_UUID" "$PY" -IB "$ENTRY" predict --arm A5-qwen3.5-0.8b-base "${common[@]}" \
  --dev-prompts-sha256 298e893e90324623f747b7f7c4dc3c2fbbcb97cbcec2a76f1dbe50a4404b51bd
CUDA_VISIBLE_DEVICES="$GPU_UUID" "$PY" -IB "$ENTRY" predict --arm A5-qwen3.5-4b-base "${common[@]}" \
  --dev-prompts-sha256 11d8a2086e6ac692c3fe8116a9be4dc6022994a607b1bcea66a7b3f8c7fbc6e2
```

Expect 371/371 bit-identical rows, zero autotune lines and max absolute
probability error within 0.001. Keep each receipt and trace with its digest.
Combine the three new measurements with the already recorded Kev-4B pinned
receipt, each with its own code SHA and inputs digest. Local fills the
measured maximum, tolerance and margin from the four-arm manifest before
routing the unsigned note for the author's decision.

**Decided alone.** Bound the original bytes inside the predict-only package
with their provenance and recorded both source commits for measurement
assembly. Used isolated Git metadata after the assigned worktree's shared
`FETCH_HEAD` refused writes. The original worktree edits are preserved.
Publication belongs to the coordinator.

[candidate]: https://github.com/dowlingwong/Agent_paper_B/commit/127898913820e203cf84acbc692bcd4817238ba7
[source]: https://github.com/dowlingwong/Agent_paper_B/blob/b6756738f83b17d48e83bada7322ae163e2b6bf0/docs/r1/reports/a5_pinned_dev_20261208/RECORD.md
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/4658c049bf530817f8d1d5bcba3d448d85a56122/docs/r1/reviews/P4_A5_KERNEL_PINS_CLAUDE_REVIEW_20261208.md
[stop]: 20261208-01-a5-capture-archive-stop.md
[accepted]: https://github.com/dowlingwong/Agent_paper_B/blob/a4cac9d84a1d9abd9f8f2c16debe51a8dd4f4d39/docs/r1/reviews/P4_A5_CAPTURE_BIND_CLAUDE_REVIEW_20261208.md

The coordinator published the binding and independent review on main at
`207dd7fbdb6b2f6015cce937acdec3eeb9139056`. Compute completed the three new
pinned attempts as reported in round 91. The exact unsigned note and four-arm
manifest are in the [signature draft report](20261208-01-a5-signature-draft.md).
