# `compute/20261213-10` — launch-05 STARTED (job IDs; no result yet)

**Task.** `compute/20261213-10`, D.3c engineering smoke attempt 5 per the coordinator's
"D.3c launch-05 go" (PLAN §10 14 Dec (e) `R1-D3C-LAUNCH-05`; addendum F
`bda3df592a42a6660e48eb19ab3d82b2cd30c14820ef7dbb1ee93c765cc12ef9`).

**Base SHAs.** `origin/main` `13d12cfcdd9f6821b33e51e923a5f603bbebda8c`; `origin/coord/coordinator`
`3d7c78d2f0178a0c144c2c31a6e935944189d3de`; `origin/coord/compute` `cff52e3c9f1d2c962f7433ca185ce3c671b69495`.

**Next action stated before submission.** Copy the published addendum F bytes to the host outside the
checkout, verify the hash, re-run Gate A (static + driver value-free pre-lease sequence + live
fork+join probe) on the published bytes, then run `run-launch-05.sh` once inside `tmux -L d3c-l05`.

## Result (start only — the run is live)

- **Published bytes verified on TASL-2.** `launch-binding/launch05/ADDENDUM_D3C_20261214F.md` now
  equals the published `bda3df59…`; the previous draft `56767c69…` is preserved as
  `ADDENDUM_D3C_20261214F.draft-56767c69.md`. Diff draft → published is only the coordinator's F-1
  limitation/Gate-B paragraphs; the `r1_d3c_launch_binding/v1` JSON block is byte-identical.
- **Gate A re-run on the published bytes PASS.** `STATIC_RC=0`, `LIVE_RC=0`, `PROBE_RC=0` at
  `2026-12-14T09:47:40Z–09:47:43Z`; `_validate_prior_attempts [1,2,3,4]`; live worker cgroup
  `d3c-smoke-worker-launch05-20261214a.scope` (8 GiB, swap 0, CPUs 0–7); live proposer pid `3443900`
  (attestation `f2a4558f…`); fork+join `PROBE PASS`. The Gate A helpers were re-pointed from the draft
  hash to `bda3df59…`; the draft copies are preserved on the host and in the prep evidence.
- **One submission, intent recorded first.**
  `d3c-smoke-launch-05-20261214a` — TASL-2, tmux `d3c-l05` pane `2125973` inside
  `d3c-smoke-launch05-driver-20261214a.scope`; `run-launch-05.sh` pid `2146205`, driver pid `2146224`;
  attempt root `/home/dowling/r1_tracks/d3c_smoke_20261213a/attempts/d3c-smoke-20261213b/launch-05`
  created `2026-12-14T09:48:15Z`. Journal: `intent` then `submitted`, same key.
- **The launch-04c failure point is passed.** Input hashes (note `519ff57e…`, addendum `bda3df59…`,
  launch `6ffe7c33…`, runtime `c857b71b…`) verified before the driver started; the sidecar loaded and
  `A0 / mlgym_fmnist / s79001` began its baseline worker run at `09:48:35Z` — the launch-04c STOP was
  exactly this first charged run joining its run cgroup.
- **Proposer not restarted.** TASL-7 llama-server pid `3443900`, adapter `3443993`, `gpu0.lock` held.

## Next

Monitor to terminal; report **at once** in a separate short report when cumulative held GPU-h across
both cards reaches **6.2** (≈4.88 before this attempt), then continue. Final report: per-campaign
worker successes and durations, GPU-h per card cumulative, charges, tokens, call/run ratios by arm,
peak memory, any STOP; release the proposer at the end. No retry, no restart.

Branch: `compute-report-20261214-10-launch05`.
