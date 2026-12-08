# A5 pinned dev replay: the sealed Phase-2 logits reproduce bit for bit; the three control-arm kernel configs are captured

**Task.** `compute/20261208-01` (D.3b first priority; admission 8 Dec 07:00).
**Base.** `origin/main` `4dc0d2bd9d2444995e81d974ea890eeb960d5540`; queue
`origin/coord/coordinator` `432fee3e8367d5f8c4fccdf4b0cb28952cf559ba` (the
kernel-pins review @ `4658c049` and this admission).
**Code.** clean checkout of exactly `bd7c2189d03dcbbe6fa444c22097fb77e5066747`
(`local-20261208-01-a5-kernel-pins`); harness `897d83c8efa364ec2fdd37288241cc42e01d7274`.
**Review.** `docs/r1/reviews/P4_A5_KERNEL_PINS_CLAUDE_REVIEW_20261208.md` @
`review-20261208-a5-kernel-pins-claude` `4658c049bf530817f8d1d5bcba3d448d85a56122`
(ACCEPTED WITH MINORS @ `bd7c2189`; file sha256 `f1e4078f…`).
**Host.** Ada `ucrtasl` / `zli538`, one RTX 6000 Ada card 0
`GPU-9be33fd1-8eeb-497d-772a-87362d6720be`.

## Result (five lines)

- **PASS: the A5 (Kev-4B / pooled) pinned measurement reproduces the sealed
  Phase-2 developer logits on all 371 dev rows.** `max |Δlogit| = 0.0`,
  `max |Δp| = 0.0` against the sealed calibrated reference `114ed39e…`,
  `autotune_lines = 0`, `within_ceiling: true` at the unchanged 0.001 ceiling.
- **PASS: the three control-arm captures each reproduced their own sealed
  developer logits on 371/371 rows.** `A5-kev-0.8b` `45491a7f…`,
  `A5-qwen3.5-0.8b-base` `21ff8772…` and `A5-qwen3.5-4b-base` `f6e89652…`
  are bit-identical (`max |Δlogit| = 0.0`, `max |Δp| = 0.0`) and each produced
  a `kernel-settings.json` record with its full and tail assignments.
- **No STOP and no retry.** One attempt per arm, four arms, all exit 0; fresh
  `attempt-01` directories under the new run IDs; no attempt-02, no arm reused.
- **Cost and isolation.** 0.043391 held device-hours in total
  (A5 0.012874, kev-0.8b 0.006992, qwen-0.8b 0.007027, qwen-4b 0.016499);
  every process ran sequentially on card 0 only, its PID was observed on that
  UUID, and no foreign compute process was present at any lease start or end.
- **This is a development replay, not an evidence run.** No test proposal,
  table, ledger, G.5 row, label, test label or evaluation value was read; no
  prediction file was written; no signed note, spec, pin or environment changed.
  The three capture records still need independent review and binding in
  `INPUTS.json` before the final three-arm pinned measurement for the A5
  predict-only signature.

## Measurements

| Arm | dev prompts sha256 | n | bit-identical | max \|Δlogit\| | max \|Δp\| | autotune lines | settings sha256 | held h |
|---|---|---|---|---|---|---|---|---|
| **A5** (pinned) | `19deafd5…` | 371 | 371/371 | 0.0 | 0.0 | **0** | `8c982ea8…` (`match.json`) | 0.012874 |
| A5-kev-0.8b (capture) | `f1ed9665…` | 371 | 371/371 | 0.0 | 0.0 | 8 | `f5bc3163…` | 0.006992 |
| A5-qwen3.5-0.8b-base (capture) | `298e893e…` | 371 | 371/371 | 0.0 | 0.0 | 8 | `1b88e9d5…` | 0.007027 |
| A5-qwen3.5-4b-base (capture) | `11d8a208…` | 371 | 371/371 | 0.0 | 0.0 | 8 | `cdac3f4c…` | 0.016499 |

The A5 `settings_sha256` is the reviewed L1 `match.json` (`8c982ea8…`); the
pinned run used its full and tail assignments and recorded `autotune_lines: 0`.
The three capture runs are intentionally **unpinned** autotune traces: they
record the configs that reproduced each sealed comparator, and the 8 autotune
lines are the mechanism, not a STOP. Each `kernel-settings.json` carries
`n_rows: 371`, `bit_identical_rows: 371`, its `binding` (arm, best tree,
temperature, reference logits and reference predictions), `gpu_isolation`
(card 0 UUID and PID), the full/tail six-kernel assignment table and
`autotune_stdout_sha256`.

