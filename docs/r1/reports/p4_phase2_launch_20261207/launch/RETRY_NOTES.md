# P.4 phase-2 build driver retries (compute/20261206-12)

- attempt 1 `p4p2-build-full-20261207` 22:58:04Z: STOP rc 2
  `STOP: [Errno 2] No such file or directory: 'uv'` — the non-interactive SSH PATH lacked `~/.local/bin`.
  No build output, no grid cell started.
- attempt 2 (same tmux name, relaunched 22:59:41Z): STOP rc 2
  `STOP: .../inputs/tables/g5: no proposals.jsonl` — tables and the sweep-2 index were not yet staged.
  No build output, no grid cell started.
- inputs staged 23:0xZ: release label partitions from deepthought
  (`s2_release_20261123`, `s2_release_20261122`, `paperb_t1_release_20261206`) and tables/index;
  every DATA_SPEC pin re-verified on Ada (ALL_OK true).
- attempt 3 uses key `p4p2-build-full-20261207-b`.
