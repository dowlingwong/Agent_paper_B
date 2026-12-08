# A5 four-arm pinned dev measurement: all four arms reproduce their sealed Phase-2 dev logits bit for bit

**Task.** `compute/20261208-01` (D.3b first priority; admission "three-arm pinned
dev measurement" at 8 Dec 2026, coordinator `b0bf6e26`).
**Base.** `origin/main` `ad611c1d4c190938aab10a91d5cdfada4a6a490a`; queue
`origin/coord/coordinator` `b0bf6e26113930765ac4d14b93314a59171c4329`.
**Code.** clean checkout of exactly
`127898913820e203cf84acbc692bcd4817238ba7` (`local-20261208-01-a5-capture-bind`);
harness `897d83c8efa364ec2fdd37288241cc42e01d7274`.
**Review.** `docs/r1/reviews/P4_A5_CAPTURE_BIND_CLAUDE_REVIEW_20261208.md` @
`review-20261208-a5-capture-bind-claude` `a4cac9d84` (ACCEPTED @ `12789891`;
file sha256 `4af5d39a…`).
**Host.** Ada `ucrtasl` / `zli538`, one RTX 6000 Ada card 0
`GPU-9be33fd1-8eeb-497d-772a-87362d6720be`.

## Result (five lines)

- **PASS: the three control arms reproduce their sealed Phase-2 developer logits
  on all 371 dev rows with the captured FLA settings now bound in `INPUTS.json`.**
  `A5-kev-0.8b`, `A5-qwen3.5-0.8b-base` and `A5-qwen3.5-4b-base` each report
  `371/371` bit-identical rows, `max |Δlogit| = 0.0`, `max |Δp| = 0.0`,
  `autotune_lines = 0`, and `within_ceiling: true` at the unchanged 0.001 ceiling.
- **The four-arm set is complete.** The three new receipts at `12789891` join the
  admitted A5 pinned receipt at `bd7c2189` / inputs `561c2e51…`
  (`ed8233df…`, `371/371`, `max |Δp| = 0.0`, `autotune_lines = 0`); all four arms
  now have a PASS in the same `…-dev-replay-20261208-pinned` run ID.
- **No STOP and no retry.** One attempt per arm, three arms, all exit 0; fresh
  `attempt-01` directories under the existing pinned run ID; no attempt-02, no
  arm reused, no stale attempt directory.
- **Cost and isolation.** 0.034944 held device-hours for the four-arm set
  (A5 0.012874 reused; new arms 0.004333 + 0.004328 + 0.013409 = 0.022070).
  Every process ran sequentially on card 0 only, its PID was observed on the
  leased UUID, and no foreign compute process was present at any lease
  start/end; all eight cards were idle before and after.
- **Development replay only.** No test proposal, table, ledger, G.5 row, label,
  test label or evaluation value was read; no prediction file was written; no
  signed note, spec, pin, environment, tolerance or cap changed.

## Measurements

| Arm | dev prompts sha256 | n | bit-identical | max \|Δlogit\| | max \|Δp\| | autotune lines | settings sha256 | held h |
|---|---|---|---|---|---|---|---|---|
| **A5** (reused, `bd7c2189`) | `19deafd5…` | 371 | 371/371 | 0.0 | 0.0 | **0** | `8c982ea8…` (`match.json`) | 0.012874 |
| A5-kev-0.8b | `f1ed9665…` | 371 | 371/371 | 0.0 | 0.0 | **0** | `f5bc3163…` | 0.004333 |
| A5-qwen3.5-0.8b-base | `298e893e…` | 371 | 371/371 | 0.0 | 0.0 | **0** | `1b88e9d5…` | 0.004328 |
| A5-qwen3.5-4b-base | `11d8a208…` | 371 | 371/371 | 0.0 | 0.0 | **0** | `cdac3f4c…` | 0.013409 |

All four receipts carry `n_compared: 371`, `batch_size: 16` and
`absolute_tolerance: 0.001`, and the same staged developer prompt digest
`50961a5d1cba902f98e801e62b4f16a4da4e6e669098dd6b53f5fa2f6bea4473` on the
compared rows. The A5 `inputs_sha256` is `561c2e51…` (the earlier inputs
manifest); the three new arms are `1447c879…` (the capture-bind `INPUTS.json`
that adds the three control settings). That difference is expected: the A5
settings source is unchanged, while the new file adds the three captured
records.

The A5 arm is the evidence-bound arm (its L1 `match.json` is in `INPUTS.json`)
and was measured once at `bd7c2189`. The three controls were captured at
`bd7c2189`, bound by Local at `12789891`, reviewed at `a4cac9d8`, and measured
here once each. This four-arm result is the measurement the A5 predict-only
note/signature item waits on.

## Run and host record

| Item | Value |
|---|---|
| Run root | `/data1/zli538/paperb_d3b_dev_replay_20261208/four-arm-20261208a` |
| Output root | `/data1/zli538/paperb_p4_phase2_20261206/trackp-p4-p2-a5-dev-replay-20261208-pinned/` |
| Detached session | `tmux:d3b-a5-four-arm-20261208a`, pane_pid 192764 |
| Driver | `run_a5_four_arm_20261208a.sh`, sha256 `4100f2bb…` |
| Start / end (UTC) | 2026-12-08T06:04:39Z / 2026-12-08T06:06:26Z; `EXIT=0 DONE` |
| A5 receipt | pre-existing `A5/attempt-01/complete.json` `ed8233df…`, unchanged |
| New arms | fresh `A5-kev-0.8b/attempt-01`, `A5-qwen3.5-0.8b-base/attempt-01`, `A5-qwen3.5-4b-base/attempt-01` |
| Host manifest | `captures/SHA256SUMS.host` (host `sha256sum -c` PASS after the final status write); review copy re-hashed as `captures/SHA256SUMS` |
| Host cards at start/end | all eight idle 5 MiB / 0 %, no compute apps |
| Other processes on card 0 | none at each lease start and end (`other_processes_start/end = {count: 0, memory_mib: 0}`) |

Each leg's stdout/stderr, exit code, `card-apps-start.txt`/`card-apps-end.txt`
and per-leg `SHA256SUMS` are under `captures/legs/`. The only stderr content is
the uv environment notice, the pinned-environment Triton 3.2.0 advisory and
weight-loading progress bars; there is no STOP text. The driver verified the
exact HEAD and a clean code tree, the harness pin and clean harness, card 0
free, the presence of the A5 receipt at its known hash, the absence of the
three fresh attempt directories, and the four staged dev projections before
starting. The per-leg wrapper launched with `CUDA_VISIBLE_DEVICES=<card-0
UUID>` and polled `nvidia-smi --query-compute-apps` until the process exited;
`gpu_seen=1`, `foreign_uuid=none` for every leg, and the in-code `gpu_check`
also asserted the isolated UUID.

The pinned path creates no `kernel-settings.json` and no `predictions.json`:
the only outputs are the per-arm receipt/lease files and the empty
`autotune.stdout` that proves `autotune_lines = 0`.

## Evidence and hashes

| Item | SHA-256 |
|---|---|
| Code / review commit | `127898913820e203cf84acbc692bcd4817238ba7` / `a4cac9d84` |
| Published main / queue | `ad611c1d4c190938aab10a91d5cdfada4a6a490a` / `b0bf6e26113930765ac4d14b93314a59171c4329` |
| Harness | `897d83c8efa364ec2fdd37288241cc42e01d7274` |
| A5 inputs / new inputs | `561c2e51a325ffa5e84381eaed560a9eb36f2f33c4da279b1b096b7818b3a99f` / `1447c8793cdbbfe8055330a2b03d3b3ed010fe4e4abbbaf382d7bff461cbe50f` |
| A5 sealed raw / calibrated | `10251774f6493a45fc3eb390ec3dc11ac1ae76d704b935bce858ebfe5a3af7be` / `114ed39eced2d9a907fc330b9e482bec3aa51cc311aa88e545611641ae14a10f` |
| kev-0.8b sealed raw / calibrated | `45491a7f9bf3e7f80a8c90963fca00db87fd2d40ce268577a8b04f9d8753df9f` / `2730658c7758ab8c2421a3cc44fb0a315300f3300562718ba0cc8415115f1eb8` |
| qwen-0.8b sealed raw / calibrated | `21ff8772edc98c9028ec461d13f20180d7776709a3d9eab11add15959122a76f` / `5e02a6e8d24fa43edcd4852320264dbbdd91c5fdd0463b8795823874d00edafc` |
| qwen-4b sealed raw / calibrated | `f6e89652e18083e8813723f9240a09c3739db1996e96844d67ee8afbab3d575e` / `f81c811f4b1bde5f59f38b94bb4d7281b7aa5a2be050304dbe1976d4cf0d1ed2` |
| A5 `complete.json` | `ed8233df68b7d54aa864d8c362940d21619ebf2dc6ba6d3a0838b34240877c58` |
| kev-0.8b `complete.json` / settings | `4d111a4f42a72ed82502d3bf764a9ff1332d4b9fe78d7fb7a09ab7da7fe5b461` / `f5bc3163157dd348dd1502d8ec33b03e726051e8d007ec3a7845569a78f79ba8` |
| qwen-0.8b `complete.json` / settings | `31ed60be2e7321b3cda1c66b930f2d8b4b32e98d37b2854bb7111664a7f64a3c` / `1b88e9d548d49b8f5d688ec3d13cc84d05c89d310a21a931a827bacb396c62f8` |
| qwen-4b `complete.json` / settings | `c3ae9100df43ff7280570e1068af67cb7439c4d7edeeac5841a80aad5aef65a0` / `cdac3f4c3b0cf4404af2bead0ef0ad2a1db295f92f5d69bcb66c015e123770b9` |
| `measurement-manifest.json` | `83b105558287733d4ca57c7a9ca2d8e3e39802b081f9af1ff0f5bb4373deecb6` |
| `status.txt` / `host-post.txt` | `fe9b7d18cb785085941f8278ef464fb664eae8c8b62fe6caf697e66eb958c268` / `43d239bfa3205462833a745520522da9d795aa6f3c8f2d65b01413b06f3604a6` |
| Driver / host manifest | `4100f2bba2035d690894e3bb7e9c334272207046456cfb0da4b6b9ae41d9c23b` / `cd703c11c0955ad1d445eee4a72bc1beeeb16c7ea907d2ace6cbe7846e9564d2` |
| Review file | `4af5d39ab82c5a5b988dd10898a39640e360252acc5a8c9b88bc3666132e5cba` |

## Tests and review

- **No repository code changed.** This delivery adds the record and its
  captures only; no `r1/tests` suite is required for a code diff. The executed
  code is the reviewed `12789891` bytes from a clean checkout, and its own
  identity, coverage, environment, lease and isolation checks ran in every leg.
- **No test or evaluation access.** The mode is `--dev-replay-only`; it refuses
  non-dev rows and writes no predictions. The A5 comparator is the previously
  released Phase-2 developer logits.
- **Independent review: pending for this record.** The code review exists
  (`a4cac9d8`, ACCEPTED @ `12789891`); this record and `captures/SHA256SUMS`
  are the review candidate. Compute claims no verdict.

## Idle, running, blocked

- **Running (ours):** none; the tmux session and all three processes are gone.
- **Idle:** Ada cards 0–7, TASL-2, TASL-7, deepthought CPU.
- **Running elsewhere (not ours):** Ada host-owner `perm` tmux; no HTCondor
  request from us (`760193.0` held).
- **Blocked:** the A5 predict-only signature item now has the complete four-arm
  result but still needs its note/signature steps (coordinator/Local/author);
  the official D.3b same-job smoke needs the arms-frozen record and that
  signature; the campaign environment needs the author's `R1-D3B-ENV`; Gemma
  attempt 3 is the author's decision.

## What happens next (the next round checks this)

1. Re-fetch `origin/coord/coordinator`; take any new Compute card first.
2. Route this record and `captures/SHA256SUMS` for independent review.
3. If accepted, Local/coordinator can close the A5 four-arm measurement item and
   carry the complete pinned result into the predict-only signature package; do
   not rerun the arms (one attempt each) and do not change the 0.001 ceiling.
4. Do not start the official same-job smoke or any campaign before its
   prerequisites.
5. Re-run the routine host/pool watch; no batch GPU is startable for our work.

## Decided alone

Used the published admission's exact code and commands, with the A5 receipt
already in the pinned run ID left untouched; ran the three new arms
sequentially on idle card 0 with the hard per-card UUID/PID check; used fresh
`attempt-01` directories and the existing pinned run ID; preserved the host
manifest and the earlier A5 receipt; treated the empty `autotune.stdout` as
the expected evidence that no autotuning occurred; changed no signed file,
pin, environment, tolerance, cap or evidence output and started no campaign.
