# Compute report 20261201-02b — D.3a terminal audit sealed; Paper C (b) lost-forward re-attempt running

**Task.** `compute/20261201-02` (signed launches: D.3a terminal audit and Paper C (b) reissue).
**Base.** `origin/main` `a72b3026afb46ddd577f9156c9555edf5e13ebb8` (the audit-seal merge).
**Queue.** `origin/coord/coordinator` `6baa4eef6`; card `tasks/compute/20261201-02-signed-launches.md`.
**Report branch.** `coord-compute-report-20261201-02`, based on `origin/coord/compute` `0f3e5aee6`.

**Result: D.3a audit PASS and accepted; no STOP. Paper C (b) had one lost-forward
infrastructure failure, was preserved, and is re-attempted under the signed note's rule.**
The audit is merged; C(b) is running on deepthought.

## D.3a terminal audit — completion, seal, review

| Field | Value |
|---|---|
| GO / finish | `2026-12-01T02:52:38Z` / `2026-12-01T03:55:56Z`; 1 h 03 m 18 s |
| `run.exit` | `0`; `COMPLETE.json` 882 campaigns, 7 groups, `run_id d3a-prod-20261128-a` |
| Seal | `sha256sum -c` exit 0, **19,080 OK / 0 failed**; no `STOP.json`, no `CAPACITY.json` |
| Aggregates | `Y_final` 882; `Y_keep` 3,656; `Y_w` 3,528; `g7_rows` 7,934 |
| Cotenancy | 728 samples (1 prelaunch, 727 during); min `free_for_others` **31.43/40**; 0 below 10 |
| Unit branch | `compute-20261201-02-d3a-audit-seal` @ `2d5b2c322ea02be50ee3e9b8c71e6935425027a6` |
| Review | first `NOT ACCEPTED` @ `85d754a6c` (F1 missing `watch.log`, F2–F4 minor); fixed; re-check `e92b0d4af` **FINAL VERDICT: ACCEPTED @ 2d5b2c32** |
| Merge | `a72b3026` (coordinator) |

The seal record is `docs/r1/reports/d3a_terminal_audit_20261201/` on the unit branch; it carries
the pinned code `c577cd8f`, the four authority overlays, the staged-input seal
`458c3840…`, `PREFLIGHT.json` `5b25c708…`, `Y_final` `e1ffb8c7…`, `g7_rows`
`923e4dcd…`, and the 19,080-entry `SHA256SUMS` `85f43636…`. The 13 final-equals-start
campaigns (10 `openml_breast_w`, 3 `openml_sonar`) are accounted for by the 9.29871 %
charged-failure rate and the pre-declaration's `y_raw = 0` rule; the audit did not read labels.

## Paper C (b) reissue — launched, lost forward, re-attempted

Signed artifacts verified on published main: note `e4a3e2b6…`, spec `355758cc…`, registry
`e1f57ddd…`; paper `9f8edcc1…`, harness `a3fedbbd…`. The Ada proposer is alive on card 2
`GPU-f439cca8…` (`llama-server` PID `3082550`, lease `gpu2.lock`, loopback `18095`), and the Mac
`-L` leg is alive (`caffeinate` PID `20230`).

| Event | Evidence |
|---|---|
| Launch | `2026-12-01T04:04:36Z`, attempt `20261130T1235Z-a02`, tmux `paperc-b-measure-20261201`; root `digits_mlp:62000`; trial-001 ran |
| Failure | `2026-12-01T04:23:40Z`, root rc 1, `APIConnectionError`; STOP `f7b2d88…`, tar `a70f36f…` |
| Cause | the Mac→deepthought `-R` forward for `127.0.0.1:18095` was gone; Ada server and Mac `-L` leg were alive; deepthought had no listener and `curl` refused |
| Preservation | failed out/scratch moved to `/ceph/dwong/paperc_measure_b/20261130T1235Z-a02/_infra/20261201T0423Z/`; seal copied under `…/_infra/20261201T0423Z/`; `REATTEMPT.json` records the digests |
| Forward restored | `ssh -f -N -R 127.0.0.1:18095:127.0.0.1:18095 deepthought` at `04:27Z`; deepthought `/v1/models` returns the model |
| Re-attempt | tmux `paperc-b-measure-20261201-reattempt1`, driver `2943825`, `guarded_first_accept` `2943885`, start `2026-12-01T04:26:50Z`, same signed spec and attempt root; root 62000 re-sealed as `digits_mlp__s62000.reattempt-20261201T0423Z.tar` `533f2811…`, root 62001 running at `04:33Z` |

The signed note states: "A lost forward is an infrastructure re-attempt of the root under the
signed route." The re-attempt keeps the same spec, attempt id and seal directory; the failed
root's scene is preserved and the re-run's seal uses a `.reattempt-20261201T0423Z` suffix so the
failed tar is never overwritten. No duplicate C(b) attempt exists. The roster is serial and
continues through roots 62000–62011.

## Decided alone

- Treated the API connection failure as the note's lost-forward infrastructure case, not an
  evidence STOP; preserved the failed root and re-attempted the root instead of abandoning the
  roster.
- Kept the same attempt id and seal destination (the spec binds them) and used a distinct seal
  suffix for the re-run; moved (not deleted) the failed leaves to `_infra/`.
- Restored the Mac two-hop forward with a detached `ssh -f -N -R` and rechecked the deepthought
  endpoint before dispatch.

## Next

1. **C(b):** monitor the serial roster; if the forward drops again, repeat the same
   lost-forward preservation/re-attempt rule. Report the root seals and counts, not metric values,
   until the reviewed readout.
2. **D.3a G7:** `compute/20261201-03` step 1 is built and under independent review; the single
   `d3_analysis.py analyse` run waits for the coordinator GO in a later card.
3. **G.5:** `mlgym_breakout_minatar` `audits-wave2` is running on TASL-2 (see the round report
   `reports/20261201-04-round-g5-audits2.md`).