### What is in each capture

The six FLA kernels are the ones resolved by the reviewed code:
`fla.modules.l2norm.l2norm_fwd_kernel`, `fla.ops.common.chunk_delta_h.
chunk_gated_delta_rule_fwd_kernel_h_blockdim64`, `fla.ops.common.chunk_o.
chunk_fwd_kernel_o`, `fla.ops.gated_delta_rule.chunk_fwd.
chunk_gated_delta_rule_fwd_kkt_solve_kernel`, `fla.ops.gated_delta_rule.
wy_fast.recompute_w_u_fwd_kernel`, `fla.ops.utils.cumsum.
chunk_local_cumsum_scalar_kernel`. The exact `num_warps`/`num_stages`/`BT`/
`BK`/`BV` values for every kernel and both batch classes are in
`captures/receipts/<arm>/kernel-settings.json`; the record does not duplicate
the table.

The A5 arm is **evidenced** (the L1 match is bound in `INPUTS.json`). The three
controls are **captured, not yet bound**: Local binds their
`kernel-settings.json` records into `INPUTS.json` in a new commit, the
coordinator routes a review, and then Compute runs the three-arm pinned
dev measurement. The final four-arm pinned measurement is the one the A5
predict-only note can name.

## Run and host record

| Item | Value |
|---|---|
| Run root | `/data1/zli538/paperb_d3b_dev_replay_20261208/pinned-20261208a` |
| Detached session | `tmux:d3b-a5-pinned-20261208a`, pane_pid 57317 |
| Driver | `run_a5_pinned_20261208a.sh`, sha256 `0695b4c0…` |
| Start / end (UTC) | 2026-12-08T05:36:37Z / 2026-12-08T05:39:54Z |
| Status | `EXIT=0 DONE` (`captures/status.txt`) |
| Pinned output root | `…/trackp-p4-p2-a5-dev-replay-20261208-pinned/` |
| Capture output root | `…/trackp-p4-p2-a5-dev-replay-20261208-kernel-capture/` |
| Inputs manifest | `561c2e51a325ffa5e84381eaed560a9eb36f2f33c4da279b1b096b7818b3a99f` |
| Host manifest | `captures/SHA256SUMS.host`, 54 entries, `sha256sum -c` PASS |
| Host cards at start/end | all eight idle 5 MiB / 0 %, no compute apps |
| Other processes on card 0 | none at each lease start and end |

Each leg's stdout/stderr, exit code, `card-apps-start.txt`/`card-apps-end.txt`
and `SHA256SUMS` are under `captures/legs/`. The driver verified the exact
HEAD and a clean code tree, the harness pin and clean harness, card 0 free,
the absence of the two output roots, and the four staged dev projections
before starting; it stopped before any lease if any check failed. The per-leg
wrapper launched the process with `CUDA_VISIBLE_DEVICES=<card-0 UUID>` and
polled `nvidia-smi --query-compute-apps` until the process exited; the PID was
seen on card 0 only (`gpu_seen=1`, `foreign_uuid=none` for every leg), and the
in-code `gpu_check` also asserted it for the A5 measurement.

## Evidence and hashes

| Item | SHA-256 |
|---|---|
| Code / published main | `bd7c2189d03dcbbe6fa444c22097fb77e5066747` / `4dc0d2bd9d2444995e81d974ea890eeb960d5540` |
| Harness | `897d83c8efa364ec2fdd37288241cc42e01d7274` |
| Inputs manifest | `561c2e51a325ffa5e84381eaed560a9eb36f2f33c4da279b1b096b7818b3a99f` |
| A5 sealed raw / calibrated | `10251774f6493a45fc3eb390ec3dc11ac1ae76d704b935bce858ebfe5a3af7be` / `114ed39eced2d9a907fc330b9e482bec3aa51cc311aa88e545611641ae14a10f` |
| kev-0.8b sealed raw / calibrated | `45491a7f9bf3e7f80a8c90963fca00db87fd2d40ce268577a8b04f9d8753df9f` / `2730658c7758ab8c2421a3cc44fb0a315300f3300562718ba0cc8415115f1eb8` |
| qwen-0.8b sealed raw / calibrated | `21ff8772edc98c9028ec461d13f20180d7776709a3d9eab11add15959122a76f` / `5e02a6e8d24fa43edcd4852320264dbbdd91c5fdd0463b8795823874d00edafc` |
| qwen-4b sealed raw / calibrated | `f6e89652e18083e8813723f9240a09c3739db1996e96844d67ee8afbab3d575e` / `f81c811f4b1bde5f59f38b94bb4d7281b7aa5a2be050304dbe1976d4cf0d1ed2` |
| A5 `complete.json` | `ed8233df68b7d54aa864d8c362940d21619ebf2dc6ba6d3a0838b34240877c58` |
| kev-0.8b `complete.json` / `kernel-settings.json` | `470339ec618c23c842504ec9daf9ace8accbbc1a14394642d0287d5460977490` / `f5bc3163157dd348dd1502d8ec33b03e726051e8d007ec3a7845569a78f79ba8` |
| qwen-0.8b `complete.json` / `kernel-settings.json` | `64556a99e6142f61ad2d3d2e2f01b26c68fbf20d8f8ce5fd280a0004a6d21c80` / `1b88e9d548d49b8f5d688ec3d13cc84d05c89d310a21a931a827bacb396c62f8` |
| qwen-4b `complete.json` / `kernel-settings.json` | `7f2f36939695ca4d3b45cef6f9755e33cb10ecd59408015b93c0f1ba9eff9867` / `cdac3f4c3b0cf4404af2bead0ef0ad2a1db295f92f5d69bcb66c015e123770b9` |
| `summary.json` / `driver.log` | `4cb8d77daee4fa2ec22a07a3c108208596db87a0e62fdb15a3fc70b6f07b83d7` / `b0e668023207258bf61da9f261caa2210437147bd02f49782c6d4499189ddf75` |
| Host manifest | `8965bcbfb3b75b51fb4ced0133df6cd4631a25c5ebf438be5d0f75f145785f57` |
| Review file | `f1e4078fec0cacf1b9e56c8f8266c081f745af81cd229681025dc4964c46b385` |

## Tests and review

- **No repository code changed.** This delivery adds the record and its
  captures only; no `r1/tests` suite is required for a code diff. The executed
  code is the reviewed `bd7c2189` bytes from a clean checkout, and its own
  identity, coverage, env, lease and isolation checks ran in every leg.
- **No test or evaluation access.** The mode is `--dev-replay-only` (measure)
  or `--capture-kernel-pins` under the same mode; both refuse non-dev rows;
  the measure path writes no predictions; the capture path writes only
  `kernel-settings.json` and `complete.json`.
- **Independent review: pending for this record.** The code review exists
  (@ `4658c049`, ACCEPTED WITH MINORS @ `bd7c2189`); this record is the
  candidate for the coordinator's independent review.

## Idle, running, blocked

- **Running (ours):** none; all four processes and the tmux session are gone.
- **Idle:** Ada cards 0–7, TASL-2, TASL-7, deepthought CPU.
- **Running elsewhere (not ours):** Ada host-owner `perm` tmux; no HTCondor
  request from us (760193.0 held).
- **Blocked:** the three captures need Local's `INPUTS.json` binding commit
  and a review; the final three-arm pinned measurement follows that; the A5
  predict-only note/signature needs the complete four-arm pinned result; the
  official D.3b same-job smoke needs the arms-frozen record and the A5
  signature; the campaign environment needs the author's `R1-D3B-ENV`.

## What happens next (the next round checks this)

1. Re-fetch `origin/coord/coordinator`; take any new Compute card first.
2. Route this record and `captures/SHA256SUMS.host` for independent review.
3. Local binds the three captured `kernel-settings.json` records in
   `INPUTS.json` (new commit); after review Compute runs the three-arm pinned
   dev measurement, then the final four-arm measurement for the note.
4. Do not rerun the captures (one attempt per arm by the admission) and do not
   change the 0.001 ceiling. Do not start the official same-job smoke or any
   campaign before its prerequisites.
5. Re-run the routine host/pool watch; no batch GPU is startable for our work.

## Decided alone

Used the published review's exact commands and the admitted clean checkout;
ran the four arms sequentially on card 0 with a per-PID leased-UUID check;
used fresh run roots and fresh `attempt-01` directories; treated capture
autotune lines as expected evidence rather than a STOP; copied the complete
receipts, logs and host manifest; changed no signed file, pin, environment,
tolerance, cap or evidence output and started no campaign.
